using UnityEngine;
using static UnityEngine.Mathf;

// Arm targets are authored at the centre of the closed hand. The hand mount
// converts this to a wrist target and the same grip drives the actual weapon.
public sealed partial class CrewPilot {
    float shotTime,throwTime,lastSub,holdTime,sweepTime,castTime=4;
    int lastUse;
    // Raised hand and hop when the gauge is spent.
    float Hail=>Ramp(0,.1f,castTime)*(1-Ramp(.4f,.7f,castTime));
    // The whole body springs with the cast: up, down, settled.
    float Rouse=>castTime<1?.15f*Sin(castTime*20)*Exp(-5*castTime):0;
    float toss,pour,draw,swipe,sweep,charge,lookPitch;
    float brushLift,oneHand;
    float size=1,equip=1,pumpTime=4,idle,lastDry;
    float heavy,climb,lastHeight;
    int stroke;
    bool ready;
    // The drum or the bristles hit the floor on this frame.
    public bool Struck {get;private set;}
    // Where the running blow goes: -1 left, 1 right, 0 straight down.
    public int SwingSide=>Brush?stroke==0?-1:stroke==1?1:0:(previousShot&1)==0?1:-1;
    // Recoil is picture only: x twist and y rise in degrees, z shove in metres. Most of it is there on
    // the frame of the shot, so that flash, sound and kick are one event.
    struct Blow {
        public Vector3 at,speed;
        public void Hit(Vector3 by,float rate) {at=at*.3f+by*.66f;speed=by*(rate*.85f);}
        public void Step(Vector3 goal,float rate,float damp,float dt) {
            int n=Max(1,CeilToInt(dt*240));float h=dt/n;
            for(int i=0;i<n;i++) {speed+=((goal-at)*rate-speed*(2*damp))*(rate*h);at+=speed*h;}
        }
    }
    readonly struct Feel {
        public readonly Vector3 blow;
        public readonly float rate,damp,climb,weight;
        public Feel(float twist,float rise,float shove,float rate,float damp,float climb,float weight) {
            blow=new(twist,rise,shove);this.rate=rate;this.damp=damp;this.climb=climb;this.weight=weight;
        }
    }
    // The second half are the other finishes of the same slots.
    static readonly Feel[] feels={
        new(2.6f,7.2f,.047f,41,.46f,.65f,.45f),new(0,0,0,20,.4f,0,1),new(5,13,.098f,16.5f,.40f,0,.8f),new(0,0,0,20,.4f,0,.75f),
        new(3.2f,3.1f,.031f,54,.34f,.55f,1),new(9,-9,-.045f,19,.34f,0,.4f),new(6,19,.060f,35,.42f,.7f,.25f),new(0,0,0,20,.4f,0,.6f),
        new(3.8f,9.4f,.069f,34,.48f,.9f,.7f),default,default,default,
        default,new(7,17,.118f,17.5f,.42f,0,.65f),default,new(0,0,0,20,.4f,0,.5f)
    };
    // Popo's hair hides whatever is held high: tools sit lower and further out, in the same order.
    // The last number opens the chest, so that the far arm clears the ribs.
    static readonly Vector4[] near={
        new(.06f,-.01f,0,24),new(-.09f,.125f,.1f,4),new(.12f,-.05f,.10f,30),new(.15f,-.04f,-.02f),
        new(.06f,.065f,.03f,20),new(.14f,0,.155f,30),new(.15f,.055f,-.15f),new(.075f,.095f,.12f),
        new(.1f,.005f,0,28),default,default,default,
        default,new(.16f,.04f,-.05f),default,new(.13f,.03f,-.09f)
    };
    static Vector3 tuck=new(1.5f,-.42f,.34f);
    int Style=>slot+(Alternate || slot==0 && (finish&4)!=0?8:0);
    Feel Handling=>feels[Style];
    readonly Blow[] blows=new Blow[2];
    // Yaw, rise and height by which a heavy tool trails the body.
    Blow lag;
    // A swung tool is thrown from pose to pose: offset of the hands, and pitch, yaw, roll.
    Blow reach,turn;
    bool Brush=>slot==7 && !Alternate;
    bool Bow=>slot==5 && !Alternate;
    bool Rifle=>slot==0 || slot==2 || slot==4;

