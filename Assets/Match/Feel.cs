using UnityEngine;
using System.Collections.Generic;

// Everything the local player feels: sound, motor, lens and reticle answers to an event.
// It compares counters that every peer already has, so the host, a client and a solo game feel
// the same. Nothing here changes the simulation or the line of aim.
public partial class Drift {
    Pilot felt;
    int feltHits,feltWounds,feltOuts,streak;
    bool feltAlive;
    float hitAt=-9,killAt=-9,woundAt=-9;
    readonly List<(Vector3 from,float at)> threats=new();
    struct Figure {
        public Pilot target;
        public Vector3 at;
        public float amount,born,bump;
    }
    readonly List<Figure> figures=new();

    readonly List<(Pilot who,int kind,float at)> calls=new();
    float castAt=-9;
    int feltBumps,feltBeats;
    // Somebody spent the gauge. Everyone hears it and reads who and what.
    void Herald(Feat f) {
        var p=f.owner;
        calls.RemoveAll(c=>c.who==p);calls.Add((p,(int)f.kind,Now));
        if(calls.Count>3) calls.RemoveAt(0);
        splashes?.Flourish(p);
        audioBank.Sing(Chirps.Cast,p.Pos,p==me?1:.7f);
        if(p!=me) {if(me!=null && p.team!=me.team) audioBank.Play(Cue.Alert,null,.35f,.8f);return;}
        castAt=Now;shoulder.Punch(-5.5f);shoulder.Shake(.4f);controls.Rumble(.7f,.6f,.28f);
    }

    void Recoil(Pilot p,float intensity) {
        // Weight per weapon: a buzz for the automatics, a thump for the heavy ones.
        var (heavy,light,time)=p.kit switch {
            0=>(0f,.16f,.04f),1=>(.12f,.1f,.07f),2=>(.6f*intensity,.45f*intensity,.13f),3=>(.42f,.2f,.12f),
            4=>(0f,.2f,.035f),5=>(.34f,.28f,.09f),6=>(0f,.13f,.03f),_=>(p.combo==2 || p.AlternateWeapon?.42f:.16f,.12f,.08f)};
        controls.Rumble(heavy,light,time);
        if(p.kit==2 && intensity>=1) shoulder.Punch(2.6f);
        if(p.kit==7 && p.combo==2 && !p.AlternateWeapon) shoulder.Shake(.3f);
    }

    void Feel() {
        controls.Calm();
        shoulder.strength=cfg.shake*prefs.shake*.1f;shoulder.give=cfg.frameGive*prefs.shake*.1f;
        if(me==null) return;
        foreach(var p in crew) {
            if(p.wounds==p.flinched) continue;
            bool struck=p.wounds>p.flinched;p.flinched=p.wounds;
            var by=FindPilot(p.foe);
            if(struck && by!=null) p.jolt=Vector3.ProjectOnPlane(p.Pos-by.Pos,Vector3.up).normalized;
        }
        if(felt!=me) {
            felt=me;feltHits=me.hits;feltWounds=me.wounds;feltOuts=me.outs;feltAlive=me.Alive;
            threats.Clear();figures.Clear();hitAt=killAt=woundAt=-9;
            return;
        }
        if(me.Casting(2) && me.castAge>=cfg.ults[2].wind) {shoulder.Shake(1.5f*Time.deltaTime);controls.Rumble(.4f,.3f,.05f);}
        if(me.Casting(6) && me.bumps!=feltBumps) {shoulder.Shake(.34f);controls.Rumble(.6f,.3f,.12f);}
        feltBumps=me.bumps;
        if(me.beats>feltBeats) audioBank.Play(Cue.Spray,null,.5f,Chirps.Shot(13,.9f+.16f*me.beats));
        feltBeats=me.beats;
        if(me.hits!=feltHits) {
            streak=Now-hitAt<.7f?Mathf.Min(streak+1,8):0;hitAt=Now;
            if(me.outs==feltOuts) audioBank.Play(Cue.Hit,null,.85f,1+.055f*streak);
            controls.Rumble(0,.24f,.05f);
        }
        if(me.outs>feltOuts) {
            killAt=Now;streak=0;
            audioBank.Play(Cue.Hit,null,1,.72f);audioBank.Play(Cue.Pickup,null,.75f,.94f);
            shoulder.Punch(-3.2f);shoulder.Shake(.24f);controls.Rumble(.5f,.55f,.17f);
        }
        if(me.wounds!=feltWounds) {
            woundAt=Now;
            audioBank.Play(Cue.Hit,null,1,.58f);
            controls.Rumble(.5f,.14f,.1f);
            shoulder.Shake(.27f);
            var foe=FindPilot(me.foe);
            if(foe!=null) {
                var from=foe.Eye;
                float side=Vector3.Dot(me.Facing*Vector3.right,(from-me.Eye).normalized);
                shoulder.Tilt(side>0?1.7f:-1.7f);
                int known=threats.FindIndex(t=>(t.from-from).sqrMagnitude<4);
                if(known>=0) threats[known]=(from,Now);
                else {if(threats.Count>3) threats.RemoveAt(0);threats.Add((from,Now));}
            }
        }
        if(feltAlive && !me.Alive) controls.Rumble(.9f,.6f,.32f);
        feltHits=me.hits;feltWounds=me.wounds;feltOuts=me.outs;feltAlive=me.Alive;
    }

