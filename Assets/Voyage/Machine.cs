using UnityEngine;
using Unit=Passage.Unit;

internal sealed class Machine:Performer {
    readonly Transform left,right,drive;
    readonly Unit type;
    public readonly Transform muzzle;
    float clock,spin,charge,recoil,baseYaw;
    int shot;
    Vector3 previous;
    bool grounded;
    public Machine(Pilot p,Unit model,Color tint):base(p) {
        type=model;
        p.walker=IslandArt.Machine(type,p.root,tint);
        p.drop=new GameObject("Dormant").transform;p.drop.SetParent(p.root,false);
        drive=p.walker.Find(type==Unit.Carillon?"Bell":"Turret");
        var part=type==Unit.Skater?"Wheel":type==Unit.Ray?"Wing":"Arm";
        left=p.walker.Find(part+"L");right=p.walker.Find(part+"R");
        muzzle=p.walker.Find(type==Unit.Puffer?"Turret/Muzzle":"Muzzle");
        if(!muzzle) muzzle=p.walker.Find("Muzzle");
    }
    public override void Spawn() {
        clock=spin=charge=recoil=0;
        shot=p.shot;baseYaw=p.yaw;previous=p.Pos;grounded=false;
    }
    public override void Animate(float dt) {
        clock+=dt;
        if(shot!=p.shot) {shot=p.shot;recoil=1;}
        else recoil=Mathf.MoveTowards(recoil,0,dt*3.8f);
        charge=Mathf.MoveTowards(charge,p.showingWarning?1:0,dt*(p.showingWarning?4.8f:9));
        float flash=Mathf.Clamp01(p.flash*5);
        float y=type==Unit.Ray?1.05f+.15f*Mathf.Sin(clock*4):0;
        p.walker.localPosition=Vector3.up*y;
        p.walker.localScale=Vector3.one*(1+.045f*flash);
        p.walker.localRotation=Quaternion.Euler(-5*flash,0,charge*Mathf.Sin(clock*36)*1.7f);
        switch(type) {
        case Unit.Puffer:
            // The base stays planted until the turret reaches its mechanical stop.
            float yaw=Mathf.Clamp(Mathf.DeltaAngle(baseYaw,p.yaw),-110,110);
            baseYaw=p.yaw-yaw;
            p.walker.localRotation=Quaternion.Euler(0,-yaw,0);
            drive.localRotation=Quaternion.Euler(-7*charge+5*recoil,yaw,0);
            break;
        case Unit.Carillon:
            float sway=Mathf.Sin(clock*3)*4;
            float lift=Mathf.Clamp(7+43*charge-14*recoil,0,50);
            left.localRotation=Quaternion.Euler(-lift-sway,0,0);
            right.localRotation=Quaternion.Euler(-lift+sway,0,0);
            drive.localRotation=Quaternion.Euler(-6-4*Mathf.Sin(clock*3)-13*charge+6*recoil,0,0);
            break;
        case Unit.Ray:
            float flap=(24+6*charge)*Mathf.Sin(clock*5)+4*recoil;
            left.localRotation=Quaternion.Euler(0,0,flap);
            right.localRotation=Quaternion.Euler(0,0,-flap);
            break;
        case Unit.Skater:
            if(grounded) spin=Mathf.Repeat(spin+Vector3.Dot(p.Pos-previous,p.root.forward)*Mathf.Rad2Deg/.22f,360);
            previous=p.Pos;grounded=true;
            left.localRotation=right.localRotation=Quaternion.Euler(spin,0,0);
            break;
        }
    }
}