    static float Ramp(float a,float b,float v)=>SmoothStep(0,1,InverseLerp(a,b,v));
    static float Pulse(float t,float up,float end)=>Ramp(0,up,t)*(1-Ramp(up,end,t));
    void ResetActions() {
        shotTime=throwTime=sweepTime=4;
        previousShot=p.shot;lastSub=p.subtime;lastUse=p.uses;castTime=4;
        oneHand=holdTime=kick=charge=swipe=brushLift=climb=heavy=idle=pour=0;
        lookPitch=p.pitch;lastHeight=p.Pos.y;stroke=2;ready=Struck=false;
        blows[0]=blows[1]=lag=reach=turn=default;
    }
    // Share of a full kick that is left in one hand.
    float Share(int hand) {
        float full=Handling.blow.z*(slot==2?Force:1);
        return full==0?0:Clamp01(blows[hand].at.z/full);
    }
    float Force=>.5f+.62f*heavy;
    void Recoil(float dt) {
        var feel=Handling;
        climb=Max(0,climb-climb*(p.firing || p.rounds>0?2.4f:7)*dt);
        for(int i=0;i<2;i++) blows[i].Step(Vector3.zero,feel.rate,feel.damp,dt);
        // What the body does first, the tool does a moment later, the heavier the later.
        float moved=p.Pos.y-lastHeight;lastHeight=p.Pos.y;
        float rise=Abs(moved)>.8f?0:Clamp(moved/dt,-9,9);
        lag.Step(new Vector3(-movement.Turn*(16-11*aim),-rise*1.1f,-rise*.0055f)*feel.weight,15,.36f,dt);
    }
    // One blow: thrown at full speed, carried on past its end, then drawn back for the next one while
    // the trigger is held. Only the time since a shot that has already happened is used.
    void Swing(float dt) {
        Vector3 at=default,to=default;
        float t=shotTime,rate=10,damp=.62f;
        if(slot==3) {
            if(t<.15f) {at=rig.Popo?new(.11f,.11f,.23f):new(.06f,.19f,.27f);to=new(66,-15,17);rate=44;damp=.66f;}
            else if(p.firing && t>.25f && t<.8f) {at=new(.05f,-.045f,-.17f);to=new(-24,17,-8);rate=13;damp=.9f;}
            else {rate=11;damp=.42f;}
        } else if(Brush) {
            float beat=stroke==2?.36f:.235f;
            // Out to the right, down on the left, over the head, on the floor.
            Vector3 rightAt=new(.17f,.15f,-.02f),right=new(4,80,-24),leftAt=new(-.17f,.13f,.03f),left=new(13,-76,24);
            Vector3 highAt=new(0,.33f,-.01f),high=new(-84,7,0),lowAt=new(0,-.01f,.07f),low=new(44,0,0);
            if(t<.01f && !ready) {
                (at,to)=stroke==0?(rightAt,right):stroke==1?(leftAt,left):(highAt,high);
                rate=150;damp=1;
            } else if(t<.09f) {
                (at,to)=stroke==0?(leftAt,left):stroke==1?(rightAt,right):(lowAt,low);
                rate=stroke==2?58:64;damp=.74f;
            } else if(p.firing && t>beat*.5f && t<beat+.3f) {
                (at,to)=stroke==0?(leftAt+new Vector3(0,.03f,-.05f),left+new Vector3(-9,-13,0)):
                    stroke==1?(highAt,high):(rightAt+new Vector3(0,.02f,-.05f),right+new Vector3(-8,11,0));
                rate=stroke==0?22:29;damp=.95f;
            } else if(t<beat+.02f && stroke!=2) {
                (at,to)=stroke==0?(leftAt,left*1.1f):(rightAt,right*1.1f);rate=15;damp=.8f;
            } else {to=new(18,0,0);rate=13;damp=.8f;}
        } else if(slot==7) {
            bool back=(previousShot&1)==0;
            Vector3 overAt=new(.09f,.19f,-.15f),over=new(-74,46,-22),downAt=new(-.25f,-.10f,.07f),down=new(24,-70,-52);
            Vector3 crossAt=new(-.24f,.17f,-.08f),cross=new(-66,-52,40),outAt=new(.12f,-.10f,.08f),wide=new(24,74,54);
            if(t<.01f && !ready) {(at,to)=back?(crossAt,cross):(overAt,over);rate=150;damp=1;}
            else if(t<.13f) {(at,to)=back?(outAt,wide):(downAt,down);rate=47;damp=.72f;}
            else if(p.firing && t>.21f && t<.85f) {(at,to)=back?(overAt,over):(crossAt,cross);rate=17;damp=.95f;}
            else if(t<.27f) {(at,to)=back?(outAt,wide*1.08f):(downAt,down*1.08f);rate=12;damp=.8f;}
            else {rate=9.5f;damp=.75f;}
        }
        reach.Step(at,rate,damp,dt);turn.Step(to,rate,damp,dt);
        if(t>.1f) ready=p.firing && (turn.at-to).sqrMagnitude<900;
    }

