using UnityEngine;
using Unit=Passage.Unit;

internal sealed class Machine:Performer {
    readonly Transform left,right,drive;
    readonly Unit type;
    float clock,spin;
    public Machine(Pilot p,Unit model,Color tint):base(p) {
        type=model;
        p.walker=IslandArt.Machine(type,p.root,tint);
        p.drop=new GameObject("Dormant").transform;p.drop.SetParent(p.root,false);
        drive=p.walker.Find(type==Unit.Carillon?"Bell":"Turret");
        var part=type==Unit.Skater?"Wheel":type==Unit.Ray?"Wing":"Arm";
        left=p.walker.Find(part+"L");right=p.walker.Find(part+"R");
    }
    public override void Spawn()=>clock=0;
    public override void Animate(float dt) {
        clock+=dt;
        float y=type==Unit.Ray?1.05f+.15f*Mathf.Sin(clock*4):.015f*Mathf.Sin(clock*3);
        float flash=Mathf.Clamp01(p.flash*5);
        p.walker.localPosition=Vector3.up*y;
        p.walker.localRotation=Quaternion.Euler(-9*flash,0,p.showingWarning?Mathf.Sin(clock*36)*3:0);
        p.walker.localScale=Vector3.one*(1+.075f*flash);
        if(drive && type==Unit.Carillon) drive.localRotation=Quaternion.Euler(Mathf.Sin(clock*4)*24+flash*9,0,0);
        if(left && right) {
            if(type==Unit.Ray) {
                float flap=27*Mathf.Sin(clock*5);
                left.localRotation=Quaternion.Euler(0,0,flap);right.localRotation=Quaternion.Euler(0,0,-flap);
            } else if(type==Unit.Skater) {
                spin+=p.velocity.magnitude*dt*194;left.localRotation=right.localRotation=Quaternion.Euler(spin,0,0);
            } else {
                left.localRotation=Quaternion.Euler(-10-11*Mathf.Sin(clock*3),0,9);
                right.localRotation=Quaternion.Euler(-10+11*Mathf.Sin(clock*3),0,-9);
            }
        }
    }
}

