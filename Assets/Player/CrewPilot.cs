using UnityEngine;

// The hand and leg solvers act on a single player rig shared with the equipped garment.
public sealed class CrewPilot : Performer {
    readonly CastRig rig;
    readonly FryRig fry;
    readonly RippleRig ripple;
    readonly Arm[] arms=new Arm[2];
    readonly FieldMotion movement;
    Transform tool,second;
    int finish,slot=-1,previousShot;
    float arrival=1,aim,kick,hit;
    bool submerged;
    public bool hideWeapon;
    bool Alternate=>slot==5?(finish&1)!=0:slot==7&&(finish&2)!=0;
    public FieldMotion Motion=>movement;
    sealed class Arm {
        public readonly FieldMotion.Chain chain;
        public readonly CastRig.Joint shoulder;
        public readonly Transform grip;
        public readonly Vector3 anchor;
        public readonly float side;
        public Arm(CastRig rig,string label,float side) {
            this.side=side;
            chain=new FieldMotion.Chain(rig,"Arm","Fore","Hand",label);
            shoulder=rig["Collar"+label];
            grip=rig["Hand"+label].Mount();
            // Mount cancels the FBX bone roll. A translation on its parent must
            // use the same inverse basis as the rotation of the mount.
            anchor=new Vector3(side*.046f,-.061f,.023f);
            grip.localPosition=grip.localRotation*anchor;
        }
    }
    public CrewPilot(Pilot player,Color team,int style):base(player) {
        var look=Outfit.Read(style);
        finish=look.finish;
        rig=Wardrobe.Make(p.root,team,look);
        p.walker=rig.root;
        ripple=new RippleRig(p,team);
        if(look.fry!=0) {
            fry=new FryRig(p.walker);
            fry.root.localScale=Vector3.one*.689f;
        }
        arms[0]=new Arm(rig,"R",1);
        arms[1]=new Arm(rig,"L",-1);
        movement=new FieldMotion(p,rig);
    }
    public void ChangeFinish(int value) {
        if(finish==value)return;
        finish=value;slot=-1;
    }
    public override void Spawn() {
        arrival=aim=kick=hit=0;previousShot=p.shot;
        movement.Clear();
    }
    void Equip() {
        slot=p.kit;shell=null;
        if(tool) {tool.gameObject.SetActive(false);Object.Destroy(tool.gameObject);}
        if(second) {second.gameObject.SetActive(false);Object.Destroy(second.gameObject);second=null;}
        Transform Mount(Transform hand,string model) {
            var pivot=new GameObject("Grip").transform;
            pivot.SetParent(hand,false);
            var mesh=CastRig.Load(model,pivot,Color.clear);
            mesh.localPosition=slot switch {
                1=>new(0,0,.44f),2=>new(0,.084f,.29f),3=>new(0,-.23f,0),
                4=>new(0,.077f,.165f),5=>Alternate?new(0,-.007f,.36f):new(0,.018f,.005f),
                6=>new(0,.112f,.19f),7=>Alternate?new(0,-.045f,.42f):new(0,0,.433f),
                _=>(finish&4)==0?new(0,.052f,.17f):new(0,.078f,.212f)
            };
            if(slot==6)mesh.localRotation=Quaternion.Euler(0,180,0);
            pivot.localScale=Vector3.one*(slot switch {0=>.84f,1=>.94f,4=>.79f,7=>.94f,_=>1f});
            return pivot;
        }
        tool=Mount(arms[0].grip,Pico.Weapon(slot,finish));
        if(slot==6)second=Mount(arms[1].grip,"second-pistol");
    }

    Vector3 ForeGrip() => slot switch {
        1=>new(-.023f,.028f,.139f),
        2=>new(-.027f,.053f,.174f),
        4=>new(-.048f,.045f,.122f),
        7=>new(-.019f,.028f,.125f),
        _=>new(-.037f,.012f,.126f)
    };