    Vector3 Actions(float dt) {
        float before=shotTime;
        bool fresh=previousShot!=p.shot;
        Struck=false;
        if(fresh) {
            var feel=Handling;
            int hand=second && (p.shot&1)==0?1:0;
            shotTime=0;previousShot=p.shot;
            // The same count as the rules keep, worked out from the shots that every peer can see.
            stroke=before>(stroke==2?.36f:.235f)+.3f?0:(stroke+1)%3;
            if(slot==1 && (before>.6f || Vector3.Dot(p.tip-p.Pos,p.Facing*Vector3.forward)>1.62f)) sweepTime=.006f;
            var by=feel.blow*(slot==2?Force:1);
            blows[hand].Hit(new Vector3(slot==2 || slot==5 || (p.shot&1)==0?by.x:-by.x,by.y,by.z),feel.rate);
            climb=Min(climb+feel.climb,feel.climb*6);
            (hand==1?other:gear)?.Fire();
        }
        heavy=p.charge>0?p.charge:Max(0,heavy-(shotTime<.3f?0:3)*dt);
        if(p.dry>lastDry+.01f) blows[0].speed+=new Vector3(70,-240,-.7f);
        lastDry=p.dry;
        Recoil(dt);
        equip=Min(1,equip+dt*(3.9f-1.6f*Handling.weight));pumpTime=Min(4,pumpTime+dt);
        if(p.subtime>lastSub+.1f)throwTime=0;
        lastSub=p.subtime;
        if(!fresh) {shotTime=Min(4,shotTime+dt);sweepTime=Min(4,sweepTime+dt);}
        throwTime=Min(4,throwTime+dt);
        castTime=lastUse!=p.uses?0:Min(4,castTime+dt);lastUse=p.uses;
        float settle=slot switch {2=>.44f,3=>.5f,5=>.42f,7=>Alternate?.5f:.3f,_=>.2f};
        bool shooting=p.firing || p.rounds>0 || shotTime<settle || p.Casting(2);
        if(p.Casting(2) && p.castAge>.45f) {blows[0].speed+=new Vector3((movement.Beat*37%2-1)*26,-34,-.30f)*Min(1,dt*30);climb=Min(climb+dt*5,3);}
        aim=Lerp(aim,shooting?1:0,1-Exp(-dt*(shooting?36:9)));
        holdTime=shooting?holdTime+dt:0;
        idle=shooting || movement.Effort>.06f || movement.Flight>.05f || p.subtime>0?0:idle+dt;
        charge=Lerp(charge,p.charge,1-Exp(-(p.charge<charge?34:13)*dt));
        lookPitch=Lerp(lookPitch,p.pitch,1-Exp(-35*dt));
        float left=Share(1),share=Share(0);
        kick=Max(left,share)*(slot==4?.46f:slot==6?.7f:1);
        // Throw and slash timings are local to the visual rig. They never
        // determine projectile creation, damage or cadence.
        toss=!second?Max(Pulse(throwTime,.089f,.354f),slot==7 || slot==1?0:Hail):0;
        draw=Bow?Min(1,.7f+shotTime*11)*(1-Ramp(.07f,.4f,shotTime)):0;
        var twist=Vector3.zero;
        if(slot==3 || slot==7) {
            Swing(dt);
            pour=slot==3?Clamp(turn.at.x/66,-.42f,1.2f):0;
            swipe=slot==7?Clamp(turn.at.y/76,-1.3f,1.3f):0;
            // The shoulders lead the arms: they already turn toward the end of the blow.
            float lead=slot==7?swipe+Clamp(turn.speed.y*.00035f,-.45f,.45f):0;
            twist=new(slot==3?9*pour:Clamp(turn.at.x*.16f+turn.speed.x*.004f,-13,17),lead*25-pour*21,-pour*7-8*swipe);
        }
        if(Brush) {
            // A slam ends on the floor, so let the bristles find it.
            bool up=stroke==2?shotTime<.05f || p.firing && shotTime>.17f && shotTime<.66f:shotTime<.27f || p.firing && shotTime<.53f;
            brushLift=MoveTowards(brushLift,up?1:0,dt*(up?36:stroke==2?34:6.5f));
            Struck=stroke==2 && before<.05f && shotTime>=.05f;
        }
        if(slot==1) {
            float last=sweep,s=sweepTime;
            // Whipped up, a breath at the top, dropped with its full weight.
            sweep=s<.058f?1-Pow(1-s/.058f,3):s<.105f?1+.05f*Sin((s-.058f)*67):s<.235f?1-Pow((s-.105f)/.13f,2.3f):
                s<.42f?.085f*Exp(-13*(s-.235f))*Abs(Sin((s-.235f)*39)):0;
            Struck=s>=.235f && s-dt<.235f && last>0;
            twist=new(-9*sweep+13*Ramp(.10f,.235f,s)*(1-Ramp(.25f,.5f,s))+7*aim*movement.Run,0,0);
        }
        if(Struck) lag.speed+=new Vector3(0,-150,-.85f);
        return twist+new Vector3(-2*charge+climb*.7f-share*Handling.weight*3.2f,
            toss*16+(Rifle?rig.Popo?12+19*aim:31*aim:0)+(Bow?(rig.Popo?-18-16*aim:-17*aim)-10*charge+8*draw:0)+(second?5.5f:7*Handling.weight)*(share-left),4*toss);
    }

    // Contact point on each supplied weapon, in the rear grip's coordinate system.
    Vector3 Support() => slot switch {
        0 when (finish&4)==0=>new(0,-.003f,.192f),
        0=>new(-.044f,-.037f,.207f),
        1=>new(.006f,.013f,.147f),
        2=>new(-.007f,.021f,.186f),
        4=>new(-.119f,-.075f,.166f),
        7=>new(-.007f,.019f,.132f),
        _=>new(-.025f-.035f*draw,.003f+.02f*draw,-.145f-(.092f*charge+.105f*draw)*(rig.Popo?.65f:1))
    };

