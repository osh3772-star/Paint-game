using UnityEngine;
using static UnityEngine.Mathf;

// The controller moves the player. The pose follows displacement, including interpolated remote positions.
public sealed class FieldMotion {
    internal sealed class Chain {
        readonly CastRig.Joint first,mid,tip;
        readonly Vector3 a,b;
        readonly float upper,lower;
        public float Reach=>upper+lower-.002f;
        public Vector3 Origin=>first.Point;
        public Vector3 End=>tip.Point;
        public Chain(CastRig rig,string one,string two,string three,string side) {
            first=rig[one+side];mid=rig[two+side];tip=rig[three+side];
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
            first.Orient(Quaternion.FromToRotation(frame*a,hinge)*frame);
            mid.Orient(Quaternion.FromToRotation(frame*b,direction*distance-hinge)*frame);
            tip.Orient(orientation);
        }
    }
    sealed class Leg {
        public readonly Chain chain;
        public readonly CastRig.Joint toe;
        public readonly float sign;
        public Leg(CastRig rig,string tag,float side) {
            chain=new Chain(rig,"Thigh","Shin","Foot",tag);
            toe=rig["Toe"+tag];sign=side;
        }
        public Vector3 plant,goal,normal=Vector3.up;
        public bool down,locked;
        public Quaternion angle;
        public float yaw,toeFlex,ground;
    }

    readonly Pilot p;
    readonly CastRig.Joint hips,spine,chest,neck,head;
    readonly Leg[] legs;
    Vector3 previous,direction=Vector3.forward;
    float phase,speed,strength,bodyTurn,air,land,clock,prevYaw,spin,terrain;
    bool wasAir,started,backwards;
    public float Swing {get;private set;}
    public bool Stepped {get;private set;}
    public float Effort=>strength;
    public float Flight=>air;
    public float Beat=>clock;
    public bool Planted(int side)=>legs[side].locked;
    public Vector3 Ankle(int side)=>legs[side].chain.End;
    public FieldMotion(Pilot pilot,CastRig rig) {
        p=pilot;
        hips=rig["Hips"];spine=rig["Spine"];chest=rig["Chest"];neck=rig["Neck"];head=rig["Head"];
        legs=new[]{new Leg(rig,"R",1),new Leg(rig,"L",-1)};
        clock=p.id*.713f;
        Clear();
    }
    public void Clear() {
        started=wasAir=backwards=Stepped=false;Swing=0;phase=air=strength=speed=land=terrain=spin=bodyTurn=0;
        direction=Vector3.forward;
        foreach(var leg in legs) {
            leg.down=leg.locked=false;leg.ground=0;leg.normal=Vector3.up;
        }
    }

