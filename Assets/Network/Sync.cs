using System;
using System.IO;
using System.Collections.Generic;
using UnityEngine;

public partial class Drift {
    Link link;
    float sendIn,loadDeadline,lastPacket,localFx;
    readonly List<InkField.Dab> dabs=new();
    readonly Orders[] remote=new Orders[8];
    bool finishing;
    public bool Online=>link!=null;
    bool Host=>link?.host==true;
    bool Spectating=>Online && link.local>=8;
    Pilot FindPilot(int id) {foreach(var p in crew) if(p.id==id) return p;return null;}
    public void Probe(Link l) {
        link=l;link.receive=Message;
        link.leaving=s=>{
            outgoing.RemoveAll(t=>t.seat==s);
            var p=FindPilot(s.id);
            if(p!=null && link.playing && phase<=Phase.Live) {
                p.left=true;p.root.gameObject.SetActive(false);
                Announce(p.name+L("  이탈"," left"));
            }
        };
        page=Page.Room;lastPacket=Time.realtimeSinceStartup;
    }
    bool Startable() {
        if(!Host || !link.withBots && link.total<2) return false;
        int a=0,b=0;
        foreach(var s in link.seats) if(s!=null && s.team>0 && !s.left) {
            if(!s.ready && s.id!=0) return false;
            if(s.team==1) a++;else b++;
        }
        return link.withBots || a>0 && b>0;
    }
    void BeginMatch() {
        ResetTransfers();link.playing=true;page=Page.Sync;overlay=Page.None;
        if(!PeerCheck.Active) cfg.duration=link.minutes*60;
        if(link.withBots) FillRoom();
        rule=(Rule)link.rule;
        link.Roster();
        mapIndex=link.map;accent=link.accent;field.Colors(Tint(1),Tint(2));
        foreach(var s in link.seats) if(s!=null) s.loaded=s.id==0 || s.bot;
        link.Write(Op.Start,w=>{w.Write(cfg.duration);w.Write(false);});
        StartRound();
        loadDeadline=Time.realtimeSinceStartup+10;
    }
    void Message(Op op,Seat s,BinaryReader r) {
        lastPacket=Time.realtimeSinceStartup;
        if(Host) {
            if(op==Op.Hello) {Welcome(s);return;}
            if(op==Op.Loaded && !s.loaded && link.playing) {
                s.loaded=true;
                if(page==Page.Play) StartTransfer(s);
                return;
            }
            if(op==Op.Signal && page==Page.Play && s.id<8 && phase==Phase.Live) {
                remote[s.id].ping=r.ReadByte();remote[s.id].travel=r.ReadByte();
                remote[s.id].sub=r.ReadBoolean();remote[s.id].special=r.ReadBoolean();
            }
            if(op==Op.Move && page==Page.Play && phase==Phase.Live && s.team>0) {
                var p=FindPilot(s.id);
                if(p==null || !p.Alive || p.left || p.flight>0 || r.ReadInt32()!=p.downs) return;
                var pos=Vec(r);float yaw=r.ReadSingle(),pitch=r.ReadSingle();
                var form=(Form)r.ReadByte();
                bool shoot=r.ReadBoolean();
                if(!float.IsFinite(pos.sqrMagnitude+yaw+pitch) || (byte)form>4) return;
                float elapsed=Mathf.Clamp(Time.realtimeSinceStartup-p.lastMove,.02f,.6f);
                p.lastMove=Time.realtimeSinceStartup;
                float step=cfg.swim*elapsed*1.65f+.55f;
                if((p.Pos-pos).sqrMagnitude>step*step+4 || pos.y>10 || Mathf.Abs(pos.x)>23 || Mathf.Abs(pos.z)>32) {
                    p.correct=true;return;
                }
                p.body.Move(pos-p.Pos);
                p.correct=(pos-p.Pos).sqrMagnitude>.5f || pos.z*(p.team==1?1:-1)>cfg.protectedZ;
                p.yaw=yaw;p.pitch=Mathf.Clamp(pitch,-60,71);
                p.velocity=(pos-p.lastPoint)/elapsed;p.lastPoint=pos;
                p.grounded=Physics.Raycast(p.Pos+Vector3.up*.22f,Vector3.down,out var h,.5f,1);
                p.ground=p.grounded?field.Read(h):0;
                if(p.ground!=0 && p.ground!=p.team) form=Form.Slowed;
                if(form==Form.Flow && p.ground!=p.team) form=Form.Skim;
                if(form==Form.Climb && (!Physics.Raycast(p.Pos+Vector3.up*.44f,p.Facing*Vector3.forward,out var wall,1,1)
                    || field.Read(wall)!=p.team)) form=Form.Skim;
                p.form=form;
                remote[p.id].shoot=shoot;
                SetShape(p);
            }
            return;
        }
        switch(op) {
            case Op.Start:
                cfg.duration=r.ReadSingle();rule=(Rule)link.rule;mapIndex=link.map;accent=link.accent;field.Colors(Tint(1),Tint(2));
                ResetTransfers();needsField=r.ReadBoolean();
                page=Page.Sync;overlay=Page.None;link.playing=true;loadDeadline=Time.realtimeSinceStartup+12;
                StartRound();
                link.Write(Op.Loaded);
                break;
            case Op.State: AcceptChunk(r);break;
            case Op.Resume: Resume(r);break;
            case Op.Go:
                if(!needsField) page=Page.Play;break;
            case Op.Bloom:
                var owner=FindPilot(r.ReadByte());if(owner!=null) BloomView(owner,Vec(r),r.ReadSingle(),r.ReadBoolean(),r.ReadSingle());
                break;
            case Op.Paint:
                int n=r.ReadByte();
                for(int i=0;i<n;i++) {
                    var dab=new InkField.Dab(r.ReadByte(),r.ReadByte(),r.ReadUInt16(),r.ReadUInt16(),r.ReadUInt16());
                    ReceivePaint(dab);
                }
                break;
            case Op.World:
                if(page==Page.Play && !finishing) ReadWorld(r);
                break;
            case Op.Finish:
                if(needsField || !link.playing) return;
                ReadWorld(r);
                finishing=true;overlay=Page.None;focus=0;optionsLast=0;phase=Phase.End;remaining=1.5f;
                int a=r.ReadInt32(),b=r.ReadInt32();
                if(a!=field.count[1]||b!=field.count[2] || field.Checksum()!=r.ReadUInt32()) {Debug.LogError("Score mismatch");link.Fault("state");}
                audioBank.Play(Cue.End);
                break;
            case Op.Back: LobbyAgain();break;
        }
    }
    static void SetShape(Pilot p) {
        float h=p.Diving?.73f:1.62f;
        if(Mathf.Approximately(p.body.height,h)) return;
        p.body.height=h;p.body.center=Vector3.up*h*.5f;
    }
    void LobbyAgain() {
        ResetTransfers();TidyMarkers();DropPodium();link.playing=false;page=Page.Room;overlay=Page.None;focus=0;forced=null;
        foreach(var p in crew) p.root.gameObject.SetActive(false);
        if(Host) {
            foreach(var s in link.seats) if(s!=null) {
                if(s.left || s.bot) link.seats[s.id]=null;
                else s.ready=s.loaded=false;
            }
            link.Write(Op.Back);link.Roster();
        }
    }
    static Vector3 Vec(BinaryReader r)=>new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
    static void Vec(BinaryWriter w,Vector3 v) {w.Write(v.x);w.Write(v.y);w.Write(v.z);}
    void WriteWorld(BinaryWriter w) {
        w.Write((byte)phase);w.Write(remaining);WriteObjective(w);w.Write((byte)crew.Count);
        foreach(var p in crew) {
            w.Write((byte)p.id);Vec(w,p.Pos);
            w.Write(p.yaw);w.Write(p.pitch);w.Write((byte)p.form);
            w.Write(p.firing);w.Write(p.left);w.Write(p.correct);
            w.Write(p.hp);w.Write(p.tank);w.Write(p.dead);w.Write(p.shield);
            w.Write(p.hit);w.Write(p.flash);w.Write(p.killer);
            w.Write(p.points);w.Write(p.outs);w.Write(p.assists);w.Write(p.downs);w.Write(p.uses);
            w.Write(p.meter);w.Write(p.charge);w.Write(p.signal);w.Write(p.signalTime);
            w.Write(p.flight);if(p.flight>0) Vec(w,p.to);
            w.Write(p.shot);Vec(w,p.tip);
        }
    }
    void ReadWorld(BinaryReader r) {
        var before=phase;
        int lastSecond=Mathf.CeilToInt(remaining);
        phase=(Phase)r.ReadByte();remaining=r.ReadSingle();ReadObjective(r);
        int second=Mathf.CeilToInt(remaining);
        if(!needsField && second<lastSecond) {
            if(phase==Phase.Countdown || phase==Phase.Live && second<=10) audioBank.Play(Cue.Clock);
            if(phase==Phase.Live && (second==10 || second==60)) {
                Announce(second==60?L("마지막 1분","Last minute"):L("10초 남음","10 seconds"));audioBank.Play(Cue.Alert);
            }
        }
        if(before==Phase.Countdown && phase==Phase.Live) Announce("GO!",.7f);
        int n=r.ReadByte();
        for(int i=0;i<n;i++) {
            var p=FindPilot(r.ReadByte());
            if(p==null) return;
            bool alive=p.Alive;
            var pos=Vec(r);
            float yaw=r.ReadSingle(),pitch=r.ReadSingle();var form=(Form)r.ReadByte();
            p.firing=r.ReadBoolean();p.left=r.ReadBoolean();bool fix=r.ReadBoolean();
            p.hp=r.ReadSingle();p.tank=r.ReadSingle();p.dead=r.ReadSingle();p.shield=r.ReadSingle();
            float hit=r.ReadSingle(),flash=r.ReadSingle();
            if(p==me && (hit>p.hit+.025f || flash>p.flash+.04f)) audioBank.Play(Cue.Hit);
            p.hit=hit;p.flash=flash;p.killer=r.ReadInt32();
            p.points=r.ReadInt32();p.outs=r.ReadInt32();p.assists=r.ReadInt32();p.downs=r.ReadInt32();p.uses=r.ReadInt32();
            float oldMeter=p.meter;
            p.meter=r.ReadSingle();if(p==me && oldMeter<1 && p.meter>=1 && !needsField) audioBank.Play(Cue.Ready);
            p.charge=r.ReadSingle();p.signal=r.ReadInt32();p.signalTime=r.ReadSingle();
            float oldFlight=p.flight;
            p.flight=r.ReadSingle();if(p.flight>0) p.to=Vec(r);
            int shot=r.ReadInt32();p.tip=Vec(r);
            if(shot!=p.shot && p!=me) audioBank.Play(Cue.Spray,p.Pos,.45f);
            p.shot=shot;
            if(needsField) {p.yaw=yaw;p.pitch=pitch;p.form=form;p.lastPoint=pos;}
            if(p.flight>0) {p.body.enabled=false;p.root.position=pos;p.lastPoint=pos;continue;}
            if(oldFlight>0) p.Warp(pos);
            p.root.gameObject.SetActive(p.Alive && !p.left);
            if(alive && !p.Alive) {
                audioBank.Play(Cue.Out,pos);
                if(p.killer==me.id && !Spectating && !needsField) Announce(p.name+"  OUT");
            }
            if(!p.Alive || p.left) continue;
            if(!alive) {p.Warp(pos);p.yaw=yaw;p.pitch=pitch;p.art?.Spawn();}
            if(p!=me || Spectating) {
                p.grounded=Physics.Raycast(pos+Vector3.up*.22f,Vector3.down,.52f,1);
                p.velocity=(pos-p.lastPoint)*24;p.lastPoint=pos;p.yaw=yaw;p.pitch=pitch;p.form=form;
                SetShape(p);
            } else if(fix || Vector3.Distance(pos,p.Pos)>5) {
                p.body.Move((pos-p.Pos)*.55f);
            }
        }
    }
    void FlushPaint() {
        for(int start=0;start<dabs.Count;start+=110) {
            int n=Math.Min(110,dabs.Count-start);
            link.Write(Op.Paint,w=>{
                w.Write((byte)n);
                for(int i=0;i<n;i++) {
                    var d=dabs[start+i];w.Write(d.face);w.Write(d.team);w.Write(d.u);w.Write(d.v);w.Write(d.r);
                }
            });
        }
        dabs.Clear();
    }
    void NetworkTick(float dt) {
        link.Tick();
        if(link.error!=null) return;
        if(!Host && page==Page.Sync && Time.realtimeSinceStartup>loadDeadline) {link.Fault("timeout",true);return;}
        if(page==Page.Sync && Host) {
            bool all=true;
            foreach(var s in link.seats) if(s!=null && !s.left && !s.loaded) all=false;
            if(all) {page=Page.Play;link.Write(Op.Go);}
            else if(Time.realtimeSinceStartup>loadDeadline) {LobbyAgain();Announce("로딩 시간 초과");}
        }
        if(page!=Page.Play) return;
        sendIn-=dt;
        if(Host) {
            TickRound(dt);PumpTransfers();
            if(sendIn<=0 || phase==Phase.End && !finishing) {
                sendIn=1f/24;
                FlushPaint();
                if(phase==Phase.End && !finishing) {
                    finishing=true;overlay=Page.None;focus=0;optionsLast=0;
                    link.Write(Op.Finish,w=>{WriteWorld(w);w.Write(field.count[1]);w.Write(field.count[2]);w.Write(field.Checksum());});
                } else if(!finishing) link.Write(Op.World,WriteWorld,false);
            }
        } else {
            if(finishing) {if((remaining-=dt)<0) phase=Phase.Score;return;}
            noticeTime-=dt;
            foreach(var p in crew) {
                if(!p.Alive || p.left) continue;
                if(p!=me || Spectating)p.root.position=Vector3.Lerp(p.Pos,p.lastPoint,1-Mathf.Exp(-22*dt));
                // The locally controlled player is posed once, after movement below.
                if(p!=me || Spectating || phase!=Phase.Live || p.flight>0)p.Show(dt);
            }
            if(Spectating && phase==Phase.Live) SwitchView();
            if(phase!=Phase.Live || !me.Alive || Spectating) return;
            if(me.flight>0) return;
            var o=Local();
            if(o.travel!=0 || o.sub || o.special || o.ping!=0)
                link.Write(Op.Signal,w=>{w.Write((byte)o.ping);w.Write((byte)o.travel);w.Write(o.sub);w.Write(o.special);});
            me.carrying=activeRule==Rule.Courier && holder==me.id;
            me.Move(o,field,cfg,dt);
            float side=me.team==1?1:-1;
            if(me.Pos.z*side>cfg.protectedZ) me.body.Move(Vector3.forward*(side*cfg.protectedZ-me.Pos.z));
            me.Show(dt);
            localFx-=dt;
            var kit=cfg.kits[me.kit];
            if(o.shoot && !me.Diving && localFx<=0 && me.tank>=kit.cost) {
                audioBank.Play(Cue.Spray,me.Pos,.9f);localFx=kit.period;
            }
            if(sendIn<=0) {
                sendIn=1f/30;
                link.Write(Op.Move,w=>{
                    w.Write(me.downs);Vec(w,me.Pos);w.Write(me.yaw);w.Write(me.pitch);
                    w.Write((byte)me.form);w.Write(o.shoot);
                },false);
            }
        }
    }
}