    // The neutral finger shapes wrap a vertical handle after this rotation.
    // Ground tools instead run lengthwise through both palms.
    Quaternion Wrist(float side,Quaternion rotation,bool brace) {
        var vertical=rig.Popo?Quaternion.LookRotation(Vector3.up,new Vector3(.14f*side,0,-.99f)):Quaternion.Euler(-57,0,-37*side);
        if(GroundTool || brace && !Bow && (slot!=0 || (finish&4)!=0))
            return rotation*Quaternion.AngleAxis(side*58,Vector3.forward)*Quaternion.Euler(-90,0,0)*vertical;
        if(slot==3)return rotation*Quaternion.Euler(0,0,-93)*vertical;
        if(slot==7 && Alternate || slot==5 && Alternate)
            return rotation*Quaternion.Euler(0,0,68)*Quaternion.Euler(-90,0,0)*vertical;
        return rotation*Quaternion.Euler(0,brace?(Bow?67:32):-side*21,0)*vertical;
    }
    static Vector3 Constrain(Arm arm,Vector3 grip,Quaternion wrist) {
        var center=arm.chain.Origin+wrist*arm.anchor;
        return center+Vector3.ClampMagnitude(grip-center,arm.chain.Reach-.004f);
    }

    void AimPose(Arm arm,out Vector3 grip,out Quaternion rotation) {
        float side=arm.side;
        var blow=blows[side>0?0:1].at;
        float step=movement.Swing*(1-movement.Brace),sway=movement.VerticalSway;
        float flight=movement.Flight;
        var chest=movement.Chest;
        float tilt=Lerp(15,lookPitch,aim);
        float yaw=-side*13*(1-aim);
        float roll=movement.Turn*3+step*3;
        // The chest follows the gait, while the support hand dampens vertical
        // weapon motion during aim. Leave room above the stock for the face.
        var pivot=chest+new Vector3(-.024f*step,.041f-.01f*sway*(1-movement.Brace)+.019f*sway*movement.Brace,0);
        var rest=new Vector3(.122f,-.116f-.031f*step,.269f-.062f*step);
        var raised=new Vector3(.105f,-.038f,.248f);
        if(Rifle) {
            // Settle the stock toward the hip at speed. Keep both palms
            // constrained to the same grip frame throughout the lift.
            float carry=movement.Effort*(1-aim);
            rest.y-=.048f*movement.Run+.026f*movement.Landing;
            rest.z-=.043f*movement.Run;
            tilt+=carry*(7+6*movement.Run+3*sway)+movement.Landing*7;
            yaw+=carry*(5*step-8);
            roll-=carry*(9+4*step);
            rest.x+=.076f;raised.x+=.21f;raised.y-=.05f;
            yaw+=7*(1-aim);
            if(slot==2) {tilt+=9;raised.z-=.025f;raised.y+=.025f;}
            if(slot==4) {rest.y-=.032f;raised.y-=.02f;}
            float high=Ramp(-12,-58,tilt);
            raised.x+=.077f*high;
            raised.y-=.105f*high;
            roll+=charge*3;
        } else if(GroundTool) {
            rest=new Vector3(.103f,-.151f,.232f);
            raised=new Vector3(slot==1?.084f:.165f,-.185f,.26f);
            yaw=roll=0;
            tilt=42;
        } else if(slot==3) {
            rest=new Vector3(.235f,-.151f,.16f-.08f*step);
            raised=new Vector3(.235f,-.088f,.26f);
            tilt=5+turn.at.x;
            yaw=-(1-aim)*6+turn.at.y;roll=3*step+turn.at.z;
        } else if(slot==6) {
            rest=new Vector3(.272f*side,-.215f-.071f*step*side,.215f-.116f*step*side);
            raised=new Vector3(.365f*side,-.062f,.384f);
            yaw=side*(17*(1-aim)-1.4f*aim);
            tilt+=13*(1-aim);
            roll+=side*(9-4*aim);
            raised.y+=.0011f*blow.y;
        } else if(Bow) {
            rest=new Vector3(.098f,-.075f,.328f);
            raised=new Vector3(.176f,.036f+.014f*charge,.41f+.045f*charge);
            tilt=Clamp(tilt,-35,40);roll-=29*(1-aim)+(rig.Popo?58:25);
        } else if(slot==5) {
            rest=new Vector3(.287f,-.135f,.235f);
            raised=new Vector3(.293f,-.016f,.353f);
        } else {
            rest=new Vector3(.303f,-.188f,.168f);
            raised=new Vector3(.23f,-.03f,.33f);
            float still=1-Min(1,Abs(swipe));
            tilt=Lerp(-34,5,aim)*still+turn.at.x;
            yaw=(19*(1-aim)-3)*still+turn.at.y;
            roll=turn.at.z;
        }
        if(rig.Popo) {
            Vector3 by=near[Style];by.x*=side;
            rest+=by;raised+=by;
        }
        // A long stock needs clearance both under the chin and above the deck.
        if(slot==2)tilt=Clamp(tilt,-42,55);
        if(slot==5 && Alternate)tilt=Clamp(tilt,-50,42);
        tilt-=flight*6*(1-aim);
        Character(side,ref tilt,ref yaw,ref roll,ref rest,ref raised);
        rotation=Quaternion.Euler(tilt,yaw,roll);
        if(!GroundTool && slot!=3 && slot!=7) {
            float pitch=Clamp(tilt,-50,58);
            raised=Quaternion.Euler(pitch,0,0)*raised;
            raised.z+=.094f*Min(1,Abs(pitch)/45);
            if(slot==2 || slot==5 && Alternate)raised.y+=.143f*Ramp(16,49,pitch);
        }
        if(!GroundTool && !Bow)rest+=new Vector3((second?.16f:.03f)*side,(second?.19f:.045f)+.04f*Max(-movement.Rise,0),second?-.11f:-.02f)*flight;
        grip=pivot+Vector3.Lerp(rest,raised,aim);
        if(slot==3 || slot==7)grip+=reach.at*(Brush?brushLift:1);
        if(GroundTool) {
            grip+=new Vector3(0,.17f,.03f)*sweep;
            // The floor is felt through the pole.
            if(slot==1 && p.firing)grip.y+=.005f*movement.Effort*Sin(movement.Beat*41)*(1-sweep);
            rotation=Quaternion.Euler(42-Lift*sweep,0,0);
        }
        float late=1-equip;
        grip+=new Vector3(.03f*side,-.21f,-.06f)*(late*late);
        grip.z-=blow.z+.0035f*climb;
        grip.y+=lag.at.z;
    }

