using UnityEngine;
using static UnityEngine.Mathf;

// The controller moves the player. The pose follows displacement, including interpolated remote positions.
public sealed partial class FieldMotion {
    internal sealed class Chain {
        readonly CastRig.Joint first,mid,tip,cap,collar,shoulder,roll,wrist;
        readonly Vector3 a,b;
        readonly float upper,lower;
        public float Reach=>upper+lower-(roll==null?.009f:.003f);
        public Vector3 Origin=>first.Point;
        public Vector3 End=>tip.Point;
        // Direction of the upper link in the character's frame.
        public Vector3 Upper=>(first.Rotation*a)/upper;
        public Chain(CastRig rig,string one,string two,string three,string side) {
            first=rig[one+side];mid=rig[two+side];tip=rig[three+side];
            bool arm=one=="Arm";
            cap=rig[(arm?"Elbow":"Knee")+side];
            if(arm) {
                collar=rig["Collar"+side];shoulder=rig["Deltoid"+side];
                roll=rig["Twist"+side];wrist=rig["Wrist"+side];
            }
            a=mid.rest-first.rest;b=tip.rest-mid.rest;
            upper=a.magnitude;lower=b.magnitude;
        }
        public void ReachFor(Vector3 target,Vector3 pole,Quaternion frame,Quaternion orientation) {
            var origin=first.Point;
            var direction=target-origin;
            float distance=Clamp(direction.magnitude,Abs(upper-lower)+.014f,Reach);
            if(direction.sqrMagnitude<.000001f)direction=Vector3.down;
            direction.Normalize();
            Vector3 bend=Vector3.ProjectOnPlane(pole,direction);
            if(bend.sqrMagnitude<.00001f)bend=Vector3.ProjectOnPlane(Vector3.up,direction);
            float along=(upper*upper-lower*lower+distance*distance)/(2*distance);
            var hinge=direction*along+bend.normalized*Sqrt(Max(0,upper*upper-along*along));
            var proximal=Quaternion.FromToRotation(frame*a,hinge)*frame;
            Pose(proximal,Hinge(proximal,direction*distance-hinge,frame),orientation);
        }
        // The elbow only folds. All roll of the hand is left to the twist bones, so the sleeve cannot wring itself shut.
        Quaternion Hinge(Quaternion proximal,Vector3 link,Quaternion frame)=>roll==null?
            Quaternion.FromToRotation(frame*b,link)*frame:Quaternion.FromToRotation(proximal*b,link)*proximal;
        void Pose(Quaternion proximal,Quaternion distal,Quaternion end) {
            first.Orient(proximal);
            mid.Orient(distal);
            tip.Orient(end);
            // Branch bones maintain the joint cross-section even at deep flexion.
            cap.Orient(Quaternion.Slerp(proximal,distal,.5f));
            if(roll==null)return;
            shoulder.Orient(Quaternion.Slerp(collar.Rotation,proximal,.54f));
            // Extract pronation about the actual forearm axis. Wrist flexion
            // must not pull the middle of the sleeve away from the bone.
            Quaternion delta=Quaternion.Inverse(distal)*end;
            Vector3 axis=b/lower;
            float projected=delta.x*axis.x+delta.y*axis.y+delta.z*axis.z;
            float twist=2*Rad2Deg*Atan2(projected*(delta.w<0?-1:1),Abs(delta.w)+.0001f);
            float amount=Clamp(twist,-125,125)*SmoothStep(0,1,Abs(delta.w)*5);
            var fore=distal*Quaternion.AngleAxis(amount*.61f,axis);
            roll.Orient(fore);
            wrist.Orient(Quaternion.Slerp(fore,end,.58f));
        }
        // Blend in rotation space, retaining bone lengths even on the frame
        // where a hand releases or recaptures the weapon.
        public void SwingArm(Vector3 humerus,Vector3 forearm,Quaternion hand,float weight) {
            if(weight<=0)return;
            var proximal=Quaternion.FromToRotation(a,humerus);
            Pose(Quaternion.Slerp(first.Rotation,proximal,weight),
                 Quaternion.Slerp(mid.Rotation,Hinge(proximal,forearm,Quaternion.identity),weight),
                 Quaternion.Slerp(tip.Rotation,hand,weight));
        }
    }
    readonly Pilot p;
    readonly int avatar;
    readonly bool popo;
    // Leg length against the first crew. Shorter legs take shorter, quicker steps.
    readonly float size;
    float rest;
    internal float Gesture {get;private set;}
    internal float Wink {get;private set;}
    internal float Eyes {get;private set;}
    internal float Poise {get;private set;}
    internal Vector3 Hip=>hips.Point;
    readonly CastRig.Joint hips,spine,chest,neck,head;
    readonly Leg[] legs;
    Vector3 previous,visualOffset,velocity,direction,acceleration;
    float phase,speed,strength,bodyTurn,air,airTime,landingTime,impact,clock,prevYaw,spin,terrain,grade;
    float headYaw,headPitch,lead,breath,slope,turnSpeed,lastFall,balance,bank;
    bool wasAir,started;
    internal float FollowThrough {get;private set;}
    public float Swing {get;private set;}
    public bool Stepped {get;private set;}
    public float Effort=>strength;
    public float Flight=>air;
    // 1 at take-off, 0 at the top, -1 in a full fall.
    internal float Rise=>Clamp(p.vertical/7,-1,1);
    internal float CheerTime;
    public float Beat=>clock;
    public bool Planted(int side)=>legs[side].locked;
    public Vector3 Ankle(int side)=>legs[side].chain.End;
    internal float VerticalSway {get;private set;}
    internal float Turn=>spin;
    internal float Brace {get;private set;}
    // Extra turn of the chest behind a two-handed tool.
    internal float Open;
    internal float Run {get;private set;}
    internal float Landing {get;private set;}
    internal Vector3 Chest=>chest.Point;
    static float Follow(float rate,float dt)=>1-Exp(-rate*dt);
    static float Weight(float from,float to,float t)=>SmoothStep(0,1,InverseLerp(from,to,t));

