using UnityEngine;

public sealed class Shoulder {
    const float Radius=.18f;
    Pilot subject;
    Vector3 lastPosition;
    float distance,fov,recoil;
    // Picture only. None of these reach Sight, so the shot always lands on the reticle.
    float trauma,roll,rollSpeed,dip,dipSpeed,punch,clock;
    bool airborne;
    float falling;
    // The frame trails the body, so a jump rises in the picture and a start pulls away from it.
    float height,lag,focus;Vector3 slip,slipSpeed;
    public float strength=1,give=1;
    public void Shake(float amount)=>trauma=Mathf.Min(1,trauma+amount);
    public void Tilt(float degrees)=>rollSpeed+=degrees*18;
    public void Punch(float degrees)=>punch=Mathf.Clamp(punch+degrees,-9,9);
    public void Dip(float metres)=>dipSpeed-=metres*22;
    int lastShot;

    // Both the host's shot and the player's lens use this line. Keep the sight
    // independent of frame time, view smoothing, and how far the boom retracts.
    static Vector3 Sight(Pilot p,Quaternion aim) {
        Vector3 pivot=p.Pos+Vector3.up*1.48f;
        // Preserve clearance above the hair when looking steeply up or down.
        float lift=.46f+.33f*(1-Mathf.Cos(p.pitch*Mathf.Deg2Rad));
        // Give two-handed weapons room beside the backpack. Use a stable
        // offset by slot so a trigger press cannot move the aiming line.
        float side=p.kit switch {0 or 2 or 4 or 5=>.49f,3 or 7=>.29f,_=>.115f};
        Vector3 shift=aim*new Vector3(side,lift,0);
        float span=shift.magnitude;
        if(Physics.SphereCast(pivot,Radius,shift/span,out var wall,span,1,QueryTriggerInteraction.Ignore))
            shift*=Mathf.Max(0,wall.distance-.025f)/span;
        return pivot+shift;
    }

    public void Follow(Camera cam,Pilot p,float dt) {
        bool cut=subject!=p || dt>=.5f || (lastPosition-p.Pos).sqrMagnitude>36f;
        subject=p;lastPosition=p.Pos;
        bool firing=p.firing || p.rounds>0;
        float arm=4.12f,lens=63f,kick=.045f;
        float charge=Mathf.SmoothStep(0,1,p.charge);
        if(p.Diving) {
            float speed=Mathf.Clamp01(p.velocity.magnitude/10.8f);
            arm=3.82f+.62f*speed;lens=65f+11f*speed;kick=0;
        } else {
            switch(p.kit) {
                case 1: case 7: // Keep the entire sweep and the lane in frame.
                    arm=firing?4.54f:4.28f;lens=firing?67:64;kick=p.held?0:.07f;break;
                case 2: // Narrow the sight without cropping the player's feet.
                    arm+=.78f*charge;lens-=15f*charge;kick=.24f;break;
                case 3: arm=4.36f;lens=65f;kick=.17f;break;
                case 4: lens-=4f*Mathf.Max(charge,p.rounds>0?1f:0f);kick=.026f;break;
                case 5: arm=4.25f;lens-=6f*charge;kick=.13f;break;
                case 6: arm=4.24f;lens=firing?66:64;kick=.03f;break;
                default: if(firing) {arm=4.06f;lens=61f;} break;
            }
        }

        // A short axial impulse gives heavy shots weight while leaving aim alone.
        recoil=cut?0:recoil*Mathf.Exp(-16f*dt);
        var hands=p.art as CrewPilot;
        if(!cut && lastShot!=p.shot) {
            recoil=kick;
            // The frame leans a hair with each blow and each pistol.
            if(p.kit==7 && hands!=null) Tilt(-.7f*hands.SwingSide);
            else if(p.kit==6) Tilt((p.shot&1)==0?.2f:-.2f);
        }
        if(!cut && hands!=null && hands.Struck) Dip(p.kit==1?.045f:.06f);
        lastShot=p.shot;
        if(p.Casting(6)) {arm=5.1f;lens=77;}
        else if(p.Casting(2)) {arm=4.7f;lens=70;}
        fov=cut?lens:Mathf.Lerp(fov,lens,1-Mathf.Exp(-10f*dt));
        var aim=p.Aim;
        var origin=Sight(p,aim);
        var back=aim*Vector3.back;
        float desired=arm;
        float eased=cut?desired:Mathf.Lerp(distance,desired,1-Mathf.Exp(-13f*dt));
        float limit=Mathf.Max(desired,eased)+recoil;
        if(Physics.SphereCast(origin,Radius,back,out var wall,limit,1,QueryTriggerInteraction.Ignore))
            limit=Mathf.Max(.025f,wall.distance-.04f);
        // The reticle can clear a crate even though it hides the entire player.
        // Limit the same axis when the diagonal back to the torso is occluded.
        var chest=p.Pos+Vector3.up*(p.Diving?.46f:1.14f);
        var diagonal=origin+back*limit-chest;
        float span=diagonal.magnitude;
        if(span>.01f && Physics.SphereCast(chest,.12f,diagonal/span,out var cover,span,1,QueryTriggerInteraction.Ignore))
            limit=Mathf.Max(.025f,limit*Mathf.Max(0,cover.distance-.04f)/span);
        // Retract before rendering a wall. Ease out after clearing it.
        distance=Mathf.Min(limit,eased);
        // The kick rides on top of the smoothed boom, or the smoothing would swallow it.
        float pushed=Mathf.Min(limit,distance+recoil);
        Sway(p,cut,dt);
        float shake=trauma*trauma*strength;
        var offset=aim*new Vector3(Mathf.Sin(clock*1.7f),Mathf.Sin(clock*2.3f+1),0)*(.075f*shake)+Vector3.up*(dip*strength+lag*give)+slip*give;
        // Never push the lens into the ceiling or the floor that the boom just avoided.
        if(offset.sqrMagnitude>1e-6f && Physics.SphereCast(origin+back*pushed,.1f,offset.normalized,out var block,offset.magnitude,1,QueryTriggerInteraction.Ignore))
            offset=offset.normalized*Mathf.Max(0,block.distance-.02f);
        // Turn the lens back onto the aimed point: the shot still lands on the reticle.
        float reach=Physics.Raycast(origin,aim*Vector3.forward,out var mark,60,1,QueryTriggerInteraction.Ignore)?Mathf.Max(5,mark.distance):60;
        focus=cut?1/reach:Mathf.Lerp(focus,1/reach,1-Mathf.Exp(-12*dt));
        var turn=Quaternion.LookRotation(aim*Vector3.forward*(1/focus+pushed)-offset,aim*Vector3.up)
            *Quaternion.Euler(0,0,(roll+2.1f*shake*Mathf.Sin(clock*1.1f))*strength);
        cam.transform.SetPositionAndRotation(origin+back*pushed+offset,turn);
        cam.nearClipPlane=.055f;
        cam.fieldOfView=fov+punch*strength;
    }

