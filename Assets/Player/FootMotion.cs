using UnityEngine;
using static UnityEngine.Mathf;

public sealed partial class FieldMotion {
    sealed class Leg {
        public readonly Chain chain;
        public readonly CastRig.Joint toe;
        public readonly float sign;
        public Leg(CastRig rig,string tag,float side) {
            chain=new Chain(rig,"Thigh","Shin","Foot",tag);
            toe=rig["Toe"+tag];sign=side;
        }
        public Vector3 plant,goal,normal,release;
        public bool locked,missed;
        public Quaternion angle;
        public float yaw,toeFlex,ground;
        public void Reset() {
            missed=locked=false;
            release=goal=Vector3.zero;
            ground=0;normal=Vector3.up;
        }
    }

    // The stride is evaluated in the character's frame. Its derivative at
    // toe-off and at heel strike matches the speed of the floor beneath it.
    static float Arc(float u,float duty,float stride,float run) {
        float half=.5f*duty*stride;
        if(u<=duty)return half-u*stride;
        float t=(u-duty)/(1-duty);
        // The foot leaves and meets the floor moving backwards at ground
        // speed. A single arc through the passing pose avoids a second kick.
        float rear=Lerp(.15f,.195f,run),front=Lerp(.145f,.115f,run);
        float speed=stride*(1-duty);
        float trailing=half+speed*rear*.34f,leading=half+speed*front*.32f;
        if(t<rear)return Hermite(-half,-trailing,-speed*rear,0,t/rear);
        if(t>1-front)return Hermite(leading,half,0,-speed*front,(t-1+front)/front);
        float q=(t-rear)/(1-front-rear);
        return SmoothStep(-trailing,leading,q+.28f*q*(1-q));
    }
    static float Hermite(float a,float b,float va,float vb,float t) {
        float s=1-t;
        return a+(b-a)*t*t*(1+2*s)+t*s*(s*va-t*vb);
    }

    void Contact(Leg leg,ref Vector3 local,ref float yaw,Vector3 side,bool contact,float dt) {
        var center=p.walker.position;
        var facing=p.Facing;
        if(!contact)leg.missed=false;
        if(leg.missed)contact=false;
        if(contact && !leg.locked) {
            leg.plant=center+facing*local;
            leg.yaw=p.yaw+yaw;
        }
        if(contact || leg.locked) {
            Vector3 anchored=Quaternion.Inverse(facing)*(leg.plant-center);
            anchored.y=0;
            Vector3 error=anchored-local;error.y=0;
            float twist=Abs(DeltaAngle(leg.yaw,p.yaw+yaw));
            if(contact && (Vector3.Dot(anchored,side)<.036f || error.sqrMagnitude>.0169f || twist>44 || anchored.sqrMagnitude>.142f)) {
                leg.missed=true;
                contact=false;
            }
            if(contact) {
                local=anchored;
                yaw=DeltaAngle(p.yaw,leg.yaw);
                leg.release=Vector3.zero;
            } else if(leg.locked) {
                // Carry the last correction into the swing. In particular do not
                // snap a reversing pilot's ankle to the opposite end of a stride.
                leg.release=Vector3.ClampMagnitude(error,.135f);
            }
        }
        if(!contact) {
            leg.release*=Exp(-19*dt);
            local+=leg.release;
        }
        Stepped|=contact && !leg.locked && strength>.32f;
        leg.locked=contact;
    }