    public FieldMotion(Pilot pilot,CastRig rig,int body=0) {
        p=pilot;popo=body==3;avatar=popo?1:body;
        hips=rig["Hips"];spine=rig["Spine"];chest=rig["Chest"];neck=rig["Neck"];head=rig["Head"];
        size=(hips.rest.y-.112f)/.553f;
        legs=new[]{new Leg(rig,"R",1),new Leg(rig,"L",-1)};
        clock=p.id*.713f+body*.429f;
        Clear();
    }

    public void Clear() {
        started=wasAir=Stepped=false;
        Swing=Landing=VerticalSway=Run=0;
        Brace=rest=Poise=phase=air=strength=speed=terrain=spin=bodyTurn=0;
        stretch=nodding=rolling=surge=default;Stretch=0;
        balance=bank=turnSpeed=airTime=impact=lastFall=grade=slope=headYaw=0;
        headPitch=p.pitch;
        direction=velocity=visualOffset=acceleration=Vector3.zero;
        foreach(var leg in legs)leg.Reset();
    }

    // A remote pilot may be sampled for several render frames between updates.
    // Distribute irregular position updates across the rendered pose only. Walking
    // on the local machine always uses the controller's actual displacement.
    Vector3 Sample(float dt) {
        var delta=p.Pos-previous;
        delta.y=0;
        if(!started || delta.sqrMagnitude>1.21f) {
            Clear();started=true;delta=Vector3.zero;prevYaw=p.yaw;
        } else if(!p.localView && p.body.enabled) {
            var expected=p.velocity;expected.y=0;
            expected=Vector3.ClampMagnitude(expected,7.8f)*dt;
            var lag=visualOffset;
            visualOffset=Vector3.ClampMagnitude((lag+expected-delta)*Exp(-16*dt),.165f);
            p.walker.position+=visualOffset;
            delta+=visualOffset-lag;
        } else visualOffset=Vector3.zero;
        previous=p.Pos;
        return p.body.enabled?Vector3.ClampMagnitude(delta,7.8f*dt):Vector3.zero;
    }

    void Jump(float dt,bool airborne) {
        if(airborne) {
            if(!wasAir) {
                // Leave the support leg behind at take-off, then bring it through.
                lead=Cos(phase*2*PI)<0?1:-1;
                if(p.vertical>3)stretch.speed+=1.15f;
                airTime=lastFall=0;
            }
            airTime+=dt;
            lastFall=Max(lastFall,-Min(p.vertical,p.velocity.y));
        } else if(wasAir) {
            stretch.speed-=Clamp(lastFall*.24f,.35f,2.3f);nodding.speed+=Clamp(lastFall*17,20,150);
            impact=Max(Clamp01(lastFall*.13f),Weight(.05f,.38f,airTime));
            landingTime=0;
        }
        wasAir=airborne;
        air=Lerp(air,airborne?1:0,Follow(airborne?21:32,dt));
        // Knees give, push back slightly past standing height, then settle.
        Landing=landingTime<.7f?impact*2.3f*Exp(-9*landingTime)*Sin(13*landingTime):0;
        landingTime+=dt;
    }
    // A slightly loose spring. The pose arrives early, passes its target and comes back.
    struct Spring {
        public float at,speed;
        public float Step(float target,float pull,float drag,float dt) {
            int n=CeilToInt(dt*120);float h=dt/n;
            for(int i=0;i<n;i++) {speed+=((target-at)*pull-speed*drag)*h;at+=speed*h;}
            return at;
        }
    }
    Spring stretch,nodding,rolling,surge;
    // Height of the whole body: long on the way up, short on contact.
    internal float Stretch {get;private set;}