    // Centre of the roller or brush head in grip space, before the equip scale.
    Vector3 Wheel=>slot==1?new(0,-.035f,.908f):new(0,.034f,.908f);
    float Radius=>slot==1?.163f:.129f;
    bool GroundTool=>slot==1 || (slot==7 && !Alternate);
    float GroundAngle(Vector3 start) {
        Vector3 c=Wheel*tool.localScale.x;
        float floor=p.Pos.y;
        if(p.body.enabled && p.grounded) {
            var origin=start+p.Facing*new Vector3(0,.22f,.658f);
            if(Physics.Raycast(origin,Vector3.down,out var hit,1.44f,1,QueryTriggerInteraction.Ignore) && hit.normal.y>.62f)
                floor=Mathf.Clamp(hit.point.y,p.Pos.y-.15f,p.Pos.y+.31f);
        }
        float sine=(start.y-floor-Radius*tool.localScale.x)/c.magnitude;
        float rolling=Mathf.Rad2Deg*(Mathf.Asin(Mathf.Clamp(sine,-.25f,.993f))+Mathf.Atan2(c.y,c.z));
        return Mathf.Lerp(rolling,18,movement.Flight);
    }
    public Vector3 Muzzle {
        get {
            if(!tool)return p.Eye;
            Vector3 point=slot switch {
                1=>Wheel,
                2=>new(0,.212f,.926f),
                3=>new(0,-.127f,.222f),
                4=>new(0,-.006f,.604f),
                5=>new(0,.03f,Alternate?.882f:.163f),
                6=>new(0,.125f,.455f),
                7=>Alternate?new(0,.012f,.99f):Wheel,
                _=>(finish&4)==0?new(0,.117f,.59f):new(0,.164f,.682f)
            };
            return (second && (previousShot&1)==0?second:tool).TransformPoint(point);
        }
    }

