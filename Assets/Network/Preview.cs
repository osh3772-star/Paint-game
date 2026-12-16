using System.IO;
using UnityEngine;
public partial class Drift {
    Link link;
    float sendIn,elapsed;
    int packets;
    bool ending;
    public void Probe(Link l) {
        link=l;link.receive=ReadTest;
        foreach(var p in crew) p.root.gameObject.SetActive(false);
    }
    void ReadTest(Op op,Seat from,BinaryReader r) {
        if(op!=Op.Move) return;
        int seat=link.host?from.id:0;
        var other=crew[seat];
        other.root.gameObject.SetActive(true);
        other.root.position=new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
        other.yaw=r.ReadSingle();other.pitch=r.ReadSingle();other.form=(Form)r.ReadByte();
        other.Show(Time.deltaTime);
        packets++;
    }
    async void EndProbe() {
        ending=true;
        Debug.Log($"DRIFT movement samples {packets} delay={link.delay} drop={link.loss} ping={link.Rtt}");
        if(packets>25) Debug.Log("RESULT motion ok");
        if(link.host) await System.Threading.Tasks.Task.Delay(1400);
        await link.Close();
        Application.Quit(packets>25?0:3);
    }
    void Preview(float dt) {
        if(ending) return;
        link.Tick();
        if(link.error!=null) {Debug.LogError(link.error);Application.Quit(2);return;}
        if(link.local<0 || link.total<PeerCheck.Count) return;
        elapsed+=dt;sendIn-=dt;
        var p=crew[link.local];p.root.gameObject.SetActive(true);
        p.Move(new Orders{move=new Vector2(Mathf.Sin(elapsed),.54f)},field,cfg,dt);
        if(sendIn<=0) {
            sendIn=.05f;
            link.Write(Op.Move,w=>{w.Write(p.Pos.x);w.Write(p.Pos.y);w.Write(p.Pos.z);w.Write(p.yaw);w.Write(p.pitch);w.Write((byte)p.form);},false);
        }
        if(elapsed>6) EndProbe();
    }
}
