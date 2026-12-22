using UnityEngine;

// The hand and leg solvers act on a single player rig shared with the equipped garment.
public sealed partial class CrewPilot : Performer {
    readonly CastRig rig;
    readonly FryRig fry;
    readonly RippleRig ripple;
    readonly Arm[] arms=new Arm[2];
    readonly FieldMotion movement;
    readonly int avatar;
    Transform tool,second;
    Gear gear,other;
    readonly Color dye;
    readonly float capacity;
    int finish,slot=-1,previousShot;
    float arrival=1,surface=1,aim,kick,hit;
    bool submerged;
    public bool hideWeapon;
    float resultTime;
    public bool Alternate=>slot==5?(finish&1)!=0:slot==7&&(finish&2)!=0;
    public FieldMotion Motion=>movement;
    public float Warmth=>tool && tool.gameObject.activeInHierarchy?gear.Heat:0;
    // Clicks of the winding barrel or dial, for whoever makes the sound.
    public int Clicks=>gear?.Clicks ?? 0;
    public float Pace=>gear?.Pace ?? 0;
    sealed class Arm {
        public readonly FieldMotion.Chain chain;
        public readonly CastRig.Joint shoulder;
        public readonly Transform grip;
        public readonly Vector3 anchor;
        public readonly float side;
        // The shoulder blade follows the arm: round the ribs on a reach across, up on a raise.
        float round,raise;
        public void Follow(float dt) {
            var d=chain.Upper;float k=1-Mathf.Exp(-16*dt);
            float across=Mathf.Clamp01(-side*d.x+.55f);
            round=Mathf.Lerp(round,d.z>0?Mathf.Min(1,d.z*1.25f)*(15+17*across):d.z*9,k);
            raise=Mathf.Lerp(raise,20*Mathf.Clamp01(d.y+.22f),k);
        }
        public void Blade(float x,float y,float z)=>shoulder.Turn(x,y-side*round,z+side*raise);
        readonly SkinnedMeshRenderer fingers;
        readonly int key=-1,peace=-1,spread=-1;
        int gesture=-1;
        public void Sign(float value,bool victory) {
            int next=value<=0?-1:victory?peace:spread;
            if(gesture>=0 && gesture!=next)fingers.SetBlendShapeWeight(gesture,0);
            gesture=next;
            if(next>=0)fingers.SetBlendShapeWeight(next,100*value);
        }
        float curl=-1;
        public void Curl(float value,float dt) {
            if(key<0)return;
            value=Mathf.Clamp01(value)*100;
            float angle=curl<0?value:Mathf.MoveTowards(curl,value,dt*820);
            if(angle==curl)return;
            fingers.SetBlendShapeWeight(key,angle);
            curl=angle;
        }
        public Arm(CastRig rig,string label,float side) {
            this.side=side;
            chain=new FieldMotion.Chain(rig,"Arm","Fore","Hand",label);
            shoulder=rig["Collar"+label];
            grip=rig["Hand"+label].Mount();
            // Mount cancels the FBX bone roll. A translation on its parent must
            // use the same inverse basis as the rotation of the mount.
            anchor=rig.Popo?new Vector3(side*.050f,-.085f,-.009f):new Vector3(side*.046f,-.061f,.023f);
            grip.localPosition=grip.localRotation*anchor;
            string target="Grip"+label;
            foreach(var skin in rig.root.GetComponentsInChildren<SkinnedMeshRenderer>()) {
                var mesh=skin.sharedMesh;
                if(!mesh)continue;
                for(int i=0;i<mesh.blendShapeCount;i++) {
                    string name=mesh.GetBlendShapeName(i);
                    if(name.EndsWith(target,System.StringComparison.Ordinal)) {fingers=skin;key=i;}
                    if(name.EndsWith("Peace"+label,System.StringComparison.Ordinal))peace=i;
                    if(name.EndsWith("Spread"+label,System.StringComparison.Ordinal))spread=i;
                }
                if(key>=0)return;
            }
        }
    }
    public CrewPilot(Pilot player,Color team,int style,Rules rules=null):base(player) {
        var look=Outfit.Read(style);
        finish=look.finish;
        dye=team;dye.a=1;capacity=rules?.capacity??p.tank;
        rig=Wardrobe.Make(p.root,team,look);
        p.walker=rig.root;
        ripple=new RippleRig(p,team,Wardrobe.Body(look));
        if(look.fry!=0) {
            fry=new FryRig(p.walker,dye);
            fry.root.localScale=Vector3.one*.689f;
        }
        arms[0]=new Arm(rig,"R",1);
        arms[1]=new Arm(rig,"L",-1);
        avatar=look.body==3?1:look.body;
        movement=new FieldMotion(p,rig,look.body);
        pack=new Reservoir(rig,team,rules,p.tank,Wardrobe.Body(look));
    }
    public void ChangeFinish(int value) {
        if(finish==value)return;
        finish=value;slot=-1;
    }
    public override void Spawn() {
        arrival=aim=kick=hit=0;ResetActions();
        movement.Clear();
    }
    void Equip() {
        // Switching gear and attacking can land in the same simulation tick.
        int lastShot=previousShot;
        slot=p.kit;shell=null;ResetActions();
        previousShot=lastShot;
        if(tool) {tool.gameObject.SetActive(false);Object.Destroy(tool.gameObject);}
        if(second) {second.gameObject.SetActive(false);Object.Destroy(second.gameObject);second=null;other=null;}
        size=slot switch {0=>.94f,1=>.94f,3=>1.16f,4=>.88f,7=>.94f,_=>1f};
        Transform Mount(Transform hand,string model,out Gear parts) {
            var pivot=new GameObject("Grip").transform;
            pivot.SetParent(hand,false);
            var mesh=CastRig.Load(model,pivot,dye);
            parts=new Gear(model,mesh);
            mesh.localPosition=slot switch {
                1=>new(.054f,0,.44f),2=>new(.02f,.084f,.29f),3=>new(.163f,-.268f,.046f),
                4=>new(.027f,.077f,.165f),5=>Alternate?new(-.138f,.007f,.336f):new(0,.018f,.005f),
                6=>new(model=="second-pistol"?0:-.044f,.112f,.224f),7=>Alternate?new(0,-.045f,.42f):new(-.012f,0,.433f),
                _=>(finish&4)==0?new(0,.052f,.17f):new(0,.078f,.212f)
            };
            mesh.localPosition-=Vector3.forward*Choke;
            if(slot==6)mesh.localRotation=Quaternion.Euler(0,180,0);
            pivot.localScale=Vector3.one*size;
            return pivot;
        }
        tool=Mount(arms[0].grip,Pico.Weapon(slot,finish),out gear);
        if(slot==6)second=Mount(arms[1].grip,"second-pistol",out other);
        equip=0;
    }

