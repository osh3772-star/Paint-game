using UnityEngine;

// Rigid skin on a shared joint tree. The export preserves each joint's rest pivot.
public sealed class Vela : Performer {
    readonly Color team;
    readonly Transform chest,head,locks,gauge;
    readonly Vector3 bind;
    readonly Limb[] limbs=new Limb[2];
    Transform tool;
    int slot=-1,lastShot;
    float clock,cycle,action,recoil,landing,arrival=1,hit,swivel;
    bool grounded,dived;
    class Limb {
        public Transform arm,elbow,palm,thigh,shin,foot;
    }
    public Vela(Pilot pilot,Color tint,int style):base(pilot) {
        team=tint;
        p.walker=Pico.Model("CHR_Vela_A",p.root,tint,style);
        p.drop=Pico.Model("CHR_Ripple_A",p.root,tint,style);
        p.drop.gameObject.SetActive(false);
        Transform Part(string name,Transform parent) {
            var child=p.walker.Find(name);
            if(!child) throw new System.InvalidOperationException("Missing joint "+name);
            child.SetParent(parent,true);return child;
        }
        chest=p.walker.Find("Chest");head=Part("Head",chest);
        gauge=Part("Gauge",chest);
        for(int i=0;i<4;i++) {
            var t=Part("Tress"+i,head);
            if(i==(style>>1&3)) locks=t;
            else t.gameObject.SetActive(false);
        }
        for(int i=0;i<2;i++) {
            string side=i==0?".L":".R";
            var l=limbs[i]=new Limb();
            l.arm=Part("Arm"+side,chest);l.elbow=Part("Elbow"+side,l.arm);l.palm=Part("Palm"+side,l.elbow);
            l.thigh=p.walker.Find("Thigh"+side);l.shin=Part("Shin"+side,l.thigh);l.foot=Part("Step"+side,l.shin);
        }
        bind=(style&1)==0?new Vector3(.97f,.945f,.97f):new Vector3(1.04f,.90f,1.04f);
        p.walker.localScale=bind;
        cycle=pilot.id*1.25f;
    }
    public override void Spawn() {arrival=0;hit=landing=0;grounded=false;}
    void Equip() {
        slot=p.kit;shell=null;
        if(tool) {tool.gameObject.SetActive(false);Object.Destroy(tool.gameObject);}
        tool=Pico.Model("WPN_"+Pico.names[slot]+"_A",limbs[0].palm,team);
        tool.localPosition=new Vector3(.005f,.071f,.125f);
        tool.localScale=Vector3.one*(slot>=6?.79f:.94f);
    }
    public override void Animate(float dt) {
        if(slot!=p.kit) Equip();
        clock+=dt;
        float blend=1-Mathf.Exp(-17*dt);
        float motion=Mathf.Clamp01(p.velocity.magnitude/5.5f);
        if(p.Diving) {
            if(!dived) p.drop.localScale=Vector3.one*.16f;
            dived=true;
            var size=p.Hidden?.07f:p.form==Form.Flow?.64f:.98f;
            var shape=new Vector3(1+.07f*Mathf.Sin(clock*10),.84f+.13f*Mathf.Cos(clock*10),1.06f+.09f*Mathf.Sin(clock*11));
            p.drop.localScale=Vector3.Lerp(p.drop.localScale,shape*size,blend);
            p.drop.localRotation=Quaternion.Euler(p.form==Form.Climb?-79:4*Mathf.Sin(clock*8),9*Mathf.Cos(clock*9)*motion,8*Mathf.Sin(clock*10));
            return;
        }
        if(dived) {landing=.36f;dived=false;}
        if(p.grounded && !grounded && p.vertical<0) landing=.23f;
        grounded=p.grounded;
        if(p.shot!=lastShot) {lastShot=p.shot;recoil=1;}
        bool air=(!grounded && (Mathf.Abs(p.vertical)>1 || Mathf.Abs(p.velocity.y)>1.6f)) || p.flight>0;
        float stride=motion*(air?0:1);
        cycle+=dt*(6+9*motion);
        var relative=Quaternion.Inverse(p.Facing)*p.velocity;
        swivel=Mathf.Lerp(swivel,Mathf.Clamp(relative.x*5,-22,22),blend);
        float step=Mathf.Sin(cycle)*stride;
        landing=Mathf.MoveTowards(landing,0,dt*1.66f);
        arrival=Mathf.Min(1,arrival+dt*4.2f);
        action=Mathf.Lerp(action,p.firing?1:0,blend);
        recoil=Mathf.MoveTowards(recoil,0,dt*6.3f);
        hit=Mathf.MoveTowards(Mathf.Max(hit,Mathf.Min(1,p.flash*4.9f)),0,dt*5);
        float squash=landing+(defeat?.045f:0);
        float appear=arrival*(1+.141f*Mathf.Sin(arrival*Mathf.PI));
        p.walker.localScale=Vector3.Scale(bind,new Vector3(1+squash*.18f,1-squash,1+squash*.18f))*appear;
        float hop=celebrate?Mathf.Abs(Mathf.Sin(clock*5.3f))*.245f:0;
        p.walker.localPosition=Vector3.up*(Mathf.Abs(step)*.052f+hop);
        chest.localRotation=Quaternion.Euler(motion*10+1.5f*Mathf.Sin(clock*3)+action*4-hit*17+(defeat?15:0),step*7+action*5,-swivel*.23f);
        head.localRotation=Quaternion.Euler(defeat?18:p.pitch*.41f-motion*5-recoil*2.8f,-step*5,(defeat?7:2)*Mathf.Sin(clock*2.6f));
        locks.localRotation=Quaternion.Euler(2*Mathf.Sin(clock*4)+step*7,swivel*.31f,Mathf.Sin(clock*4)*1.6f);
        gauge.localScale=new Vector3(1,Mathf.Clamp(p.tank*.01f,.04f,1),1);
        bool roller=slot==1 || slot==7;
        for(int i=0;i<2;i++) {
            var l=limbs[i];
            float side=i==0?1:-1;
            float kick=(relative.z<-.35f?-1:1)*step*side;
            float swing=air?32*side:Mathf.Max(0,-Mathf.Cos(cycle)*side)*stride*34;
            l.thigh.localRotation=Quaternion.Euler(air?-24+side*29:-kick*35-swing*.42f-landing*70,swivel,side*(4+motion*2));
            l.shin.localRotation=Quaternion.Euler(air?36+swing*.6f:swing+landing*134,0,0);
            l.foot.localRotation=Quaternion.Euler(air?12:kick*18-swing*.33f-landing*60,side*6,0);
            bool grip=i==0;
            float aim=action*(Mathf.Clamp(p.pitch,-40,48)*.65f-16);
            float arm=grip?-12+aim+kick*7*(1-action)-recoil*9:-4+kick*24-action*37;
            if(celebrate) arm=grip?-137:16;
            if(defeat) arm=3;
            l.arm.localRotation=Quaternion.Euler(arm,grip?0:action*18,side*(celebrate?35:air?27:6));
            l.elbow.localRotation=Quaternion.Euler(grip?-11+aim*.22f:air?-26:-7-action*7,grip?-9:action*20,0);
            l.palm.localRotation=Quaternion.Euler(6,0,0);
        }
        tool.rotation=p.Facing*Quaternion.Euler(celebrate?-78:defeat?35:roller?1:Mathf.Lerp(6,p.pitch,action)-recoil*5,0,slot==4?clock*430:0);
    }
}