    // At contact the ankle is anchored in world space. During recovery the toe rolls off,
    // the knee flexes, and the heel comes through before the opposite contact.
    void Place(Leg leg,float u,float duty,float stride,float run,float dt,bool airborne) {
        float sign=leg.sign;
        float t=Clamp01((u-duty)/(1-duty));
        float half=.5f*duty*stride;
        float swing=SmoothStep(-half,half,t)-Sin(t*2*PI)*(.047f+.032f*run);
        float progress=u<duty?half-u*stride:swing;
        float lift=Pow(Max(0,Sin(PI*t)),1.55f);
        float height=lift*Lerp(.115f,.224f,run)*(1.21f-t*.45f)*strength;
        float yaw=bodyTurn+sign*(6+3*(1-strength));
        var forward=Quaternion.Euler(0,bodyTurn,0);
        var side=forward*Vector3.right*sign;
        var stance=forward*new Vector3(sign*Lerp(.142f,.126f,strength),0,-sign*.036f*(1-strength));
        Vector3 local=stance+(direction*progress+side*(.016f*lift))*strength;
        // A sharp input change may move the swing leg across the supporting ankle.
        // Keep each shoe on its side of the pelvis until the base catches up.
        local+=side*Max(0,.096f-Vector3.Dot(local,side));
        float pitch=lift*Lerp(32f,57f,run)*Cos(PI*(t-.07f))*strength;
        if(backwards)pitch*=-.67f;
        float pivot=Abs(spin)*(1-strength);
        height+=.077f*lift*pivot;
        yaw+=spin*(1-strength)*Lerp(-18,18,t);
        if(air>.001f) {
            Vector3 tucked=new Vector3(.13f*sign,sign>0?.118f:.218f,sign>0?.186f:-.223f);
            local=Vector3.Lerp(local,tucked,air);
            pitch=Lerp(pitch,sign>0?-9:36,air);height*=1-air;
        }
        var facing=p.Facing;
        var center=p.Pos;
        bool pivoting=pivot>.14f;
        bool contact=u<duty && (pivoting || strength>.32f && Abs(spin)<.7f) && air<.08f && !airborne;
        if(contact && !leg.down) {
            leg.plant=center+facing*local;
            leg.yaw=p.yaw+yaw;
        }
        if(contact) {
            var anchored=Quaternion.Inverse(facing)*(leg.plant-center);anchored.y=0;
            // A reversal, a warp or a large turn must release the previous contact.
            if(Vector3.Dot(anchored,side)>.077f && (anchored-local).sqrMagnitude<.0324f && Abs(DeltaAngle(leg.yaw,p.yaw+yaw))<(pivoting?56:29)) {
                local=anchored;yaw=DeltaAngle(p.yaw,leg.yaw);
            } else contact=false;
        }
        Stepped|=contact && !leg.down && strength>.32f;
        leg.locked=leg.down=contact;
        float floor=0;
        Vector3 normal=Vector3.up;
        if(p.body.enabled && !airborne) {
            var probe=center+facing*new Vector3(local.x,.325f,local.z);
            if(Physics.Raycast(probe,Vector3.down,out var hit,.679f,1,QueryTriggerInteraction.Ignore) && hit.normal.y>.62f) {
                floor=Clamp(hit.point.y-center.y,-.295f,.276f);
                normal=Quaternion.Inverse(facing)*hit.normal;
            }
        }
        // The ray is under the target ankle, not under the pelvis. On an incline
        // filtering its height would drag the planted foot down with the moving root.
        float follow=contact || normal.y<.998f ? 1 : 1-Exp(-52*dt);
        leg.ground=Max(floor,Lerp(leg.ground,floor,follow));
        leg.normal=Vector3.Lerp(leg.normal,normal,follow).normalized;
        // Rigid sole reference is .112 m from the bind ankle. Roll about the heel/toe edges.
        float roll=Sin(Abs(pitch)*Deg2Rad)*(pitch<0?.095f:.157f);
        local.y+=leg.ground+height+(.112f+roll)/Max(.62f,leg.normal.y);
        leg.angle=Quaternion.FromToRotation(Vector3.up,leg.normal)*Quaternion.Euler(pitch,yaw,0);
        leg.toeFlex=-Max(0,pitch)*.52f;
        leg.goal=local;
    }