    // Roller axle and brush tip in grip coordinates before the equip scale.
    Vector3 Wheel=>slot==1?new(0,-.035f,.908f-Choke):new(-.012f,.034f,.908f-Choke);
    // Popo takes the long shafts further down, both hands below the chin.
    float Choke=>rig.Popo && GroundTool?.055f:0;
    bool GroundTool=>slot==1 || (slot==7 && !Alternate);
    public Vector3 Muzzle {
        get {
            if(!tool)return p.Eye;
            Vector3 point=slot switch {
                1=>Wheel,
                2=>new(0,.212f,.926f),
                3=>new(.163f,-.165f,.268f),
                4=>new(0,-.006f,.604f),
                5=>Alternate?new(-.138f,.044f,.858f):new(0,.03f,.163f),
                6=>new((previousShot&1)==0?0:-.044f,.125f,.49f),
                7=>Alternate?new(0,.012f,.99f):Wheel,
                _=>(finish&4)==0?new(0,.117f,.59f):new(0,.164f,.682f)
            };
            return (second && (previousShot&1)==0?second:tool).TransformPoint(point);
        }
    }

    // Keep hands outside the front of the garment and below the face. The
    // supporting wrist follows the pelvis, the relaxed one hangs from the arm.
    static Quaternion PalmForward(float s,float roll) {
        var palm=new Vector3(-s*.7986f,-.6018f,0);
        var fingers=new Vector3(s*.5047f,-.6698f,.5446f);
        return Quaternion.AngleAxis(roll,Vector3.forward)*Quaternion.Inverse(Quaternion.LookRotation(palm,fingers));
    }
    void FittingPose(float dt) {
        float time=movement.Beat;
        float cycle=Mathf.Repeat(time,7.57f);
        float hello=movement.Gesture;
        foreach(var arm in arms) {
            float s=arm.side;
            arm.Sign(avatar==0 && s<0 || avatar==1 && s>0?hello:0,avatar==0);
            bool hip=avatar==0?s>0:avatar==2 && s<0;
            float swing=Mathf.Sin(time*1.68f+s)*.018f;
            float poise=movement.Poise;
            arm.shoulder.Turn(0,hip?s*7:0,s*(hip?5:-3));
            if(hip) {
                var pose=movement.Hip+new Vector3(.191f*s,.09f,.073f+swing*.4f);
                var wrist=Quaternion.Euler(-32,-14*s,-62*s);
                arm.chain.ReachFor(pose,new Vector3(s,.13f,-.38f),Quaternion.identity,wrist);
                arm.Curl(.26f,dt);
            } else {
                float bend=avatar==1 && s>0?.063f:0;
                var pose=arm.chain.Origin+new Vector3(.089f*s+.021f*poise,
                    -.403f+bend+swing*.35f,.049f+swing*s+bend*1.45f);
                var wrist=Quaternion.Euler(-14-bend*310,0,-36*s);
                if(hello>0 && (avatar!=1 || s>0)) {
                    // A quick wave off the shoulder keeps both the logo and
                    // expression visible from the fitting camera.
                    float flutter=Mathf.Sin((cycle-1.45f)*12);
                    var greeting=arm.chain.Origin+new Vector3(s*(.303f+.018f*flutter),.075f,.158f);
                    var angle=PalmForward(s,-8+20*flutter);
                    var elbow=new Vector3(.1f,-1,-.37f);
                    if(avatar==0) {
                        // Send a V-sign just outside the cheek.
                        greeting=rig["Head"].Point+new Vector3(-.334f,-.128f+.009f*flutter,.205f);
                        angle=PalmForward(s,8+4*flutter);
                        elbow=new Vector3(-1,-.64f,-.3f);
                    } else if(avatar==2) {
                        greeting=movement.Chest+new Vector3(.070f,.046f,.203f);
                        angle=Quaternion.Euler(-36,16,106);
                        elbow=new Vector3(.86f,-1,-.27f);
                    }
                    pose=Vector3.Lerp(pose,greeting,hello);
                    wrist=Quaternion.Slerp(wrist,angle,hello);
                    var pole=Vector3.Lerp(new Vector3(.85f*s,-.93f,-.73f),elbow,hello);
                    arm.chain.ReachFor(pose,pole,Quaternion.identity,wrist);
                    arm.Curl(.44f*(1-hello),dt);
                } else Bend(arm,pose,wrist,avatar==1?.44f:.17f,dt);
            }
        }
    }

