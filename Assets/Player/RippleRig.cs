using UnityEngine;
using static UnityEngine.Mathf;

// The retired swimmer is its own skinned mesh. It never shares humanoid bones,
// hair, accessories or weapon sockets. Physics and concealment belong to Pilot.
public sealed class RippleRig {
    readonly Pilot p;
    readonly CastRig.Joint mantle,left,right;
    readonly CastRig.Joint[] jets=new CastRig.Joint[4],tips=new CastRig.Joint[4];
    float phase,size,bank,plunge,cling,loft;
    Vector3 course=Vector3.forward;
    readonly SnailRig snail;
    public RippleRig(Pilot player,Color team,string body=null) {
        p=player;
        team.a=1;
        if(body=="Popo") {snail=new SnailRig(p,team);return;}
        var rig=new CastRig("Ripple",p.root,team);
        p.drop=rig.root;
        p.drop.gameObject.SetActive(false);
        mantle=rig["Mantle"];left=rig["FinL"];right=rig["FinR"];
        for(int i=0;i<4;i++) {
            jets[i]=rig["Jet"+i];tips[i]=rig["Tip"+i];
        }
    }
    public void Enter() {
        if(snail!=null) {snail.Enter();return;}
        phase=bank=plunge=loft=0;cling=p.form==Form.Climb?1:0;size=.57f;course=p.Facing*Vector3.forward;
    }
    public void Swim(float dt) {
        if(!p.drop.gameObject.activeSelf)return;
        if(snail!=null) {snail.Swim(dt);return;}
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
        // In the air the body points along its arc and stretches with it.
        float rise=Abs(p.velocity.y)>.01f && !wall?p.velocity.y:p.vertical;
        loft=Lerp(loft,!wall && !p.grounded?1:0,1-Exp(-15*dt));
        float roll=bank+3*Cos(phase);
        var floorPos=Vector3.up*((p.Hidden?-.176f:ink?-.103f:-.041f)+pulse*.017f+.17f*loft);
        var floorTurn=Quaternion.LookRotation(course,Vector3.up)*Quaternion.Euler(3.4f*pulse-loft*Clamp(rise*7,-52,58),0,roll);
        cling=MoveTowards(cling,wall?1:0,dt*7.4f);
        float onto=SmoothStep(0,1,cling);
        var wallTurn=Quaternion.LookRotation(forward,Vector3.up)*Quaternion.Euler(-85,0,roll);
        p.drop.SetPositionAndRotation(p.Pos+Vector3.Lerp(floorPos,forward*.295f+Vector3.up*.37f,onto),
            Quaternion.Slerp(floorTurn,wallTurn,onto));
        // One squash and rebound on the way in, then a longer body the faster it swims.
        plunge=Min(1,plunge+dt*3.4f);
        float late=1-plunge;
        float length=1+.12f*speed*(1-onto)+.2f*loft*Clamp01(Abs(rise)*.13f)-.36f*late*late*Cos(2.5f*PI*plunge);
        float girth=size/Sqrt(length);
        p.drop.localScale=new Vector3(girth,girth,size*length);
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

sealed class SnailRig {
    sealed class Bone {
        public readonly Transform t;
        public readonly Vector3 rest,at;
        public readonly Quaternion axis;
        readonly Quaternion bind,inverse,frame;
        public Bone(CastRig rig,string name) {
            t=rig[name].bone;rest=rig[name].rest;at=t.localPosition;bind=t.localRotation;
            var model=Quaternion.Inverse(rig.root.rotation);
            axis=model*t.rotation;inverse=Quaternion.Inverse(axis);
            frame=Quaternion.Inverse(model*t.parent.rotation);
        }
        public void Turn(Quaternion q)=>t.localRotation=bind*inverse*q*axis;
        public void Turn(float x,float y,float z)=>Turn(Quaternion.Euler(x,y,z));
        public void Shift(Vector3 d)=>t.localPosition=at+frame*d;
        public void Scale(Vector3 s) {
            s=inverse*s;
            t.localScale=new Vector3(Abs(s.x),Abs(s.y),Abs(s.z));
        }
    }
    struct Spring {
        public Vector3 at,speed;
        public void Step(Vector3 goal,float stiff,float damp,float h) {
            speed+=((goal-at)*stiff-speed*damp)*h;
            at+=speed*h;
        }
        public void Hold(float limit) {
            float m=at.magnitude;
            if(m<=limit)return;
            at*=limit/m;
            speed-=at*Max(0,Vector3.Dot(speed,at)/(limit*limit));
        }
    }
    const int Frills=10;
    readonly Pilot p;
    readonly Transform root;
    readonly Bone body,belly,neck,head,shell,tail,tip,curl,crest;
    readonly Bone[,] horn=new Bone[2,3];
    readonly Bone[] eye=new Bone[2],lid=new Bone[2],low=new Bone[2],frill=new Bone[Frills];
    readonly Vector3[] hinge=new Vector3[Frills],lash=new Vector3[2];
    readonly float[] flap=new float[Frills],flapSpeed=new float[Frills];
    readonly Spring[] stalk=new Spring[2],bead=new Spring[2];
    // form: x length, y squash, z size. roll: x lean into a turn.
    Spring look,wag,rock,wave,form,roll;
    Vector3 course=Vector3.forward,last,flow,push,ground=Vector3.up;
    float phase,clock,bank,cling,loft,pace,spin,blink,shut,drop,fall,lift,hush;
    bool fresh=true,flying;

    public SnailRig(Pilot player,Color team) {
        p=player;
        var rig=new CastRig("popo-ripple",p.root,team);
        root=p.drop=rig.root;
        root.gameObject.SetActive(false);
        Bone Get(string name)=>new Bone(rig,name);
        body=Get("Body");belly=Get("Belly");neck=Get("Neck");head=Get("Head");shell=Get("Shell");
        tail=Get("Tail0");tip=Get("Tail1");curl=Get("Curl0");crest=Get("Curl1");
        for(int s=0;s<2;s++) {
            string side=s==0?"L":"R";
            for(int i=0;i<3;i++)horn[s,i]=Get("Horn"+i+side);
            eye[s]=Get("Eye"+side);lid[s]=Get("Lid"+side);low[s]=Get("Low"+side);
            var h=lid[s].axis*Vector3.up;
            lash[s]=h.x<0?-h:h;
        }
        for(int i=0;i<Frills;i++)frill[i]=Get("Frill"+i);
        for(int i=0;i<Frills;i++) {
            // A positive turn about the rim lifts the free edge of the skirt.
            var h=frill[(i+1)%Frills].rest-frill[(i+Frills-1)%Frills].rest;h.y=0;
            hinge[i]=h.normalized*-Sign(Vector3.Dot(Vector3.Cross(h,Vector3.up),frill[i].rest-body.rest));
        }
        clock=p.id*1.37f;
    }
    public void Enter() {
        fresh=true;flying=false;phase=bank=loft=pace=spin=fall=lift=hush=0;cling=p.form==Form.Climb?1:0;shut=1;
        course=p.Facing*Vector3.forward;ground=Vector3.up;
        look=wag=rock=wave=roll=default;flow=push=Vector3.zero;
        form=new Spring{at=new Vector3(0,.62f,.5f),speed=new Vector3(1.5f,-3,4)};
        for(int s=0;s<2;s++) {
            stalk[s]=new Spring{at=new Vector3(0,0,-50)};
            bead[s]=new Spring{at=new Vector3(0,0,-62)};
        }
        for(int i=0;i<Frills;i++) {flap[i]=-34;flapSpeed[i]=0;}
    }
    static Quaternion Lean(Vector3 d,float share)=>Quaternion.AngleAxis(d.magnitude*share,new Vector3(d.z,0,-d.x));
    static float Ease(float a,float b,float t)=>SmoothStep(0,1,InverseLerp(a,b,t));

    public void Swim(float dt) {
        dt=Clamp(dt,.0001f,.05f);
        clock+=dt;
        bool wall=p.form==Form.Climb,ink=p.form==Form.Flow;
        Place(dt,wall,ink,out float rise,out float steer);
        var step=p.Pos-last;last=p.Pos;
        var inverse=Quaternion.Inverse(root.rotation);
        if(fresh || step.sqrMagnitude>1) {fresh=false;flow=inverse*p.velocity;push=Vector3.zero;}
        else {
            var now=Vector3.ClampMagnitude(inverse*(step/dt),13);
            var next=Vector3.Lerp(flow,now,1-Exp(-24*dt));
            push=Vector3.Lerp(push,Vector3.ClampMagnitude((next-flow)/dt,46),1-Exp(-30*dt));
            flow=next;
        }
        Springs(dt,rise,inverse*Vector3.down);
        Trunk(rise);
        Face(dt,steer,rise);
    }
    void Place(float dt,bool wall,bool ink,out float rise,out float steer) {
        float blend=1-Exp(-17*dt);
        var travel=Vector3.ProjectOnPlane(p.velocity,Vector3.up);
        float speed=Clamp01(travel.magnitude*.16f);
        var forward=p.Facing*Vector3.forward;
        var heading=wall?forward:speed>.07f?travel.normalized:course;
        steer=Vector3.SignedAngle(course,heading,Vector3.up);
        float turn=Clamp(steer*(1-Exp(-13*dt)),-620*dt,620*dt);
        course=(Quaternion.AngleAxis(turn,Vector3.up)*course).normalized;
        spin=Lerp(spin,Clamp(turn/dt,-520,520),1-Exp(-22*dt));
        pace=Lerp(pace,wall?.8f:speed,blend);
        phase+=dt*(wall?11:ink?4.2f+pace*9:3.4f+pace*13);
        rise=Abs(p.velocity.y)>.01f && !wall?p.velocity.y:p.vertical;
        bool air=!wall && !p.grounded;
        if(air) {
            fall=Max(fall,-rise);
            if(!flying && rise>2) {form.speed.x+=rise*.42f;form.speed.y-=rise*.35f;}
        } else {
            if(loft>.35f && fall>1.2f) {form.speed.y+=Clamp(fall*2.05f,3,21);form.speed.x-=2;shut=1;}
            fall=0;
        }
        flying=air;
        loft=Lerp(loft,air?1:0,1-Exp(-15*dt));
        hush=Lerp(hush,p.Hidden?1:0,1-Exp(-7*dt));
        lift=Lerp(lift,ink?1:0,blend);

        var normal=Vector3.up;
        if(!air && !wall && Physics.Raycast(p.Pos+Vector3.up*.45f,Vector3.down,out var hit,.95f,1,QueryTriggerInteraction.Ignore) && hit.normal.y>.62f)normal=hit.normal;
        ground=Vector3.Slerp(ground,normal,1-Exp(-14*dt)).normalized;
        bank=roll.at.x;
        float bob=Sin(phase),stroke=pace*lift*(1-loft);
        float sink=Lerp(-.012f,Lerp(-.018f+(.007f+.015f*stroke)*bob+.0016f*Abs(bank),-.205f+.007f*Sin(clock*2.1f),hush),lift);
        float pitch=(1.4f*bob-3*pace*lift-5*stroke*Cos(phase))*(1-loft)-loft*Clamp(rise*6,-46,42);
        var along=Vector3.ProjectOnPlane(course,ground).normalized;
        var floorTurn=Quaternion.LookRotation(along,ground)*Quaternion.Euler(pitch,4.5f*stroke*Sin(phase*.5f),bank+(1.5f+4*stroke)*Cos(phase*.5f)*pace);
        cling=MoveTowards(cling,wall?1:0,dt*7.4f);
        float onto=SmoothStep(0,1,cling);
        var wallTurn=Quaternion.LookRotation(forward,Vector3.up)*Quaternion.Euler(-88,0,bank*.6f+3*Cos(phase));
        root.SetPositionAndRotation(p.Pos+Vector3.Lerp(ground*sink+Vector3.up*(.12f*loft),forward*.372f+Vector3.up*.43f,onto),
            Quaternion.Slerp(floorTurn,wallTurn,onto));
    }
    void Springs(float dt,float rise,Vector3 down) {
        float drift=Clamp(rise,-9,9)*loft,gust=Abs(drift);
        float rest=(1-pace)*(1-loft);
        float stroke=pace*lift*(1-loft);
        var shape=new Vector3(.12f*pace+.055f*stroke*Sin(phase+.6f)+.26f*loft*Clamp01(Abs(rise)*.13f),0,cling>.5f?1:p.Hidden?.88f:lift>.5f?1.03f:1.07f);
        float lean=Clamp(-spin*.082f-push.x*.10f,-28,28)*(1-.6f*loft);
        int steps=CeilToInt(dt*140);
        float h=dt/steps;
        for(int n=0;n<steps;n++) {
            shape.y=.014f*Sin(clock*2.5f)*rest;
            form.Step(shape,300,15,h);
            roll.Step(Vector3.right*lean,190,16,h);
            for(int s=0;s<2;s++) {
                float side=s==0?-1:1;
                float t=clock*1.55f+s*1.9f;
                var goal=new Vector3(
                    side*(3+7*pace+Max(0,-drift)*1.9f-9*hush+26*form.at.y)+rest*5*Sin(t)-push.x*1.05f-spin*.046f+down.x*13,0,
                    rest*(5*Cos(t*.83f)+4)-33*pace*(1-.5f*cling)-gust*2.4f-34*form.at.y-push.z*1.05f+down.z*20+7*stroke*Sin(phase-1.2f));
                goal.x=side*Clamp(goal.x*side,-15,36);goal.z=Clamp(goal.z,-54,34);
                stalk[s].Step(goal,370,11.5f,h);stalk[s].Hold(58);
                bead[s].Step(stalk[s].at,250,8.5f,h);bead[s].Hold(70);
            }
            wave.Step(new Vector3(Clamp(-push.x*.8f-spin*.028f,-20,20),0,Clamp(-push.z*.8f-10*pace-gust*1.6f,-24,20)),430,13,h);wave.Hold(26);
            wag.Step(new Vector3(Clamp(-drift*2.4f-push.y*.35f,-24,24),Clamp(-spin*.085f,-36,36),0),180,10.5f,h);
            look.Step(new Vector3(Clamp(-drift*2.1f,-17,17)-4*pace*lift,Clamp(spin*.060f,-24,24),Clamp(-spin*.024f,-10,10)),230,19,h);look.Hold(27);
            rock.Step(new Vector3(Clamp(-push.z*.38f+push.y*.22f+4*stroke*Sin(phase-.8f),-9,9),Clamp(-spin*.014f,-6,6),Clamp(push.x*.36f+spin*.013f,-9,9)),330,12,h);
            for(int i=0;i<Frills;i++) {
                float along=(.25f+frill[i].rest.z)*7.4f;
                float goal=Sin(phase*1.15f+along)*Lerp(5.5f,13,pace)*(1-.45f*loft)*(1-.3f*lift)
                    +lift*(1-loft)*13-8*(1-lift)*(1-loft)*(1-cling)-drift*4.6f-push.y*.5f
                    -frill[i].rest.x*(spin*.10f+push.x*2.2f)-form.at.y*22;
                goal=Clamp(goal,Lerp(-34,4,lift*(1-loft)),40);
                float pull=(flap[(i+1)%Frills]+flap[(i+Frills-1)%Frills])*.5f-flap[i];
                flapSpeed[i]+=((goal-flap[i])*330+pull*150-flapSpeed[i]*17)*h;
                flap[i]+=flapSpeed[i]*h;
            }
        }
    }
    void Trunk(float rise) {
        float crawl=(1-lift)*(1-loft)*pace*Sin(phase);
        float tall=Clamp(1-form.at.y*.62f,.52f,1.24f);
        float length=Clamp(1+form.at.x+.15f*crawl,.8f,1.5f)*Lerp(1,1/Sqrt(tall),.7f);
        float girth=1/Sqrt(length*tall);
        float swell=1+.012f*Sin(clock*2.5f);
        var full=new Vector3(girth*swell,tall*Lerp(1,girth,.4f)*swell,length);
        // Head, shell and feelers take a share of it, the belly takes the rest.
        var all=new Vector3(Pow(full.x,.45f),Pow(full.y,.45f),Pow(full.z,.35f));
        root.localScale=all*form.at.z;
        var own=new Vector3(full.x/all.x,full.y/all.y,full.z/all.z);
        belly.Scale(own);
        float up=own.y-1,fore=own.z-1,wide=own.x-1;
        body.Turn(0,wag.at.y*-.12f,0);
        neck.Shift(new Vector3(0,.14f*up,.145f*fore));
        neck.Turn(look.at.x*.45f-7*form.at.y-9*cling,look.at.y*.42f,look.at.z*.3f);
        shell.Shift(new Vector3(0,.15f*up,-.04f*fore));
        shell.Turn(rock.at.x,rock.at.y,rock.at.z);
        float sway=(6+13*pace)*Sin(phase*.5f-.9f)*(1-.5f*loft);
        tail.Shift(new Vector3(0,.075f*up,-.16f*fore));
        tail.Turn(wag.at.x*.5f,wag.at.y*.45f+sway*.4f,0);
        tip.Turn(wag.at.x*.7f+5*Sin(clock*2.2f)*(1-pace),wag.at.y*.65f+sway*.8f,0);
        for(int i=0;i<Frills;i++) {
            var r=frill[i].rest-belly.rest;
            bool trunk=frill[i].t.parent==body.t;
            frill[i].Shift(new Vector3(r.x*wide,trunk?r.y*up:0,trunk?r.z*fore:0));
            frill[i].Turn(Quaternion.AngleAxis(flap[i],hinge[i]));
        }
        for(int s=0;s<2;s++) {
            horn[s,0].Turn(Lean(stalk[s].at,.42f));
            horn[s,1].Turn(Lean(stalk[s].at*.35f+bead[s].at*.65f,.34f));
            horn[s,2].Turn(Lean(bead[s].at*1.9f-stalk[s].at*.9f,.32f));
        }
        curl.Turn(Lean(wave.at,.55f));
        crest.Turn(Lean(wave.at,.8f));
    }
    void Face(float dt,float steer,float rise) {
        float rest=(1-pace)*(1-loft)*(1-cling);
        float t=Repeat(clock,7.3f);
        float glance=rest*(Ease(1.1f,1.45f,t)*(1-Ease(2.5f,2.95f,t))-Ease(4.3f,4.6f,t)*(1-Ease(5.4f,5.9f,t)));
        float nod=rest*Ease(6.1f,6.3f,t)*(1-Ease(6.45f,6.9f,t));
        head.Turn(look.at.x*.55f+6*nod+1.5f*Sin(clock*2.5f)*rest-7*hush-15*cling,look.at.y*.52f+18*glance,
            look.at.z*.7f+6*glance+2.2f*Sin(clock*1.3f)*rest);
        blink+=dt;
        if(blink>3.9f) {blink=-.9f*Repeat(clock*.618f,1);shut=1;}
        shut=MoveTowards(shut,0,dt*(shut>.5f?4.4f:8));
        float closed=Ease(0,.42f,shut);
        float wide=Clamp01(-rise*.16f)*loft,joy=Clamp01(rise*.2f)*loft;
        drop=Lerp(drop,.10f*pace*lift+.42f*joy-.10f*wide,1-Exp(-14*dt));
        float upper=Clamp(Max(closed,drop*.55f),-.08f,1),lower=Clamp(Max(closed,drop*1.5f),-.2f,1);
        for(int s=0;s<2;s++) {
            lid[s].Turn(Quaternion.AngleAxis(65.5f*upper,lash[s]));
            low[s].Turn(Quaternion.AngleAxis(-44*lower,lash[s]));
            eye[s].Turn(Clamp(-rise*1.2f*loft-3*hush,-9,9),Clamp(steer*.2f+11*glance,-13,13),0);
        }
    }
}
