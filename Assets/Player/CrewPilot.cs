using UnityEngine;

// Supplied full-body scans. Joint deltas are relative to each model's own authored pose.
public sealed class CrewPilot : Performer {
    readonly Color team;
    readonly CastRig rig;
    readonly FryRig fry;
    readonly Vector3 bind;
    readonly Limb[] limbs=new Limb[2];
    int finish;
    public void ChangeFinish(int value) {
        if(finish==value)return;
        finish=value;slot=-1;
    }
    bool alternate=>slot==5?(finish&1)!=0:slot==7&&(finish&2)!=0;
    public bool hideWeapon;
    readonly int body;
    Transform tool,second;
    int slot=-1,lastShot;
    float clock,cycle,action,recoil,landing,arrival=1,hit,swivel;
    bool grounded,dived;
    class Limb {
        public CastRig.Joint arm,elbow,thigh,shin,foot;
        public Transform palm;
    }
    public CrewPilot(Pilot pilot,Color tint,int style):base(pilot) {
        team=tint;
        var look=Outfit.Read(style);
        body=look.body;finish=look.finish;
        tint.a=.23f;
        var name=body switch {1=>"InklingVariant",2=>"Octoling",_=>"Inkling"};
        rig=new CastRig(name,p.root,tint,look.hair!=0 || (body==1 && look.hat!=0),look.clothes);
        p.walker=rig.root;
        p.drop=new GameObject("Submerged").transform;
        p.drop.SetParent(p.root,false);
        p.drop.gameObject.SetActive(false);
        var head=rig["Head"].Mount();
        var chest=rig["Chest"].Mount();
        if(look.fry==1) {
            fry=new FryRig(chest);fry.root.localScale=Vector3.one*.7f;
        }
        Vector3 center=body switch {1=>new(.012f,-.024f,.024f),2=>new(.01f,.018f,.011f),_=>new(0,.005f,0)};
        float fit=body==1?.95f:1;
        void Headwear(string key,Vector3 scale,Vector3 offset,float pitch=0) {
            CastRig.Part(key,head,center+offset*fit,scale*fit,new Vector3(pitch,0,body==1?14:0));
        }
        if(look.hair>0) {
            var hair=look.hair switch {1=>"hair-bob",2=>"hair-long",3=>"hair-spiky",_=>"hair-twintail"};
            float width=look.hair==4?1.178f:look.hair==3?1.03f:.981f;
            Headwear(hair,new(width,1.03f,look.hair==4?1.51f:1.12f),new(0,look.hair==3?.148f:look.hair==2?-.041f:.045f,-.022f));
        }
        if(look.hat>0) {
            float rise=look.hair==3?.162f:look.hair==0?0:.068f;
            if(look.hat==1) Headwear("cap-snapback",Vector3.one*.93f,new(0,.234f+rise,.096f),-5);
            else Headwear("helmet-horn",Vector3.one*.958f,new(0,.367f+rise,0));
        }
        if(look.phones>0)Headwear(look.phones==1?"headphones-pink":"headphones-dj",
            new(look.hair==0?.87f:1.01f,.838f,.72f),new(0,.074f,-.006f));
        if(look.glasses>0)Headwear(look.glasses==1?"glasses-round":"glasses-star",new(.585f,.501f,.566f),
            new(0,body==2?-.044f:-.025f,body==1?.099f:.058f),-4);
        if(look.clothes>0) {
            string garment=look.clothes switch {1=>"outfit-hoodie",2=>"outfit-jacket",3=>"outfit-sailor",_=>"outfit-sport"};
            CastRig.Part(garment,chest,new(body==1?.046f:0,body==1?-.057f:body==2?-.107f:-.142f,body==1?.135f:body==2?.117f:.136f),
                new(.706f,body==1?.423f:.503f,.418f),new(0,0,body==1?21:0));
        }
        for(int i=0;i<2;i++) {
            string side=i==0?"R":"L";
            limbs[i]=new Limb { arm=rig["Arm"+side],elbow=rig["Fore"+side],palm=rig["Hand"+side].Mount(),
                thigh=rig["Thigh"+side],shin=rig["Shin"+side],foot=rig["Foot"+side]};
        }
        bind=Vector3.one;
        cycle=pilot.id*1.25f;
    }
    public override void Spawn() {arrival=0;hit=landing=0;grounded=false;}
    void Equip() {
        slot=p.kit;shell=null;
        if(tool) {tool.gameObject.SetActive(false);Object.Destroy(tool.gameObject);}
        if(second) {second.gameObject.SetActive(false);Object.Destroy(second.gameObject);second=null;}
        Transform Mount(Transform hand,string model) {
            var pivot=new GameObject("Grip").transform;
            pivot.SetParent(hand,false);
            var mesh=CastRig.Load(model,pivot,Color.clear);
            mesh.localPosition=Grip(slot,alternate);
            pivot.localScale=Vector3.one*(slot switch {0=>.84f,1=>.94f,4=>.79f,7=>.94f,_=>1f});
            return pivot;
        }
        tool=Mount(limbs[0].palm,Pico.Weapon(slot,finish));
        if(slot==6) second=Mount(limbs[1].palm,"second-pistol");
    }
    static Vector3 Grip(int slot,bool alternate) {
        return slot switch {
            1=>new(0,0,.44f),2=>new(0,.084f,.29f),3=>new(0,-.175f,.043f),
            4=>new(0,.077f,.165f),5=>new(0,.07f,alternate?.36f:.14f),
            6=>new(0,.083f,.103f),7=>new(0,0,.43f),
            _=>new(0,.036f,.197f)
        };
    }
    public override void Animate(float dt) {
        if(slot!=p.kit) Equip();
        clock+=dt;
        float blend=1-Mathf.Exp(-17*dt);
        float motion=Mathf.Clamp01(p.velocity.magnitude/5.5f);
        if(p.Diving) {
            p.walker.gameObject.SetActive(!p.Hidden);
            tool.gameObject.SetActive(false);
            if(second)second.gameObject.SetActive(false);
            p.walker.localScale=Vector3.one*(p.form==Form.Flow?.33f:.51f);
            p.walker.localPosition=new Vector3(0,-.39f,0);
            dived=true;
            if(fry!=null) fry.root.gameObject.SetActive(false);
            return;
        }
        if(dived) {tool.gameObject.SetActive(true);if(second)second.gameObject.SetActive(true);landing=.36f;dived=false;if(fry!=null)fry.root.gameObject.SetActive(true);}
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
        rig["Chest"].Turn(motion*7+Mathf.Sin(clock*3)+action*3-hit*10+(defeat?11:0),step*5+action*7,-swivel*.15f);
        rig["Head"].Turn(defeat?13:p.pitch*.31f-motion*4-recoil*2,-step*4,(defeat?5:1.7f)*Mathf.Sin(clock*2.6f));
        if(fry!=null) {
            fry.root.localPosition=new Vector3(-.602f,.158f+.06f*Mathf.Sin(clock*4),-.16f);
            fry.root.localRotation=Quaternion.Euler(-7,-12+step*11+Mathf.Sin(clock*2)*16,step*4);
            fry.Swim(clock,motion);
        }
        bool roller=slot==1 || slot==7;
        for(int i=0;i<2;i++) {
            var l=limbs[i];
            float side=i==0?1:-1;
            float kick=(relative.z<-.35f?-1:1)*step*side;
            float swing=air?32*side:Mathf.Max(0,-Mathf.Cos(cycle)*side)*stride*34;
            float strideScale=body==1?.46f:.84f;
            l.thigh.Turn((air?-24+side*21:-kick*35-swing*.42f-landing*60)*strideScale,swivel*.32f,side*motion*3);
            l.shin.Turn((air?36+swing*.6f:swing+landing*112)*strideScale,0,0);
            l.foot.Turn(air?12:kick*13-swing*.3f-landing*46,side*4,0);
            bool grip=i==0 || slot==6;
            float aim=action*(Mathf.Clamp(p.pitch,-40,48)*.65f-16);
            float arm=grip?-12+aim+kick*7*(1-action)-recoil*9:-4+kick*24-action*37;
            if(celebrate) arm=grip?-137:16;
            if(defeat) arm=3;
            float f=body==0?1:body==1?.18f:.36f;
            l.arm.Turn(arm*f,grip?0:action*9,side*(celebrate?19:air?14:2)*f);
            l.elbow.Turn((grip?-19+aim*.22f:air?-18:-4-action*7)*f,grip?-6:action*8,0);
        }
        tool.gameObject.SetActive(!hideWeapon);
        if(second)second.gameObject.SetActive(!hideWeapon);
        float tilt=roller ? Mathf.Lerp(27,slot==1?34:39,action)-recoil*18 : Mathf.Lerp(9,p.pitch,action)-recoil*5;
        if(slot==7 && alternate) tilt=-24+action*34+recoil*13;
        if(slot==3) tilt=6+recoil*48;
        tool.rotation=p.Facing*Quaternion.Euler(celebrate?-78:defeat?35:tilt,0,0);
        if(second) second.rotation=tool.rotation;
    }
}
