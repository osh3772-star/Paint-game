using UnityEngine;
using static UnityEngine.Mathf;

// The retired swimmer is its own skinned mesh. It never shares humanoid bones,
// hair, accessories or weapon sockets. Physics and concealment belong to Pilot.
public sealed class RippleRig {
    readonly Pilot p;
    readonly CastRig.Joint mantle,left,right;
    readonly CastRig.Joint[] jets=new CastRig.Joint[4],tips=new CastRig.Joint[4];
    float phase,size,bank;
    Vector3 course=Vector3.forward;
    public RippleRig(Pilot player,Color team) {
        p=player;
        team.a=1;
        var rig=new CastRig("Ripple",p.root,team);
        p.drop=rig.root;
        p.drop.gameObject.SetActive(false);
        mantle=rig["Mantle"];left=rig["FinL"];right=rig["FinR"];
        for(int i=0;i<4;i++) {
            jets[i]=rig["Jet"+i];tips[i]=rig["Tip"+i];
        }
    }
    public void Enter() {
        phase=bank=0;size=.57f;course=p.Facing*Vector3.forward;
    }
    public void Swim(float dt) {
        if(!p.drop.gameObject.activeSelf)return;
        bool wall=p.form==Form.Climb,ink=p.form==Form.Flow;
        float blend=1-Exp(-17*dt);
        var travel=Vector3.ProjectOnPlane(p.velocity,Vector3.up);
        float speed=Clamp01(travel.magnitude*.16f);
        var forward=p.Facing*Vector3.forward;
        var heading=wall?forward:speed>.07f?travel.normalized:course;
        float steer=Vector3.SignedAngle(course,heading,Vector3.up);
        float turn=Clamp(steer*blend,-730*dt,730*dt);
        course=(Quaternion.AngleAxis(turn,Vector3.up)*course).normalized;
        phase+=dt*(wall?12f:5.5f+speed*8f);
        bank=Lerp(bank,Clamp(-steer*.22f,-16,16),blend);
        float pulse=Sin(phase);
        size=Lerp(size,p.Hidden?.72f:ink?.86f:1,blend);
        // Leave a crest visible to the owner. Other peers suppress the whole rig
        // for a concealed pilot, including the outline pass.
        Vector3 pos=wall?forward*.295f+Vector3.up*.37f:
            Vector3.up*((p.Hidden?-.176f:ink?-.103f:-.041f)+pulse*.017f);
        var upright=Quaternion.LookRotation(wall?forward:course,Vector3.up);
        var tilt=Quaternion.Euler(wall?-85:3.4f*pulse,0,bank+3*Cos(phase));
        p.drop.SetPositionAndRotation(p.Pos+pos,upright*tilt);
        p.drop.localScale=Vector3.one*size;
        mantle.Turn(3*pulse,2*Cos(phase),0);
        left.Turn(0,0,13*Sin(phase-.4f));
        right.Turn(0,0,-13*Sin(phase-.4f));
        for(int i=0;i<4;i++) {
            float t=phase-.52f*i;
            float side=i<2?-1:1;
            jets[i].Turn(7*Sin(t),8*Cos(t)+side*pulse*3,0);
            tips[i].Turn(16*Sin(t-1.1f),13*Cos(t-.84f)+bank*.48f,0);
        }
    }
}