    void Character(float side,ref float tilt,ref float yaw,ref float roll,ref Vector3 rest,ref Vector3 raised) {
        float t=movement.Beat,still=(1-aim)*(1-movement.Effort);
        float late=(1-equip)*(1-equip);
        var blow=blows[side>0?0:1].at;
        if(GroundTool) return;
        rest.y+=.006f*Sin(t*1.9f)*still;
        roll+=1.4f*Sin(t*1.9f+.7f)*still+blow.x-lag.at.x*.35f;
        tilt+=.9f*Sin(t*1.9f+1.9f)*still-blow.y-climb-lag.at.y;
        yaw+=lag.at.x;
        tilt+=late*(slot==7?-70:slot==5?-30:52);
        roll+=late*side*(slot==6?-150:slot==0?-48:slot==2?34:22);
        float turn=Repeat(idle-3.2f,7.4f),habit=idle>3.2f?Ramp(0,.32f,turn)*(1-Ramp(1.5f,1.95f,turn))*still:0;
        float beat=Sin(turn*11)*habit;
        switch(slot) {
            case 0:tilt-=17*habit;roll+=side*(26*habit+3*beat);rest.y+=.05f*habit;break;
            case 2:tilt-=9*habit;roll-=24*habit;yaw-=13*habit;rest.y+=.045f*habit;break;
            case 3:roll+=9*Sin(turn*5)*habit;rest+=new Vector3(.03f*Sin(turn*5),.02f*habit,.05f*Cos(turn*5))*habit;break;
            case 4:rest.y+=.018f*Abs(Sin(turn*9))*habit;tilt-=6*habit;break;
            case 5:
                if(Alternate) {tilt-=20*habit;rest.y+=.05f*habit;} else {roll+=15*habit;tilt+=3*beat;}
                break;
            case 6:tilt-=58*habit;rest.y+=.13f*habit;rest.z+=.05f*habit;yaw-=side*13*habit;roll+=side*4*beat;break;
            case 7:roll+=side*6*beat;tilt+=26*habit;rest.y+=.03f*habit;break;
        }
        if(charge>.02f) {
            float strain=charge*charge;
            float shake=Sin(t*71)*strain,shiver=Sin(t*53+1)*strain;
            if(slot==2) {raised.z-=.05f*charge;roll+=.8f*shake;tilt+=.35f*shiver;}
            if(slot==4) {raised.y-=.022f*charge;roll+=1.7f*shake;tilt+=.9f*shiver;}
            if(Bow)roll+=.9f*shake;
        }
        if(slot==4 && p.rounds>0) {roll+=2.1f*Sin(t*88);tilt+=.8f*Sin(t*67);}
    }
    void Work(float dt) {
        if(gear==null || !tool.gameObject.activeInHierarchy)return;
        float pop=1+.17f*Sin(PI*Min(1,equip*1.25f))*(1-equip)-.45f*Pow(1-equip,3);
        tool.localScale=Vector3.one*(size*pop);
        if(second)second.localScale=tool.localScale;
        var beat=new Gear.Beat {
            tank=Clamp01(p.tank/capacity),charge=charge,kick=Share(0),pump=Pulse(pumpTime,.17f,.42f),
            travel=Vector3.Dot(p.velocity,p.Facing*Vector3.forward),
            spread=.40f+.60f*Ramp(.06f,.95f,aim)+.13f*Share(0),swing=swipe,draw=draw,sweep=sweep,pour=pour,
            press=Brush && stroke==2?Ramp(.04f,.06f,shotTime)*(1-Ramp(.08f,.26f,shotTime)):0,
            firing=p.firing,volley=p.rounds>0,hand=arms[1].grip.position
        };
        gear.Pose(beat,dt);
        if(second) {beat.kick=Share(1);other.Pose(beat,dt);}
    }
    // Degrees a flick lifts the drum by.
    const float Lift=88;