    void Place(Leg leg,float u,float duty,float stride,float lateral,float pivot,float dt,bool airborne) {
        float sign=leg.sign;
        float t=Clamp01((u-duty)/(1-duty));
        // Peak heel recovery before the passing pose, then reach out
        // from the knee. Set the forefoot down gradually before loading it.
        float drive=Weight(.15f,.85f,direction.z);
        float crest=Lerp(.445f,.395f,Run*drive);
        float lift=Weight(0,crest,t)*(1-Weight(crest,.992f,t));
        float rise=Lerp(.076f,Lerp(.105f,.266f,drive),Run)*lift*strength*size;
        float angle=Lerp(26,67,Run)*Weight(0,.24f,t)*(1-Weight(.325f,.76f,t));
        angle-=Lerp(14,8,Run)*Weight(.61f,.804f,t)*(1-Weight(.794f,1,t));
        float pitch=angle*direction.z*strength*Lerp(.38f,1,drive);
        float yaw=bodyTurn+sign*Lerp(8,4,strength);
        var frame=Quaternion.Euler(0,bodyTurn,0);
        var side=frame*Vector3.right*sign;
        float width=Lerp(.139f,.108f-.022f*Run*drive+.055f*lateral,strength);
        var stance=frame*new Vector3(sign*width,0,-sign*.05f*(1-strength));
        Vector3 local=stance+strength*(direction*Arc(u,duty,stride,Run)+side*(.014f+.018f*Run)*lift);
        rise+=.082f*lift*pivot;
        yaw+=spin*(1-strength)*Lerp(-15,15,t);
        if(air>.001f) {
            // Use one leg to lead a jump. Extend the trailing leg at launch,
            // tuck through the apex, then spread both feet before the landing.
            float fall=Max(Weight(.34f,.74f,airTime),Weight(-2,-8,Min(p.vertical,p.velocity.y)));
            float curl=Weight(.025f,.33f,airTime);
            bool front=sign==lead;
            float h=front?.262f-.03f*curl:.07f+.235f*curl;
            float z=front?.236f-.086f*curl:-.262f+.055f*curl;
            h*=size;z*=size;
            var tucked=new Vector3((.139f+.036f*curl)*sign,Lerp(h,front?.022f:.075f,fall),Lerp(z,front?.17f:-.13f,fall));
            local=Vector3.Lerp(local,tucked,air);
            pitch=Lerp(pitch,front?Lerp(-6,-16,fall):Lerp(34+31*curl,22,fall),air);
            rise*=1-air;
        }
        // Roll the ankle around the ball before sampling the floor. Moving
        // it after the probe buried the toe in uphill ramps.
        float radians=Abs(pitch)*Deg2Rad;
        float roll=drive*Lerp(.68f,.24f,Run)*(1-Weight(.10f,.36f,t))*(1-air);
        local.z+=roll*(.112f*Sin(radians)+.15f*(1-Cos(radians)));
        // Keep the feet on separate tracks while the pelvis turns into a strafe.
        local+=side*Max(0,.047f-Vector3.Dot(local,side));
        bool contact=u<duty && (pivot>.11f || strength>.27f) && air<.04f && !airborne;
        Contact(leg,ref local,ref yaw,side,contact,dt);

        float floor=0;
        Vector3 normal=Vector3.up;
        if(p.body.enabled && !airborne) {
            var probe=p.walker.position+p.Facing*new Vector3(local.x,.395f,local.z);
            if(Physics.Raycast(probe,Vector3.down,out var hit,.815f,1,QueryTriggerInteraction.Ignore) && hit.normal.y>.62f) {
                floor=Clamp(hit.point.y-p.Pos.y,-.339f,.332f);
                normal=Quaternion.Inverse(p.Facing)*hit.normal;
            }
        }
        float follow=leg.locked || normal.y<.998f?1:Follow(49,dt);
        leg.ground=Max(floor,Lerp(leg.ground,floor,follow));
        leg.normal=Vector3.Lerp(leg.normal,normal,follow).normalized;
        // Solve the world height of the ankle about the outsole edge. UV,
        // texture and weight changes do not affect the heel-to-toe roll.
        float sole=.112f*Cos(radians)+Sin(radians)*(pitch<0?.103f:.202f);
        float clearance=rise*(1-Weight(.77f,.985f,t));
        float height=Max(sole+rise*.21f,.112f+clearance);
        local.y+=leg.ground+height/Max(.62f,leg.normal.y);
        leg.angle=Quaternion.FromToRotation(Vector3.up,leg.normal)*Quaternion.Euler(pitch,yaw,0);
        leg.toeFlex=-Max(0,pitch)*.56f;
        leg.goal=local;
    }

    void FitLegs(Vector3 hipPoint) {
        hips.Position(hipPoint);
        // Soften the last few centimetres before a knee would straighten.
        float limit=hipPoint.y;
        foreach(var leg in legs) {
            var offset=leg.goal-leg.chain.Origin;
            float horizontal=offset.x*offset.x+offset.z*offset.z;
            float reach=leg.chain.Reach;
            float allowed=Sqrt(Max(.09f,reach*reach-horizontal));
            float ceiling=hipPoint.y+offset.y+allowed;
            float soften=Max(.04f-Abs(ceiling-limit),0);
            limit=Min(limit,ceiling)-soften*soften/.16f;
        }
        hipPoint.y=Max(hipPoint.y-.245f,limit);
        hips.Position(hipPoint);
        var frame=Quaternion.Euler(0,bodyTurn,0);
        foreach(var leg in legs) {
            float lift=Clamp01((leg.goal.y-leg.ground-.112f)/.18f);
            float turnout=.108f+.14f*Abs(direction.x)-.047f*Run;
            // Track the second toe on the support leg. On recovery the
            // thigh comes slightly inwards rather than sweeping to the side.
            float knee=turnout+.17f*leg.sign*Sin(DeltaAngle(bodyTurn,leg.angle.eulerAngles.y)*Deg2Rad)-lift*.082f;
            var pole=frame*new Vector3(leg.sign*knee,0,1);
            leg.chain.ReachFor(leg.goal,pole,frame,leg.angle);
            leg.toe.Turn(leg.toeFlex,0,0);
        }
    }
}
