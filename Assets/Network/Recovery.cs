using System;
using System.IO;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

public partial class Drift {
    // Op.State shares the reliable sequenced stream with paint. Only paint written
    // after chunk zero is replayed on top of a restored snapshot.
    sealed class Transfer {
        public byte[] data;
        public int position;
        public uint hash;
        public Seat seat;
    }
    readonly List<Transfer> outgoing=new();
    readonly List<InkField.Dab> catchup=new();
    Transfer incoming;
    bool needsField,rejoining;
    float nextRetry;
    const int Payload=900;

    void StartTransfer(Seat seat) {
        FlushPaint();
        var t=new Transfer{data=field.Pack(),hash=field.Checksum(),seat=seat};
        Debug.Log($"DRIFT snapshot seat={seat.id} bytes={t.data.Length} hash={t.hash:X8}");
        outgoing.Add(t);
        SendTransfer(t);
    }
    void PumpTransfers() {
        for(int i=outgoing.Count-1;i>=0;i--) SendTransfer(outgoing[i]);
    }
    void SendTransfer(Transfer t) {
        var seat=t.seat;
        if(seat.left || link.seats[seat.id]!=seat) {outgoing.Remove(t);return;}
        for(int piece=0;piece<4 && t.position<t.data.Length;piece++) {
            int bytes=Math.Min(Payload,t.data.Length-t.position);
            link.Write(Op.State,w=>{
                w.Write(t.hash);w.Write(t.data.Length);w.Write(t.position);
                w.Write(t.data,t.position,bytes);
            },true,seat.peer);
            t.position+=bytes;
        }
        if(t.position<t.data.Length) return;
        outgoing.Remove(t);
        FlushPaint();
        link.Write(Op.Resume,w=>{
            WriteWorld(w);w.Write(field.count[1]);w.Write(field.count[2]);w.Write(field.Checksum());
            w.Write((byte)Math.Min(255,feats.Count));for(int i=0;i<feats.Count && i<255;i++) WriteFeat(w,feats[i]);
        },true,seat.peer);
    }
    void AcceptChunk(BinaryReader r) {
        if(!needsField || page!=Page.Sync) return;
        uint hash=r.ReadUInt32();
        int length=r.ReadInt32(),offset=r.ReadInt32();
        if(offset==0 && length>0 && length<=InkField.MaxPacked) {
            incoming=new Transfer{data=new byte[length],hash=hash};
            catchup.Clear();
        }
        if(incoming==null || hash!=incoming.hash || length!=incoming.data.Length || offset!=incoming.position ||
            offset<0 || offset>=length) {link.Fault("state");return;}
        int n=Math.Min(Payload,length-offset);
        if(r.Read(incoming.data,offset,n)!=n) {link.Fault("state");return;}
        incoming.position+=n;
    }
    void ReceivePaint(InkField.Dab d) {
        if(!link.playing || finishing) return;
        if(!needsField) field.Apply(d,out _);
        else if(incoming!=null) {
            if(catchup.Count>=24000) {link.Fault("state");return;}
            catchup.Add(d);
        }
    }
    void Resume(BinaryReader r) {
        if(!needsField || page!=Page.Sync) return;
        if(incoming==null || incoming.position!=incoming.data.Length ||
            !field.Restore(incoming.data,incoming.hash)) {link.Fault("state");return;}
        ClearFeats();
        foreach(var d in catchup) field.Apply(d,out _);
        catchup.Clear();incoming=null;
        ReadWorld(r);
        int a=r.ReadInt32(),b=r.ReadInt32();uint expected=r.ReadUInt32();
        if(a!=field.count[1] || b!=field.count[2] || field.Checksum()!=expected) {link.Fault("state");return;}
        for(int n=r.ReadByte();n>0;n--) ReadFeat(r);
        foreach(var p in crew) {
            if(p.left || !p.Alive || p.flight>0) continue;
            Form form=p.form;
            p.Warp(p.lastPoint);p.form=form;SetShape(p);
        }
        needsField=false;page=Page.Play;
        finishing=phase==Phase.Score || phase==Phase.End;
        Debug.Log($"DRIFT caught up seat={link.local} hash={expected:X8} score={a}/{b}");
        Announce(L("동기화 완료","Synchronized"));
    }
    void ResetTransfers() {
        needsField=false;incoming=null;outgoing.Clear();catchup.Clear();
    }
    void Welcome(Seat s) {
        if(!link.playing) return;
        if(s.team>0) {
            var p=FindPilot(s.id);
            if(p!=null && phase<=Phase.Live) {
                p.left=false;remote[p.id]=default;
                if(phase==Phase.Live) {
                    p.flight=0;p.dead=.8f;p.firing=false;p.signalTime=0;p.charge=0;p.rounds=0;
                    p.root.gameObject.SetActive(false);
                }
            }
        }
        s.loaded=false;
        link.Write(Op.Start,w=>{w.Write(cfg.duration);w.Write(page==Page.Play);},true,s.peer);
    }
    void SwitchView() {
        var k=UnityEngine.InputSystem.Keyboard.current;
        var pad=UnityEngine.InputSystem.Gamepad.current;
        int step=k?.rightArrowKey.wasPressedThisFrame==true || pad?.dpad.right.wasPressedThisFrame==true?1:
            k?.leftArrowKey.wasPressedThisFrame==true || pad?.dpad.left.wasPressedThisFrame==true?-1:0;
        if(step==0 && !me.left) return;
        if(step==0) step=1;
        int from=crew.IndexOf(me);
        for(int i=1;i<=crew.Count;i++) {
            var other=crew[Wrap(from+step*i,crew.Count)];
            if(!other.left) {me=other;break;}
        }
    }
    async void Recover() {
        if(rejoining || link==null || !link.retryable) return;
        if(Time.realtimeSinceStartup<nextRetry) {
            if(PeerCheck.Active) {Debug.LogError("Repeat disconnect");PeerCheck.Exit(3);return;}
            Leave(Link.Describe("lost",prefs.english));return;
        }
        nextRetry=Time.realtimeSinceStartup+18;
        rejoining=true;
        var previousLink=link;
        var fresh=previousLink.Fresh();
        link=null;page=Page.Connect;overlay=Page.None;forced=null;
        ResetTransfers();TidyMarkers();DropPodium();
        foreach(var p in crew) p.root.gameObject.SetActive(false);
        Debug.Log("DRIFT attempting reconnect");
        await previousLink.Close(false);
        await Task.Delay(550);
        if(!this) return;
        await fresh.Reopen();
        if(!this) {await fresh.Close(false);return;}
        rejoining=false;
        if(fresh.error!=null) {
            if(PeerCheck.Active) {Debug.LogError("Reconnect failed");PeerCheck.Exit(2);return;}
            Leave(Link.Describe("lost",prefs.english));return;
        }
        Probe(fresh);
    }
}