    // Short glances with a held focus and a slower return. The chin leads
    // the weight transfer. Keep the camera and actual aim independent.
    static float Accent(float t,float start,float rise,float hold,float fall) {
        float u=t-start;
        return Weight(0,rise,u)*(1-Weight(rise+hold,rise+hold+fall,u));
    }

    public void Advance(float dt,float aim,float kick,float hit,bool victory,bool defeat,Vector3 action=default,bool fitting=false) {
        Stepped=false;
        dt=Clamp(dt,.00001f,.075f);
        clock+=dt;
        float inhale=clock*(avatar==0?2.89f:avatar==1?2.21f:2.56f);
        breath=Sin(inhale-.21f*Cos(inhale));
        var delta=Sample(dt);
        // Vertical speed crosses zero at the apex. Remain airborne until contact.
        bool airborne=p.flight>0 || p.vertical>1 || !p.grounded && (wasAir || p.vertical< -2.1f || Abs(p.velocity.y)>1.8f);
        Jump(dt,airborne);

        var inverse=Quaternion.Inverse(p.Facing);
        float yawDelta=DeltaAngle(prevYaw,p.yaw);prevYaw=p.yaw;
        float blend=Follow(17,dt);
        spin=Lerp(spin,p.body.enabled?Clamp(yawDelta/(182*dt),-1,1):0,blend);
        var frameVelocity=delta/dt;
        velocity=Vector3.Lerp(velocity,frameVelocity,blend);
        speed=Lerp(speed,frameVelocity.magnitude,blend);
        // Magnitude and direction are filtered separately. During a reversal the
        // stride collapses through zero instead of swapping both legs in one tick.
        direction=inverse*velocity/Max(.44f,speed);
        float climb=airborne?Clamp(p.vertical,-9,8):0;
        Stretch=Clamp(stretch.Step(climb>0?climb*.0085f:climb*-.0045f,430,25,dt),-.15f,.12f);
        acceleration=Vector3.Lerp(acceleration,Vector3.ClampMagnitude(frameVelocity-velocity,4),Follow(13,dt));
        var push=inverse*acceleration;
        if(p.jolt!=Vector3.zero) {
            var blow=inverse*p.jolt*(1-.35f*Brace);p.jolt=Vector3.zero;
            nodding.speed+=blow.z*175;rolling.speed-=blow.x*165;
            surge.speed=Clamp(surge.speed+blow.z*230,-330,330);bank-=blow.x*9;
            stretch.speed-=1.7f;
        }
        strength=Lerp(strength,Weight(.04f,.97f,speed),Follow(22,dt));
        // Keep the sight line steady while moving under fire. A short release
        // blends back to the free sprint between bursts.
        Brace=Lerp(Brace,Max(aim,p.firing || p.charge>.03f?1:0),Follow(p.firing?23:9,dt));
        Run=Weight(1.92f,5.33f,speed)*(1-.63f*Brace);
        float side=Abs(direction.x);
        float lateral=side*side;
        float strafe=lateral*Lerp(.7f,1,aim);
        // Keep walking cadence below running cadence. Hand off to shorter,
        // flatter recovery steps when backing up or moving across the sight.
        float backpedal=Weight(-.15f,-.86f,direction.z);
        // A walking step includes double support. At speed both feet leave
        // the ground between pushes. Scale frequency continuously with travel.
        float stride=Lerp(.662f+.24f*speed,.746f+.405f*speed,Run)
            *(1-.097f*strafe-.078f*backpedal)*Lerp(1,size,Lerp(1,.72f,Run));
        float half=Lerp(.273f,.248f-.052f*slope,Run)-strafe*.054f-backpedal*.036f;
        half*=size;
        float duty=Min(Lerp(.58f,.219f,Run),half*2/stride);
        float pivot=Clamp01(Abs(spin)*2.2f)*(1-strength);
        if(!airborne)phase=Repeat(phase+Max(delta.magnitude/stride,Min(Abs(yawDelta)/77f,.167f)*(1-strength)),1);
        if(strength<.005f && pivot<.04f)phase=0;

        // Keep moving sideways while facing the target. The hips turn into the
        // travel direction, the shoulders counter-rotate, and the eyes track aim.
        float forward=direction.z;
        float reverse=Weight(-.79f,-.23f,forward)*2-1;
        float bearing=Atan2(direction.x,Abs(forward)+.08f)*Rad2Deg;
        float turn=bearing*Lerp(.77f,.49f,aim)*reverse*strength;
        bodyTurn=SmoothDampAngle(bodyTurn,turn,ref turnSpeed,.088f,328,dt);
        float cycle=phase*2*PI;
        float support=cycle-PI*duty;
        float motion=strength*(1-air);
        // The right foot is under the hip at midstance. The opposite
        // shoulder leads the next passing pose by a small fraction of a beat.
        Swing=-Sin(support-.045f+.12f*Run)*motion*Lerp(reverse,forward,.34f);
        FollowThrough=Cos(support)*motion;
        float load=Sin(support-.18f)*motion;
        float hipYaw=bodyTurn-(8.7f+Run*1.5f)*Swing;
        float weight=Cos(support);
        balance=Lerp(balance,Max(0,forward)*motion*(7+11.5f*Run)+Brace*7+backpedal*motion*3+grade*motion*6,Follow(12,dt));
        surge.Step(push.z*(3.3f-1.5f*Brace),210,17,dt);
        bank=Lerp(bank,Clamp(-direction.x*motion*10-spin*4-push.x*1.6f,-17,17),Follow(14,dt));
        float dip=Accent(CheerTime,0,.12f,0,.115f)+.77f*Accent(CheerTime,.645f,.111f,0,.24f);
        float rising=air*Clamp(p.vertical/7,-1,1);
        float lean=9*dip+balance+surge.at+Landing*(10+5*impact)+air*(3+4*Run)+rising*(5-2*Brace);
        float roll=bank+motion*(1-.59f*Brace)*(2.4f+3.7f*Run)*Cos(support-.42f);
        float ease=(1-strength)*(1-air)*(1-pivot);
        float quiet=ease*(1-aim)*(1-hit)*(1-Abs(Landing));
        if(victory || defeat || action.sqrMagnitude>.05f)quiet=0;
        rest=fitting?1:Lerp(rest,quiet,Follow(quiet<rest?19:2.4f,dt));
        float presence=rest*(fitting?1:.54f);
        float t=Repeat(clock,avatar==0?6.28f:avatar==1?7.57f:6.91f);
        float favoured=avatar==1?-1:1;
        float shift=Accent(t,1.27f,.89f,1.26f,1.1f);
        float glance=Accent(t,.96f,.29f,.73f,.67f)-.62f*Accent(t,4.31f,.37f,.42f,.54f);
        float greeting=avatar switch {
            0=>Accent(t,.82f,.48f,.84f,.55f),
            1=>Accent(t,.95f,.46f,.92f,.58f),
            _=>Accent(t,1.53f,.6f,1.04f,.66f)
        };
        Gesture=fitting?greeting:0;
        Wink=fitting && avatar!=1?Accent(t,avatar==0?1.45f:2.34f,.093f,.19f,.16f):0;
        Eyes=presence*(Accent(t,.77f,.078f,.75f,.54f)-.82f*Accent(t,4.15f,.082f,.5f,.49f)-glance*.56f);
        glance*=1-.85f*Gesture;
        float nod=Accent(t,2.82f,.22f,0,.39f);
        float idle=Sin(clock*1.41f)*ease;
        Poise=presence*favoured*((avatar==2?.58f:.82f)-shift*1.26f);
        float tilt=presence*(avatar==0?-3:avatar==1?2.5f:-1.5f);
        float shoulder=Poise*(avatar==2?-7:8);
        lean+=presence*(avatar==1?3.8f:-1.2f)+nod*presence;
        shoulder+=Gesture*(avatar==0?-8:avatar==1?5:8);
        lean+=Gesture*(avatar==0?5:avatar==1?3:2);
        hipYaw-=shoulder*.54f;
        var pelvis=Quaternion.Euler(lean*.31f,hipYaw+idle*2.3f,-4.8f*Cos(support-.29f)*motion+roll*.21f+idle*1.6f+Poise*4);
        hips.Orient(pelvis);
        Place(legs[0],phase,duty,stride,lateral,pivot,dt,airborne);
        Place(legs[1],Repeat(phase+.5f,1),duty,stride,lateral,pivot,dt,airborne);

        var normal=(legs[0].normal+legs[1].normal)*.5f;
        float terrainHeight=0;
        foreach(var leg in legs)
            terrainHeight+=leg.ground+(leg.goal.x*leg.normal.x+leg.goal.z*leg.normal.z)/Max(.62f,leg.normal.y);
        terrain=Lerp(terrain,.5f*terrainHeight,blend);
        grade=Lerp(grade,-normal.z*2,blend);
        slope=Lerp(slope,Weight(.9999f,.885f,normal.y),blend);

        // A walking pelvis climbs over the straight support leg. At a run the
        // leg compresses under load and the highest point is between contacts.
        float bob=Cos(2*(support-.115f));
        float sway=Lerp(.034f,.02f,Run)*Cos(support+.09f)*motion+.021f*weight*pivot+.012f*idle+.042f*Poise;
        float y=hips.rest.y-.029f-.059f*dip+terrain+.004f*breath-Landing*(.074f+.05f*impact)*size-(defeat?.04f:0)-.083f*slope;
        y-=motion*(.021f+.016f*Run+(.043f*Run-.013f)*bob*(popo?1.35f:1)+.026f*lateral+.015f*backpedal);
        y-=Brace*.034f*(1-Run)*(1-air);
        var hipPoint=Quaternion.Euler(0,bodyTurn,0)*new Vector3(sway,y,-.012f-.012f*motion+.035f*forward*motion-.028f*Landing-.02f*kick);
        FitLegs(hipPoint);
        VerticalSway=bob*motion;

        float chestTurn=bodyTurn*Lerp(.54f,.18f,aim)+Swing*Lerp(7+3*Run,2,Brace)+(17+Open)*Brace+action.y;
        // In the air the body opens toward the leading knee.
        float open=air*(1-Brace)*lead;
        chestTurn+=shoulder+9*open;roll-=5*open;
        float diagonal=roll+load*1.9f+weight*motion*1.1f-5*Brace+action.z-idle*1.4f-Poise*4.2f;
        spine.Orient(Quaternion.Euler(lean*.8f,bodyTurn*.58f+shoulder*.33f-Swing*2.1f,roll*.6f-Poise*2));
        chest.Orient(Quaternion.Euler(lean+1.36f*breath-kick*4-hit*11+(defeat?13:0)+action.x,chestTurn,diagonal));
        var neckFrame=Quaternion.Euler(lean*.56f,chestTurn*.32f,roll*.45f);
        neck.Orient(neckFrame);
        // Reduce the exposed neck and absorb some of the pelvis excursion.
        float neckHeight=(popo?.231f:avatar==1?.192f:avatar==2?.199f:.197f)+.005f*motion*Cos(2*support-.53f)*(2*Run-1)-.009f*Landing;
        head.Position(neck.Point+neckFrame*new Vector3(0,neckHeight,.012f+.016f*Run*motion));
        headPitch=Lerp(headPitch,p.pitch,Follow(26,dt));
        headYaw=Lerp(headYaw,-spin*7+bodyTurn*.089f,Follow(18,dt));
        float look=presence*glance*(avatar==2?15:11);
        float chin=tilt+presence*3.4f+1.4f*motion*Sin(2*support-.52f)+presence*(nod*(avatar==1?5:3)-breath*.91f+glance*1.75f);
        float cock=Poise*(avatar==2?7:-3.6f)+look*.21f;
        // The head is heavy. It trails a start, dips after a landing and rolls out of a turn.
        chin+=Clamp(nodding.Step(-push.z*2.4f-rising*5,150,12.5f,dt),-11,15);
        cock+=Clamp(rolling.Step(push.x*2.1f+spin*3.5f*strength,150,12.5f,dt),-9,9);
        cock+=Gesture*(avatar==0?-9:avatar==1?6:9);
        chin+=Gesture*2.7f-4*Wink;
        head.Orient(Quaternion.Euler(defeat?17:Clamp((headPitch-7)*.43f+lean*.19f,-26,29)-kick*3+(victory?-8:0)+chin,
            headYaw+look+(fitting?11:0)-2.8f*Swing*(1-Brace),roll*.19f+1.28f*Sin(clock*2.24f)+cock));
    }
}