    // Damage figures are for places without opponents to spy on: the practice yard and the islands.
    void Tally(Pilot target,float amount) {
        for(int i=0;i<figures.Count;i++) {
            var f=figures[i];
            if(f.target!=target || Now-f.bump>.32f) continue;
            f.amount+=amount;f.bump=Now;figures[i]=f;return;
        }
        if(figures.Count>10) figures.RemoveAt(0);
        figures.Add(new Figure{target=target,at=target.Eye+Vector3.up*.55f,amount=amount,born=Now,bump=Now});
    }


    float gap=14,lockOn;
    void Reticle() {
        var kit=cfg.kits[me.kit];
        float hit=Now-hitAt,kill=Now-killAt;
        bool struck=hit<.13f;
        // Is somebody in the line of fire, close enough to be hurt?
        bool aimed=false;
        float reach=kit.kind==1?kit.range+.8f:kit.kind==2?kit.range*Mathf.Max(.42f,me.charge):kit.range;
        float far=reach;
        if(!me.Diving && kit.kind!=3) {
            var goal=Shoulder.Target(me,reach);
            var line=goal-me.Eye;
            far=Mathf.Clamp(line.magnitude,3,reach);
            int n=Physics.SphereCastNonAlloc(me.Eye,.24f,line.normalized,strikes,line.magnitude,1<<8);
            for(int i=0;i<n && !aimed;i++) foreach(var q in crew)
                if(q.body==strikes[i].collider && Enemy(me,q)) {aimed=!q.Hidden;break;}
        }
        lockOn=Mathf.MoveTowards(lockOn,aimed?1:0,Time.unscaledDeltaTime*9);
        // The gap is the cone of the next shot at the distance of the target, in screen units.
        float boom=Vector3.Distance(cam.transform.position,me.Eye);
        float cone=Mathf.Tan(Cone(me)*Mathf.Deg2Rad)*far/(far+boom);
        float goalGap=Mathf.Clamp(360/Mathf.Tan(cam.fieldOfView*.5f*Mathf.Deg2Rad)*cone,8,70)+(struck?5:0);
        gap=Mathf.Lerp(gap,goalGap,1-Mathf.Exp(-22*Time.unscaledDeltaTime));
        var ink=struck?Lime:Color.Lerp(Paper,ColorOf(3-me.team),lockOn);
        float len=9+3*lockOn;
        for(int i=0;i<4;i++) {
            float a=i*Mathf.PI*.5f;
            float r=gap+len*.5f,x=640+Mathf.Cos(a)*r,y=360+Mathf.Sin(a)*r,tilt=-a*Mathf.Rad2Deg;
            ui.Rect(x-len*.5f-1.6f,y-3,len+3.2f,6,Navy,tilt);
            ui.Rect(x-len*.5f,y-1.5f,len,3,ink,tilt);
        }
        ui.Circle(640,360,4,Navy);ui.Circle(640,360,2.5f,ink);
        // Hit: four strokes on the diagonals. Out: the same cross, large, that slams shut.
        float mark=kill<.5f?kill:hit;
        bool big=kill<.5f;
        if(mark<(big?.5f:.2f)) {
            float open=big?Mathf.LerpUnclamped(46,20,OutBack(kill/.2f)):Mathf.Lerp(17,24,hit/.2f);
            float size=big?26:12,wide=big?7:3.6f,fade=1-Mathf.Clamp01((mark-(big?.32f:.1f))/(big?.18f:.1f));
            var c=big?Lime:Paper;c.a=fade;
            var edge=Navy;edge.a=fade;
            for(int i=0;i<4;i++) {
                float a=(i+.5f)*Mathf.PI*.5f,r=open+size*.5f,x=640+Mathf.Cos(a)*r,y=360+Mathf.Sin(a)*r,tilt=-a*Mathf.Rad2Deg;
                ui.Rect(x-size*.5f-2,y-wide*.5f-2,size+4,wide+4,edge,tilt);
                ui.Rect(x-size*.5f,y-wide*.5f,size,wide,c,tilt);
            }
        }
        // Charge: a ring that closes around the reticle, with the three steps marked.
        if(me.charge>0) {
            const int ticks=28;
            bool full=me.charge>=1;
            float ring=34+(full?2*Mathf.Sin(Now*26):0);
            for(int i=0;i<ticks;i++) {
                float at=(i+.5f)/ticks,a=at*2*Mathf.PI-Mathf.PI*.5f;
                bool step=kit.kind==2 && (Mathf.Abs(at-Steps[0])<.5f/ticks || Mathf.Abs(at-Steps[1])<.5f/ticks);
                bool lit=me.charge>=at;
                float w=step?11:7,x=640+Mathf.Cos(a)*ring,y=360+Mathf.Sin(a)*ring;
                ui.Rect(x-w*.5f-1,y-2.6f,w+2,5.2f,Navy,-a*Mathf.Rad2Deg);
                if(lit || step) ui.Rect(x-w*.5f,y-1.6f,w,3.2f,lit?full?Lime:Color.Lerp(ColorOf(me.team),Paper,.25f):Slate,-a*Mathf.Rad2Deg);
            }
        }
    }
}
