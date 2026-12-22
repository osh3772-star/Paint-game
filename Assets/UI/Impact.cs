using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.Controls;

public partial class Drift {
    const float ReadyFlight=.52f;
    float fallAt=-9,riseAt=-9,dryAt=-9,lowAt=-9,fullAt=-9,refuseAt=-9,seedAt=-9,landAt=-9;
    float hpShown=100,hpHold,drySeen,tankLast,meterLast;
    bool seenUp,seenLow,landed;
    int seenCount=-1,woundsSeen;
    Pilot fighter;

    // Notes what happened to the player this frame, before the HUD is drawn.
    void Impact() {
        if(!InMatch) {seenCount=-1;return;}
        if(fighter!=me) {
            fighter=me;fallAt=riseAt=dryAt=lowAt=fullAt=refuseAt=seedAt=landAt=-9;
            seenUp=me.Alive;seenLow=false;landed=me.meter>=1;woundsSeen=me.wounds;
            hpShown=me.hp;drySeen=0;tankLast=me.tank;meterLast=me.meter;
        }
        int count=phase==Phase.Countdown?Mathf.CeilToInt(remaining):phase==Phase.Live?0:-1;
        if(count!=seenCount && !AtSea) {
            if(count>0 && seenCount>0) audioBank.Play(Cue.Blast,null,.4f,.85f);
            else if(count==0 && seenCount==1) {audioBank.Play(Cue.Blast,null,.9f);audioBank.Play(Cue.Vault,null,.5f,1.1f);controls.Rumble(.45f,.45f,.18f);}
        }
        seenCount=count;
        if(Spectating) return;
        bool up=me.Alive;
        if(up!=seenUp) {
            seenUp=up;
            if(up) {riseAt=Now;audioBank.Play(Cue.Dive,null,.5f,1.15f);controls.Rumble(.25f,.25f,.1f);} else fallAt=Now;
        }
        bool low=up && me.tank<cfg.kits[me.kit].cost;
        if(low && !seenLow) lowAt=Now;
        seenLow=low;
        if(me.dry>drySeen+.02f) Refuse(ref dryAt);
        drySeen=me.dry;
        if(up && me.Diving && me.tank>=cfg.capacity && tankLast<cfg.capacity) fullAt=Now;
        tankLast=me.tank;
        bool spent=meterLast>=1 && me.meter<.5f;
        if(up && spent) Splash(HudRight-102,HudBottom-82,ColorOf(me.team));
        meterLast=me.meter;
        if(me.meter<1) landed=false;
        else if(!landed && (calm || Now-readyAt>=ReadyFlight)) {landed=true;landAt=Now;Splash(HudRight-102,HudBottom-82,Lime);}
        if(me.wounds!=woundsSeen) {
            woundsSeen=me.wounds;
            if(Now>hpHold-.05f) audioBank.Play(Cue.Blast,null,.35f,1.5f);
            hpHold=Now+.2f;
        }
        if(!up || me.hp>=hpShown) hpShown=me.hp;
        else if(Now>hpHold) hpShown=Mathf.MoveTowards(hpShown,me.hp,150*Time.unscaledDeltaTime);
        if(!up || !Playing || opened || phase!=Phase.Live) return;
        var pad=Gamepad.current;
        if(me.meter<1 && !spent && (forced?.special ?? Tapped(1,3,pad?.rightStickButton))) Refuse(ref refuseAt);
        if(me.tank<SubCost && me.subtime<=0 && !me.Diving && (forced?.sub ?? Tapped(0,2,pad?.rightShoulder))) Refuse(ref seedAt);
    }
    void Refuse(ref float at) {at=Now;audioBank.Play(Cue.Button,null,.7f,.62f);controls.Rumble(0,.3f,.05f);}
    readonly string[] keyName=new string[2];
    readonly ButtonControl[] keyOf=new ButtonControl[2];
    Keyboard keyBoard;
    bool Tapped(int slot,int binding,ButtonControl pad) {
        var board=Keyboard.current;
        if(board!=keyBoard) {keyBoard=board;keyName[0]=keyName[1]=null;}
        if(board!=null && keyName[slot]!=prefs.bindings[binding]) {keyName[slot]=prefs.bindings[binding];keyOf[slot]=board[keyName[slot]] as ButtonControl;}
        return board!=null && keyOf[slot]?.wasPressedThisFrame==true || pad?.wasPressedThisFrame==true;
    }