    // Sample the plane underneath the tool once. For a sloped floor we first
    // bank the axle across the slope and then solve the required forward pitch.
    readonly struct FloorPlane {
        readonly Vector3 normal;
        readonly float origin;
        readonly Quaternion bank;
        public FloorPlane(Pilot p,Vector3 grip) {
            var point=Vector3.zero;
            normal=Vector3.up;
            if(p.body.enabled && p.grounded) {
                var probe=p.walker.TransformPoint(grip+new Vector3(0,.34f,.67f));
                if(Physics.Raycast(probe,Vector3.down,out var hit,1.72f,1,QueryTriggerInteraction.Ignore) && hit.normal.y>.62f) {
                    point=p.walker.InverseTransformPoint(hit.point);
                    point.y=Clamp(point.y,-.21f,.34f);
                    normal=Quaternion.Inverse(p.Facing)*hit.normal;
                }
            }
            origin=Vector3.Dot(point,normal);
            bank=Quaternion.AngleAxis(Atan2(-normal.x,normal.y)*Rad2Deg,Vector3.forward);
        }
        static float EdgeAngle(float height,float y,float z) {
            return Asin(Clamp(height/Sqrt(y*y+z*z),-.25f,.989f))+Atan2(y,z);
        }
        public Quaternion Roll(Vector3 grip,bool roller,float choke,float scale,float sweep,float air) {
            float height=(Vector3.Dot(grip,normal)-origin)/scale;
            // Extremal points on the imported wheels and bristles. Whichever
            // point contacts the plane first determines the handle angle.
            float angle=roller?
                Min(EdgeAngle(height,-.196f,.95f-choke),Min(EdgeAngle(height,-.179f,.988f-choke),EdgeAngle(height,-.15f,1.021f-choke))):
                Min(EdgeAngle(height,-.079f,.937f-choke),EdgeAngle(height,-.052f,.967f-choke));
            float pitch=(angle+Asin(normal.z))*Rad2Deg;
            return Quaternion.Slerp(bank,Quaternion.identity,air)*Quaternion.Euler(Lerp(pitch,18,air)-Lift*sweep,0,0);
        }
    }

    // Describe the elbow and forearm as two rotating links. The hand trails
    // the upper arm through the passing pose instead of sliding on a line.
    void CarryArm(Arm arm,float weight,Quaternion gripRotation) {
        if(weight<=0)return;
        float s=arm.side;
        float run=movement.Run;
        float lead=-s*movement.Swing,lag=s*movement.FollowThrough;
        bool loaded=s>0;
        // Carry the weapon near the ribs. Only the empty arm gets a full
        // backswing, with a delayed forearm and a relaxed wrist at toe-off.
        float shoulder=loaded ? -13-6*run+(7+4*run)*lead :
            -11-16*run+(23+18*run)*lead;
        float flex=loaded ? 79+14*run-4*lead+4*lag :
            28+44*run+lead*(9+6*run)+lag*(6+5*run);
        float fore=shoulder+flex;
        shoulder-=(loaded?6:34)*movement.Landing;fore=shoulder+flex;
        // Sweep back close to the ribs, lift across the chest on recovery.
        Vector3 Link(float degrees,float spread) {
            float a=degrees*Deg2Rad;
            return new Vector3(s*spread,-Cos(a),Sin(a));
        }
        var upper=Link(shoulder,(loaded?.53f:.25f)+run*.1f-.062f*lead);
        var lower=Link(fore,loaded?.06f:-.07f-.135f*lead);
        // A jump opens the arms like wings, wide enough to show beside the hair from behind:
        // low at take-off, level at the top, floating above the shoulder in the fall.
        float air=movement.Flight;
        if(air>.01f) {
            float up=Max(movement.Rise,0),down=Max(-movement.Rise,0),top=1-up-down;
            Vector3 Mix(Vector3 a,Vector3 b,Vector3 c) {var v=a*up+b*top+c*down;v.x*=s;return v;}
            upper=Vector3.Slerp(upper.normalized,loaded?Mix(new(.72f,-.62f,-.22f),new(.8f,-.46f,-.2f),new(.86f,-.16f,-.1f)):
                Mix(new(.84f,-.42f,-.34f),new(.93f,-.18f,-.3f),new(.88f,.38f,-.1f)),air);
            lower=Vector3.Slerp(lower.normalized,loaded?Mix(new(.36f,-.1f,.92f),new(.42f,.12f,.88f),new(.4f,.3f,.86f)):
                Mix(new(.93f,-.16f,-.16f),new(.84f,.46f,-.02f),new(.62f,.78f,.02f)),air);
        }
        var hand=loaded?gripRotation:Quaternion.Slerp(Quaternion.Euler(-fore+2+lag*10,-s*(17+7*lead),-s*36),Quaternion.Euler(-14,0,s*(66+38*Max(-movement.Rise,0))),air);
        arm.chain.SwingArm(upper,lower,hand,weight);
    }