    void PoseHands(float tilt) {
        float step=movement.Swing,air=movement.Flight;
        var handRotation=Quaternion.Euler(tilt,0,0);
        bool twoHanded=!hideWeapon && (slot==0 || slot==2 || slot==4 || GroundTool);
        bool bow=!hideWeapon && slot==5 && !Alternate;
        for(int i=0;i<2;i++) {
            var arm=arms[i];float s=arm.side;
            bool grip=!hideWeapon && (i==0 || second);
            bool brace=i==1 && twoHanded;
            arm.shoulder.Turn(-aim*3,-s*aim*7,s*(celebrate?22:air*7));
            var wrist=Quaternion.Euler(grip?-35+tilt*.4f:brace?-63:-15,brace?24:0,s*(brace?-19:-33));
            Vector3 local;
            if(grip) {
                float travel=step*(1-aim);
                var rest=new Vector3(.225f*s,-.218f+.041f*travel,.291f+.039f*travel);
                var raised=new Vector3(.193f*s,0,.016f)+handRotation*new Vector3(0,-.041f,.376f-kick*.048f);
                if(twoHanded) {
                    rest.x=.103f;
                    raised.x=.083f;
                    raised.z-=.094f;
                    rest.z-=.018f;
                }
                if(GroundTool) {
                    rest=new Vector3(.112f,-.194f,.256f);
                    raised=new Vector3(.082f,-.205f,.272f);
                }
                if(slot==0 || slot==4) {
                    raised.y-=.062f;
                    raised.z+=.012f;
                    rest.y-=.018f;
                }
                if(slot==3) {
                    rest+=new Vector3(.096f,.039f,.046f);
                    raised+=new Vector3(.092f,.043f,.031f);
                }
                if(slot==6) {
                    rest.x=.274f*s;
                    raised.x=.227f*s;
                    if(i==(previousShot&1))raised.z+=kick*.051f;
                }
                if(bow) {
                    rest.x=.051f;raised.x=.035f;
                    rest.z+=.087f;raised.z+=.023f;
                }
                var hold=Vector3.Lerp(rest,raised,aim);
                var chest=rig["Chest"].Point;
                local=new Vector3(hold.x,chest.y+.064f+hold.y,chest.z+hold.z)-arm.chain.Origin-wrist*arm.anchor;
            } else {
                local=new Vector3(.076f*s,-.392f+.082f*Mathf.Abs(step)+.096f*air,.091f-.21f*step*s);
                if(brace || bow) {
                    var right=p.walker.InverseTransformPoint(arms[0].grip.position);
                    var offset=bow?new Vector3(-.046f,.015f,-.107f-kick*.123f):ForeGrip();
                    local=right+handRotation*offset-arm.chain.Origin-wrist*arm.anchor;
                }
            }
            if(celebrate)local=new Vector3(.286f*s,.303f,.155f);
            if(defeat)local=new Vector3(.052f*s,-.411f,.07f);
            var pole=new Vector3(.75f*s,-.98f,-.74f);
            var frame=Quaternion.Euler(0,-aim*15,0);
            arm.chain.ReachFor(arm.chain.Origin+local,pole,frame,wrist);
            if(i==0 && GroundTool && !hideWeapon && !celebrate && !defeat)
                handRotation=Quaternion.Euler(GroundAngle(arm.grip.position),0,0);
        }
        if(celebrate)handRotation=Quaternion.Euler(-56,40,0);
        tool.rotation=p.Facing*handRotation;
        if(second)second.rotation=celebrate?p.Facing*Quaternion.Euler(-56,-40,0):tool.rotation;
    }
    void Dive(float dt) {
        if(!submerged) {
            movement.Clear();
            aim=kick=hit=0;
            ripple.Enter();
            submerged=true;
        }
        // Weapon and buddy are children of the disabled walker. The swim rig is independent.
        ripple.Swim(dt);
    }
    public override void Animate(float dt) {
        if(slot!=p.kit)Equip();
        if(p.Diving && p.flight<=0) {Dive(dt);return;}
        if(submerged) {
            submerged=false;previousShot=p.shot;arrival=.61f;
        }
        bool visible=!hideWeapon;
        if(tool.gameObject.activeSelf!=visible)tool.gameObject.SetActive(visible);
        if(second && second.gameObject.activeSelf!=visible)second.gameObject.SetActive(visible);
        if(p.shot!=previousShot) {previousShot=p.shot;kick=1;}
        float blend=1-Mathf.Exp(-16*dt);
        aim=Mathf.Lerp(aim,p.firing || p.rounds>0 || (kick>.45f && slot==2)?1:0,blend);
        kick=Mathf.MoveTowards(kick,0,dt*6.3f);
        hit=Mathf.MoveTowards(Mathf.Max(hit,Mathf.Min(1,p.flash*4.9f)),0,dt*5);
        arrival=Mathf.Min(1,arrival+dt*4.2f);
        float scale=arrival*(1+.111f*Mathf.Sin(arrival*Mathf.PI));
        p.walker.localScale=Vector3.one*Mathf.Max(.014f,scale);
        p.walker.localPosition=Vector3.up*(celebrate?Mathf.Abs(Mathf.Sin(movement.Beat*5.3f))*.18f:0);
        movement.Advance(dt,aim,kick,hit,celebrate,defeat);
        float tilt=Mathf.Lerp(9,p.pitch,aim)-kick*5;
        if(GroundTool)tilt=36;
        if(slot==2)tilt+=9;
        if(slot==5 && !Alternate)tilt=Mathf.Clamp(tilt,-31,32);
        if(slot==7 && Alternate)tilt=-24+aim*34+kick*13;
        if(slot==3)tilt=3+kick*53;
        PoseHands(celebrate?-72:defeat?35:tilt);
        if(fry!=null) {
            float t=movement.Beat;
            fry.root.localPosition=new Vector3(-.641f,1.04f+.06f*Mathf.Sin(t*4),-.249f);
            fry.root.localRotation=Quaternion.Euler(-7,-12+movement.Swing*11+Mathf.Sin(t*2)*16,movement.Swing*4);
            fry.Swim(t,movement.Effort);
        }
    }
}