    public void Advance(float dt,float aim,float kick,float hit,bool victory,bool defeat) {
        Stepped=false;
        dt=Clamp(dt,.00001f,.075f);clock+=dt;
        var delta=p.Pos-previous;
        delta.y=0;
        // Vertical speed crosses zero at the apex. Keep the tucked pose until a real landing.
        bool jump=p.vertical>1 || !p.grounded && (wasAir || p.vertical< -2.1f || Abs(p.velocity.y)>1.8f);
        bool airborne=jump || p.flight>0;
        if(!started || delta.sqrMagnitude>1.21f) {
            Clear();started=true;delta=Vector3.zero;prevYaw=p.yaw;
        }
        previous=p.Pos;
        var move=Quaternion.Inverse(p.Facing)*delta;
        float dist=Min(.46f,move.magnitude);
        float measured=Min(7.8f,dist/dt);
        if(!p.body.enabled && p.flight<=0)measured=dist=0;
        float yawDelta=DeltaAngle(prevYaw,p.yaw);prevYaw=p.yaw;
        float blend=1-Exp(-18*dt);
        speed=Lerp(speed,measured,blend);
        spin=Lerp(spin,p.body.enabled?Clamp(yawDelta/(225*dt),-1,1):0,blend);
        if(measured>.025f) {
            var d=move.normalized;
            direction=Vector3.Dot(direction,d)<-.64f?d:Vector3.Slerp(direction,d,1-Exp(-25*dt)).normalized;
        }
        float target=SmoothStep(0,1,InverseLerp(.03f,1.36f,speed));
        strength=Lerp(strength,target,1-Exp(-25*dt));
        float run=SmoothStep(0,1,InverseLerp(1.52f,5.7f,speed));
        float stride=Lerp(1.084f,2.495f,run);
        float duty=Lerp(.511f,.231f,run);
        float pivot=Abs(spin)*(1-strength);
        if(!airborne)phase=Repeat(phase+Max(dist/stride,Min(Abs(yawDelta)/94f,.19f)*(1-strength)),1);
        if(strength<.005f && pivot<.03f)phase=0;
        if(wasAir && !airborne)land=1;
        wasAir=airborne;
        land=MoveTowards(land,0,dt*5.2f);
        air=Lerp(air,airborne?1:0,1-Exp(-23*dt));
        if(direction.z<-.44f)backwards=true;
        else if(direction.z>-.22f)backwards=false;
        float forwardSign=backwards?-1:1;
        float bearing=Atan2(direction.x*forwardSign,direction.z*forwardSign)*Rad2Deg;
        float turn=Clamp(bearing,-76+aim*7,76-aim*7)*strength;
        bodyTurn=LerpAngle(bodyTurn,turn,blend);
        float wave=Sin(phase*PI*2);
        Swing=Cos((phase+.037f)*PI*2)*strength*(1-air)*forwardSign;
        float bob=Cos((phase-duty*.5f)*PI*4);
        var pelvis=Quaternion.Euler(3*strength,bodyTurn-7*Swing,-3.5f*wave*strength);
        hips.Orient(pelvis);
        Place(legs[0],phase,duty,stride,run,dt,airborne);
        Place(legs[1],Repeat(phase+.5f,1),duty,stride,run,dt,airborne);
        float average=.5f*(legs[0].ground+legs[1].ground);
        terrain=Lerp(terrain,average,blend);
        float sway=.017f*Sin((phase+.12f)*PI*2)*strength+.014f*wave*pivot;
        float y=.641f+terrain+.004f*Sin(clock*3.15f)-land*.092f-(defeat?.038f:0);
        y-=strength*(.028f+.011f*run+.026f*bob)*(1-air);
        var hipPoint=new Vector3(sway,y,-.018f-.014f*strength);
        hips.Position(hipPoint);
        // Lower the pelvis as needed at contact, so the planted foot remains reachable.
        float limit=y;
        foreach(var leg in legs) {
            var offset=leg.goal-leg.chain.Origin;
            float horizontal=offset.x*offset.x+offset.z*offset.z;
            float reach=leg.chain.Reach;
            float allowed=Sqrt(Max(.09f,reach*reach-horizontal));
            limit=Min(limit,y+offset.y+allowed);
        }
        hipPoint.y=Max(y-.221f,limit);hips.Position(hipPoint);
        foreach(var leg in legs) {
            var frame=Quaternion.Euler(0,bodyTurn,0);
            var pole=frame*new Vector3(.182f*leg.sign,0,1);
            leg.chain.ReachFor(leg.goal,pole,frame,leg.angle);
            leg.toe.Turn(leg.toeFlex,0,0);
        }
        float lean=(direction.z*strength*(6+8*run)+3*aim)*(1-air);
        float roll=Clamp(-direction.x*strength*8-spin*3.2f,-11,11);
        float chestTurn=bodyTurn*Lerp(.42f,.105f,aim)+7*Swing-10*aim;
        spine.Orient(Quaternion.Euler(lean*.56f,bodyTurn*.54f,roll*.6f));
        chest.Orient(Quaternion.Euler(lean+1.42f*Sin(clock*3.15f)-kick*4-hit*11+(defeat?13:0),chestTurn,roll+2*wave*strength));
        neck.Orient(Quaternion.Euler(lean*.25f,chestTurn*.32f,roll*.45f));
        head.Orient(Quaternion.Euler(defeat?17:Clamp((p.pitch-7)*.39f,-23,24)-kick*3+(victory?-8:0),
            -spin*7+bodyTurn*.087f,roll*.26f+1.6f*Sin(clock*2.24f)));
    }
}