    void FreePose(Arm arm,out Vector3 wrist,out Quaternion rotation) {
        float s=arm.side;
        float stride=movement.Swing*s;
        float reach=movement.Effort,air=movement.Flight;
        float bend=stride*stride*.058f+movement.Run*reach*(.152f-.076f*stride);
        var origin=arm.chain.Origin;
        wrist=origin+new Vector3((rig.Popo?.112f:.067f)*s,-.398f+bend+.114f*air+.047f*reach,
            .041f-(.161f+.154f*movement.Run)*stride+.062f*air-.041f*movement.Landing);
        rotation=Quaternion.Euler(-17+stride*31-air*15,0,-s*(34+8*air));
        // The empty hand stays out for balance and answers each blow of the other one.
        float poise=.92f*aim;
        wrist=Vector3.Lerp(wrist,origin+new Vector3(s*(.215f+.05f*Share(0)),-.235f+.012f*Sin(movement.Beat*2.3f)+.05f*Share(0),.015f-.09f*stride-.05f*Share(0)),poise);
        rotation=Quaternion.Slerp(rotation,Quaternion.Euler(-26,0,-s*62),poise);
        if(celebrate) {
            float lift=Mathf.SmoothStep(0,1,(movement.CheerTime-.11f)/.22f);
            float pulse=Sin(movement.CheerTime*7.2f+s*.54f);
            Vector3 goal=avatar==1?new Vector3(.369f*s,.16f+.069f*pulse,.105f):
                avatar==2 && s>0?new Vector3(-.095f,-.111f,.205f):
                new Vector3((avatar==0?.21f:.283f)*s,.317f+.046f*pulse,.131f);
            wrist=origin+Vector3.Lerp(new Vector3(.092f*s,-.18f,.26f),goal,lift);
            rotation=Quaternion.Slerp(Quaternion.Euler(-56,0,-s*28),
                avatar==2 && s>0?Quaternion.Euler(-75,0,49):
                PalmForward(s,s*(avatar==1?58+10*pulse:21+8*pulse)),lift);
        } else if(defeat) {
            wrist=origin+new Vector3(.057f*s,-.413f,.056f);
            rotation=Quaternion.Euler(12,0,-s*28);
        }
    }

    void Bend(Arm arm,Vector3 wrist,Quaternion rotation,float curl,float dt) {
        float side=arm.side;
        var pole=new Vector3(side*(.85f+.17f*aim),-.93f,-.73f);
        // Tuck the elbow under the tool, or it hides the tool from the player's own lens.
        if(Rifle && side>0 || second)pole.x-=side*.72f*aim;
        if(arm.side>0 && !second)
            pole=Vector3.Lerp(pole,new Vector3(.35f,-.91f,-1.55f),oneHand);
        if(!celebrate && !defeat && (arm.side<0 && !second || second)) {
            float drive=second?movement.Effort:oneHand;
            pole=Vector3.Lerp(pole,new Vector3(side*.58f,-.94f,-1.68f),drive);
        }
        if(celebrate)pole=new Vector3(side*1.3f,.15f,-.85f);
        else if(curl>.5f) {
            // Steer the elbow toward the plane of the grip as the muzzle dips.
            var palm=rotation*arm.anchor.normalized;
            float align=Ramp(.16f,.79f,-palm.y)*.88f*Ramp(.5f,.85f,curl)*(1-oneHand);
            pole=Vector3.Lerp(pole,new Vector3(side*.7f,.11f,-.59f)-palm,align);
        }
        if(rig.Popo && !celebrate) {
            // A short upper arm would sink into the ribs. Lift the elbow out and round the chest.
            var to=(wrist-arm.chain.Origin).normalized;
            pole=Vector3.Lerp(pole,new Vector3(side*tuck.x,tuck.y,tuck.z),Ramp(-.2f,.35f,-side*to.x)*Ramp(.1f,.5f,to.z));
        }
        arm.chain.ReachFor(wrist,pole,Quaternion.Euler(0,aim*10,0),rotation);
        arm.Curl(curl,dt);
    }