    static float Hop(float t)=>t<.34f?4*t/.34f*(1-t/.34f):0;
    // A tumble is one full turn about the axis across the way it goes, curled up around the middle.
    float rolled=1;
    Vector3 rollAxis=Vector3.right;
    void Somersault(float dt) {
        if(p.form==Form.Tumble) {
            if(rolled>=1) {
                rolled=0;
                var way=Quaternion.Inverse(p.Facing)*Vector3.ProjectOnPlane(p.velocity,Vector3.up);
                rollAxis=way.sqrMagnitude>.1f?Vector3.Cross(Vector3.up,way.normalized):Vector3.right;
            }
        }
        if(rolled>=1) {p.walker.localRotation=Quaternion.identity;return;}
        rolled=Mathf.Min(1,rolled+dt/.33f);
        float t=rolled*rolled*(3-2*rolled),curl=Mathf.Sin(rolled*Mathf.PI);
        var turn=Quaternion.AngleAxis(360*t,rollAxis);
        var size=p.walker.localScale;size.y*=1-.36f*curl;size.x*=1+.12f*curl;size.z*=1+.12f*curl;p.walker.localScale=size;
        var pivot=Vector3.up*(.74f-.24f*curl);
        p.walker.localRotation=turn;
        p.walker.localPosition=pivot-turn*pivot+Vector3.up*(.05f*curl);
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
            submerged=false;ResetActions();surface=pumpTime=0;
        }
        bool visible=!hideWeapon && !celebrate;
        if(tool.gameObject.activeSelf!=visible)tool.gameObject.SetActive(visible);
        if(second && second.gameObject.activeSelf!=visible)second.gameObject.SetActive(visible);
        var action=Actions(dt);
        hit=Mathf.MoveTowards(Mathf.Max(hit,Mathf.Min(1,p.flash*4.9f)),0,dt*5);
        arrival=Mathf.Min(1,arrival+dt*4.2f);
        float scale=arrival*(1+.111f*Mathf.Sin(arrival*Mathf.PI));
        // Out of the ink: pressed low, a stretch past full height, then at rest.
        surface=Mathf.Min(1,surface+dt*3.9f);
        float late=1-surface;
        float tall=(1-.44f*late*late*Mathf.Cos(2.5f*Mathf.PI*surface))*(1+movement.Stretch+Rouse),wide=1/Mathf.Sqrt(tall);
        p.walker.localScale=new Vector3(wide,tall,wide)*Mathf.Max(.014f,scale);
        resultTime=celebrate?resultTime+dt:0;
        float u=Mathf.Clamp01((resultTime-.2f)/.49f);
        float hop=4*u*(1-u);
        p.walker.localPosition=Vector3.up*(hop*(avatar==0?.19f:avatar==1?.15f:.085f)+.30f*Hop(castTime));
        Somersault(dt);
        movement.CheerTime=resultTime;
        bool fitting=hideWeapon && !celebrate && !defeat;
        movement.Advance(dt,aim,kick,hit,celebrate,defeat,action,fitting);
        if(fitting)FittingPose(dt);
        else {
            foreach(var arm in arms) {
                float lift=Mathf.SmoothStep(0,1,(resultTime-.14f)/.22f);
                arm.Sign(avatar==1 || arm.side<0?lift:0,avatar==0);
            }
            PoseHands(dt);
            Work(dt);
        }
        pack.Pose(this,dt);
        rig.Expression(p,dt,celebrate,defeat,avatar,movement,fitting);
        rig.FollowHair(p,dt);
        if(fry!=null) {
            float t=movement.Beat;
            fry.root.localPosition=new Vector3(-.641f,1.04f+.06f*Mathf.Sin(t*4),-.249f);
            fry.root.localRotation=Quaternion.Euler(-7,-12+movement.Swing*11+Mathf.Sin(t*2)*16,movement.Swing*4);
            fry.Swim(t,movement.Effort);
        }
    }
}