    // A shot that lands stamps a bold cross that shrinks into the reticle's own small one.
    void HitSpark() {
        float hit=Now-hitAt;
        if(hit>=.15f || Now-killAt<.5f) return;
        float snap=calm?0:1-OutCubic(hit/.15f),grow=1+.05f*streak,len=(11+15*snap)*grow,wide=3.4f+3.8f*snap,near=17-4*snap;
        var c=Color.Lerp(Paper,ColorOf(me.team),.25f*Mathf.Min(streak,3)/3);
        for(int i=0;i<4;i++) {
            float a=(i+.5f)*Mathf.PI*.5f,r=near+len*.5f,x=640+Mathf.Cos(a)*r,y=360+Mathf.Sin(a)*r,tilt=-a*Mathf.Rad2Deg;
            ui.Rect(x-len*.5f-2,y-wide*.5f-2,len+4,wide+4,Navy,tilt);
            ui.Rect(x-len*.5f,y-wide*.5f,len,wide,c,tilt);
        }
    }

    // An ink crown around the reticle points at whoever hit the player and follows the turn of the view.
    void HitFrom() {
        for(int i=threats.Count-1;i>=0;i--) {
            float age=Now-threats[i].at;
            if(age>1.1f) {threats.RemoveAt(i);continue;}
            var to=threats[i].from-me.Eye;
            float turn=Vector3.SignedAngle(me.Facing*Vector3.forward,new Vector3(to.x,0,to.z),Vector3.up),a=turn*Mathf.Deg2Rad;
            float land=calm?1:OutBack(age/.16f),s=Mathf.LerpUnclamped(1.3f,1,land),far=Mathf.LerpUnclamped(146,114.5f,land);
            var c=Color.Lerp(Paper,ColorOf(3-me.team),(age-.03f)/.07f);c.a=1-Mathf.Clamp01((age-.65f)/.45f);
            var mark=ui.Art("hit_arc",640+Mathf.Sin(a)*far-61.5f*s,360-Mathf.Cos(a)*far-32.7f*s,123*s,65.4f*s,c);
            if(mark) mark.rectTransform.localRotation=Quaternion.Euler(0,0,-turn);
        }
    }

    // Damage numbers, for the practice yard and the islands only.
    void Figures() {
        for(int i=figures.Count-1;i>=0;i--) {
            var f=figures[i];
            float age=Now-f.bump;
            if(age>.75f) {figures.RemoveAt(i);continue;}
            var v=cam.WorldToViewportPoint(f.at+Vector3.up*(.55f*OutCubic(age/.75f)));
            if(v.z<.4f) continue;
            float size=1+.5f*(1-OutCubic(age/.16f));
            bool heavy=f.amount>=90;
            var ink=heavy?Lime:Paper;ink.a=1-Mathf.Clamp01((age-.45f)/.3f);
            var word=ui.Title(Mathf.LerpUnclamped(ui.Left,ui.Right,v.x)-70,Mathf.LerpUnclamped(ui.Bottom,ui.Top,v.y)-24,140,48,Mathf.RoundToInt(f.amount).ToString(),heavy?32:25,ink,TextAnchor.MiddleCenter,3);
            Scale(new Vector3(size,size,1),word);
        }
    }

    // A full special shows up under the reticle, where the eye is, and flies to its place in the corner.
    void ReadyCue(float cx,float cy) {
        float age=Now-readyAt,go=Mathf.Clamp01((age-.2f)/(ReadyFlight-.2f));
        go*=go*(3-2*go);
        float size=Mathf.Lerp(118,146,go)*Mathf.LerpUnclamped(.35f,1,OutBack(age/.2f));
        float x=Mathf.Lerp(640,cx,go),y=Mathf.Lerp(486,cy,go)-46*Mathf.Sin(go*Mathf.PI);
        ui.Art("special_ready",x-size/2,y-size/2,size,size);
    }
}