    void PoseHands(float dt) {
        bool visible=!hideWeapon && !celebrate && !defeat;
        if(!visible)oneHand=0;
        bool paired=visible && (Rifle || GroundTool || Bow);
        movement.Open=Lerp(movement.Open,rig.Popo && visible?near[Style].w:0,1-Exp(-12*dt));
        var right=arms[0];var left=arms[1];
        foreach(var arm in arms) {
            float s=arm.side;
            float reach=aim*6+(s<0?toss*24:0);
            float swing=movement.Swing*(1-movement.Brace);
            float shrug=movement.Flight*7+movement.VerticalSway*2.2f-s*swing*3.4f;
            arm.Follow(dt);
            arm.Blade(-aim*3,-s*reach+4.8f*swing,s*(celebrate?6:shrug));
        }
        if(!visible) {
            foreach(var arm in arms) {
                FreePose(arm,out var relaxed,out var hand);
                Bend(arm,relaxed,hand,celebrate?(avatar!=1 && arm.side>0?.89f:0):hideWeapon?0:arm==right || second?1:0,dt);
            }
            tool.rotation=p.Facing*Quaternion.Euler(celebrate?-56:48,40,0);
            if(second)second.rotation=p.Facing*Quaternion.Euler(celebrate?-56:48,-40,0);
            return;
        }

        // Light blasters leave the foregrip while travelling. Two-handed
        // tools keep both contacts. Begin returning before the next shot.
        bool loose=slot==0 || slot==4;
        float release=loose && !p.firing && toss<.01f ?
            Max(Ramp(.2f,.86f,movement.Effort),Ramp(.3f,.7f,movement.Flight))*(1-Ramp(.04f,.35f,aim)):0;
        oneHand=MoveTowards(oneHand,release,dt*(release>oneHand?6.2f:11.5f));
        float carry=SmoothStep(0,1,oneHand);
        AimPose(right,out var grip,out var rotation);
        if(carry>0) {
            float beat=movement.Swing,run=movement.Run;
            var position=right.chain.Origin+new Vector3(.151f+.016f*run,
                -.218f+.035f*run-.018f*beat,.189f-.035f*beat);
            grip=Vector3.Lerp(grip,position,carry);
            rotation=Quaternion.Slerp(rotation,Quaternion.Euler(16-9*run+beat*3,
                10+3*beat,12+3*beat),carry);
        }
        var main=Quaternion.identity;
        var brace=Quaternion.identity;
        var support=Vector3.zero;
        var plane=GroundTool?new FloorPlane(p,grip):default;
        // Intersect both arms' reachable regions. Holding a roller changes the
        // handle angle as the hands move, so refine the contact on the same plane.
        int iterations=GroundTool?3:paired?2:1;
        float flick=sweep+.95f*(1-equip)*(1-equip);
        for(int i=0;i<iterations;i++) {
            if(GroundTool)rotation=plane.Roll(grip,slot==1,Choke,tool.localScale.x,flick,movement.Flight);
            if(Brush)rotation=Quaternion.Slerp(rotation,Quaternion.Euler(turn.at),brushLift);
            main=Wrist(1,rotation,false);
            brace=Wrist(-1,rotation,true);
            support=rotation*Support()*tool.localScale.x;
            if(paired && carry<1)grip=Vector3.Lerp(Constrain(left,grip+support,brace)-support,grip,carry);
            grip=Constrain(right,grip,main);
        }
        Bend(right,grip-main*right.anchor,main,1,dt);
        CarryArm(right,carry,main);
        tool.rotation=p.Facing*rotation;

        Vector3 target;Quaternion wrist;
        Quaternion offhand=Quaternion.identity;
        float curl;
        if(second) {
            AimPose(left,out var other,out offhand);
            wrist=Wrist(-1,offhand,false);
            target=other-wrist*left.anchor;
            curl=1;
        } else if(paired) {
            target=grip+support-brace*left.anchor;
            wrist=brace;
            curl=Bow?1-draw:.98f;
        } else {
            FreePose(left,out target,out wrist);
            if(slot==7)target+=new Vector3(-.05f*Abs(swipe),.09f*Abs(swipe),-.17f*swipe);
            if(slot==3)target+=new Vector3(-.124f,.095f,-.179f)*pour;
            curl=.36f*movement.Effort;
        }
        float swingWeight=paired?carry:second?0:Max(movement.Effort,movement.Flight)*(1-aim);
        if(swingWeight>0) {
            // Reach outward while the wrist clears the foregrip.
            if(paired)target+=Vector3.left*(.085f*Sin(PI*carry));
            curl=Lerp(curl,.29f+.61f*movement.Run,swingWeight);
        }
        if(toss>0) {
            target=Vector3.Lerp(target,left.chain.Origin+Vector3.Lerp(new Vector3(-.082f,.148f,.382f),avatar==3?new Vector3(-.40f,.17f,.14f):new Vector3(-.27f,.34f,.09f),Hail),toss);
            wrist=Quaternion.Slerp(wrist,Quaternion.Euler(-75,16,33),toss);
            curl=Lerp(curl,.95f*Hail,toss);
        }
        Bend(left,target,wrist,curl,dt);
        CarryArm(left,swingWeight*(1-toss),wrist);
        if(second)second.rotation=p.Facing*offhand;
    }
}