    // Springs that always return to rest, on real time so they never freeze off centre.
    void Sway(Pilot p,bool cut,float dt) {
        if(cut) {trauma=roll=rollSpeed=dip=dipSpeed=punch=falling=lag=0;slip=slipSpeed=Vector3.zero;height=p.Pos.y;airborne=false;return;}
        float step=Mathf.Min(dt,.034f);
        clock+=step*30;
        trauma=Mathf.Max(0,trauma-1.9f*step);
        punch*=Mathf.Exp(-9*step);
        rollSpeed+=(-190*roll-19*rollSpeed)*step;roll+=rollSpeed*step;
        dipSpeed+=(-210*dip-20*dipSpeed)*step;dip+=dipSpeed*step;
        dip=Mathf.Clamp(dip,-.24f,.12f);
        // A jump lifts the frame a touch, the landing presses it down by the speed of the fall.
        bool air=!p.grounded && p.form!=Form.Climb && p.flight<=0;
        if(air) falling=Mathf.Min(falling,p.vertical);
        float rise=p.Pos.y-height;height=p.Pos.y;
        bool carried=p.flight>0 || p.form==Form.Climb;
        lag=Mathf.Clamp((lag-(carried?0:air?.5f:.8f)*rise)*Mathf.Exp(-(air?4.2f:13)*step),-.5f,.5f);
        var trail=Vector3.ClampMagnitude(new Vector3(p.velocity.x,0,p.velocity.z)*-.026f,.3f);
        slipSpeed+=((carried?Vector3.zero:trail)-slip)*(60*step)-slipSpeed*(15*step);slip+=slipSpeed*step;
        if(!air && airborne) {
            float hard=Mathf.Clamp01((-falling-4)/11);
            if(hard>0) {Dip(.05f+.13f*hard);if(hard>.55f) Shake(.22f*hard);}
            falling=0;
        }
        airborne=air;
    }

    public static Vector3 Target(Pilot p,float range) {
        var aim=p.Aim;
        var origin=Sight(p,aim);
        var forward=aim*Vector3.forward;
        return Physics.Raycast(origin,forward,out var h,range,1,QueryTriggerInteraction.Ignore)?h.point:origin+forward*range;
    }
}
