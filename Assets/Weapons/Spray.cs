using UnityEngine;
using System.Collections.Generic;

public partial class Drift {
    struct Bloom {
        public Pilot owner;
        public float radius,power,delay;
        public Vector3 center,dir;
        // hops: skips still to come. echo: leaves a bubble that pops again.
        public int hops;
        public bool echo;
    }
    // How a queued splash is shown: a thrown arc, a drop from the sky, a bubble that swells in place,
    // one skip of a bouncing bomb, a rocket coming down.
    const byte Thrown=0,Falling=1,Swelling=2,Skipping=3,Rocket=4;
    readonly List<Bloom> blooms=new();
    readonly RaycastHit[] strikes=new RaycastHit[16];
    // Weapons run on the host for everyone, and on each client for its own player so that a shot
    // answers the trigger at once. Only the authority paints, hurts or queues a blast.
    bool Authority=>!Online || Host;
    int Mark(RaycastHit hit,int team,float radius,Vector3 along=default,float wait=0)=>
        Authority?field.Splat(hit,team,radius,along,wait):0;

    // Charge steps of the Prism Pen. Bots and the HUD read the same marks.
    public static readonly float[] Steps={.18f,.55f,.98f};
    static int Tier(float charge)=>charge>=Steps[2]?3:charge>=Steps[1]?2:charge>=Steps[0]?1:0;
    static float Share(int tier)=>tier switch {1=>.4f,2=>.65f,_=>1};
    static bool Bow(Pilot p)=>p.kit==5 && !p.AlternateWeapon;
    static bool Parasol(Pilot p)=>p.kit==5 && p.AlternateWeapon;
    int SubKind(Pilot p)=>cfg.SubOf(p);
    float SubCost=>Sub(me).cost;
    Skill Sub(Pilot p)=>cfg.subs[SubKind(p)];
    Skill Ult(Pilot p)=>cfg.ults[cfg.kits[p.kit].ult];
    Perk Trick(Pilot p) {
        var kit=cfg.kits[p.kit];
        return p.AlternateWeapon && !string.IsNullOrEmpty(kit.altPerk?.title)?kit.altPerk:kit.perk;
    }

    void Tools(Pilot p,Orders input,float dt) {
        var kit=cfg.kits[p.kit];
        int tool=p.kit+(p.AlternateWeapon?cfg.kits.Length:0);
        if(p.activeTool!=tool) {
            p.activeTool=tool;p.held=false;p.rounds=0;p.charge=0;p.bloom=0;p.combo=0;p.beats=0;p.rush=0;p.guard=1;p.mend=0;
        }
        if(p.castLeft>0) {p.castAge+=dt;p.castLeft-=dt;}
        Perks(p,dt);
        p.cooldown-=dt;p.signalTime-=dt;p.subtime-=dt;p.dry-=dt;
        p.firing=input.shoot && !p.Diving && p.lockout<=0 && !p.Casting(2) && !p.Casting(6);
        if(input.ping>0 && p.signalTime<1) {p.signal=input.ping;p.signalTime=2;}
        if(p.Diving) {
            p.rounds=0;
            if(p.kit==2 && p.charge>=1 && p.stored<Trick(p).time) p.stored+=dt;else p.charge=0;
        } else p.stored=0;
        var sub=Sub(p);
        if(input.sub && !p.Diving && p.subtime<=0 && p.tank>=sub.cost && !p.Casting(2) && !p.Casting(6)) {
            if(p!=me || !infinite) p.tank-=sub.cost;
            p.subtime=1;p.rest=cfg.seedRest;
            Throw(p,SubKind(p),sub);
        }
        if(input.special && p.meter>=1 && p.castLeft<=0 && p.flight<=0) Unleash(p);
        Refill(p,dt);
        if(p.cooldown<-.05f) p.bloom=Mathf.MoveTowards(p.bloom,0,kit.recover*dt);
        bool bow=Bow(p);
        if(kit.kind==2 || kit.kind==4 || bow) {
            float need=kit.cost*(kit.kind==4?1:Share(1));
            if(p.firing && p.cooldown<=0 && p.rounds==0) {
                if(p.tank>=need) {
                    // A thin tank only draws as far as it can pay for.
                    float top=p.tank>=kit.cost?1:bow?.24f:p.tank>=kit.cost*Share(2)?Steps[2]-.01f:Steps[1]-.01f;
                    int step=Tier(p.charge);
                    p.charge=Mathf.Min(top,p.charge+dt/kit.wind);
                    if(p==me && Tier(p.charge)>step) ChargeCue(Tier(p.charge));
                } else Dry(p);
            }
            if(!input.shoot && !p.Diving && p.lockout<=0 && p.charge>0) {
                if(bow) Spray(p,Mathf.Lerp(.5f,1,p.charge),p.charge<.25f?.4f:1);
                else if(p.charge>=Steps[0]) {
                    if(kit.kind==2) {
                        int step=Tier(p.charge);
                        Spray(p,step==3?1:step==2?.7f:.42f,Share(step));
                    } else p.volley=p.rounds=Mathf.CeilToInt(p.charge*kit.volley);
                }
                p.charge=0;
            }
            if(p.rounds>0 && p.cooldown<=0) {Spray(p);p.rounds--;}
        } else if(p.firing && p.cooldown<=0) Spray(p);
        p.held=p.firing;
    }
    // Ink comes back after a short breath, faster the longer the swimmer soaks.
    void Refill(Pilot p,float dt) {
        bool under=p.form==Form.Flow || p.form==Form.Climb;
        if(p.firing || p.rounds>0) {p.soak=0;return;}
        p.rest-=dt;
        p.soak=under?Mathf.Min(1,p.soak+dt/Mathf.Max(.01f,cfg.soakTime)):0;
        if(p.rest>0) return;
        float before=p.tank;
        p.tank=Mathf.Min(cfg.capacity,p.tank+dt*(under?Mathf.Lerp(cfg.refillStart,cfg.refill,p.soak):cfg.dryRefill));
        if(p!=me || !under || before>=cfg.capacity) return;
        int quarter=(int)(4*p.tank/cfg.capacity);
        if(p.tank>=cfg.capacity) audioBank.Play(Cue.Ready,null,.4f,1.12f);
        else if(quarter>(int)(4*before/cfg.capacity)) audioBank.Play(Cue.Plop,null,.35f,.75f+.15f*quarter);
    }
    void Dry(Pilot p) {
        if(p!=me || p.dry>0) return;
        p.dry=.28f;audioBank.Play(Cue.Step,p.Pos,.5f,1.9f);
        splashes?.Dribble(p);
    }
    void ChargeCue(int step) {
        if(step==3) {audioBank.Play(Cue.Ready,null,.5f,1.2f);controls.Rumble(.12f,.34f,.09f);}
        else audioBank.Play(Cue.Button,null,.8f,step==2?1.35f:1.1f);
    }

    // The same small spread on the host and on the shooter's own screen.
    static Vector2 Scatter(int id,int shot) {
        uint h=unchecked((uint)(id*7919+shot+17)*2654435761u);
        h^=h>>15;h=unchecked(h*2246822519u);h^=h>>13;
        float turn=(h&0xffff)*(2*Mathf.PI/65536),far=Mathf.Sqrt((h>>16)/65536f);
        return new Vector2(Mathf.Cos(turn),Mathf.Sin(turn))*far;
    }
    // Half angle of the current shot, in degrees. The reticle is drawn from the same number.
    float Cone(Pilot p) {
        var kit=cfg.kits[p.kit];
        float open=p.kit==4?p.rounds/(float)Mathf.Max(1,kit.volley):p.bloom;
        return Mathf.Lerp(kit.tight,kit.spread,open)*(p.grounded?1:cfg.airSpread)*(1-.09f*p.beats)*(p.kit==6 && p.steady>0?kit.perk.gain:1);
    }
    static float Fade(Kit kit,float distance,float reach)=>
        kit.fade<=0?1:Mathf.Lerp(1,kit.fade,Mathf.InverseLerp(kit.full,reach,distance));

    // Pitch and loudness that tell the weapons apart by ear.
    (float pitch,float gain) Voice(Pilot p)=>p.kit switch {
        0=>(Chirps.Shot(p.AlternateWeapon?0:11),p.AlternateWeapon?.9f:1),
        1=>p.shot>0 && p.held?(Chirps.Shot(2),.5f):(Chirps.Shot(1),1),
        2=>(Chirps.Shot(3),1.05f),
        3=>(Chirps.Shot(4),1),
        4=>(Chirps.Shot(5,(p.shot%3) switch {0=>.86f,1=>1.16f,_=>1}),.8f),
        5=>(Chirps.Shot(p.AlternateWeapon?7:6),1),
        6=>(Chirps.Shot(8,(p.shot&1)==0?1.12f:.94f),.85f),
        _=>p.AlternateWeapon?(Chirps.Shot(10),1):(Chirps.Shot(9,p.combo==2?.76f:p.combo==1?1.1f:1),1)
    };
    void Spray(Pilot p,float intensity=1,float share=1) {
        var kit=cfg.kits[p.kit];
        if(p.tank<kit.cost*share) {Dry(p);return;}
        float period=p.AlternateWeapon && kit.altPeriod>0?kit.altPeriod:kit.period;
        bool brush=p.kit==7 && !p.AlternateWeapon;
        if(brush) {
            // Two flicks and a wide slam. A pause starts over.
            p.combo=p.cooldown<-.3f?0:(p.combo+1)%3;
            if(p.combo==2) period*=1.53f;
        } else if(p.kit==6) period*=(p.shot&1)==0?kit.quick:2-kit.quick;
        else if(p.kit==4) period*=p.rounds%3==1?3-2*kit.quick:kit.quick;
        if(p.beats>0) period*=1-kit.perk.gain*p.beats;
        bool dance=p.Casting(7);
        if(dance) period*=cfg.ults[7].rate;
        // Carry the unused part of a frame over, so the rate does not depend on frame time.
        p.cooldown=(p.cooldown>-.034f?p.cooldown:0)+period;
        if(!(p==me && infinite) && !dance) p.tank-=kit.cost*share;
        if(dance) Crescent(p);
        p.rest=Mathf.Max(p.rest,kit.rest);
        p.shot++;p.tip=p.Pos+p.Facing*new Vector3(.2f,.52f,1.3f);
        var voice=Voice(p);
        audioBank.Play(Cue.Spray,p.Pos,(p==me?.9f:.46f)*voice.gain,voice.pitch);
        if(p.kit==2 && intensity>=1) audioBank.Play(Cue.Blast,p.Pos,p==me?.25f:.13f,1.5f);
        if(p==me) Recoil(p,intensity);
        if(p.kit==1 || p.kit==7) Sweep(p,kit);
        else if(p.kit==3) {
            for(int i=-1;i<=1;i++)
                Toss(p,kit.range*(i==0?1:.84f),kit.radius,kit.power*(i==0?1:.4f),i==0?.56f:.47f,i*kit.fan,true);
        } else {
            bool canopy=p.kit==5 && p.AlternateWeapon;
            float reach=canopy?kit.altRange:kit.range*intensity;
            Vector3 origin=p.Eye;
            if(p.kit==6) {
                var muzzle=origin+p.Facing*Vector3.right*((p.shot&1)==0?-.23f:.23f);
                if(!Physics.Linecast(origin,muzzle,1)) origin=muzzle;
            }
            var toward=Shoulder.Target(p,reach)-origin;
            var aim=toward.sqrMagnitude>.0001f?Quaternion.LookRotation(toward):p.Aim;
            if(p.kit==5) {
                bool full=!canopy && intensity>=.99f;
                int side=canopy?2:share<1?0:1;
                float step=canopy?8:Mathf.Lerp(kit.fan,1.25f,Mathf.InverseLerp(.5f,1,intensity));
                for(int i=-side;i<=side;i++) {
                    var dir=aim*Quaternion.Euler(0,i*step,0)*Vector3.forward;
                    var end=Trace(p,origin,dir,reach,kit.radius,kit.power*(canopy?.22f:full?.36f:.44f*intensity),canopy);
                    if(i==0) p.tip=end;
                    // A full draw leaves a bubble at each arrow head.
                    if(full) Queue(p,end,kit.perk.reach,kit.perk.limit,kit.perk.time,Swelling);
                }
            } else {
                // The second pistol answers the first on the other side of the aim point.
                Vector2 spread=p.kit==6 && (p.shot&1)==0?Scatter(p.id,p.shot-1)*-.6f:Scatter(p.id,p.shot);
                spread*=Cone(p);
                p.bloom=Mathf.Min(1,p.bloom+kit.bloomUp);
                var dir=aim*Quaternion.Euler(spread.x,spread.y,0)*Vector3.forward;
                float swell=p.kit==4 && p.volley>6?1-p.rounds/(float)p.volley:0;
                p.tip=Trace(p,origin,dir,reach,kit.radius*(1+(p.kit==4?kit.perk.limit*swell:0)),kit.power*intensity*(1+(p.kit==4?kit.perk.gain*swell:0)),true,p.kit==2 && intensity>=1);
            }
        }
        FloorSplash(p,p.Pos,.49f);
    }
    void Sweep(Pilot p,Kit kit) {
        bool roller=p.kit==1,rolling=roller && p.held,sword=!roller && p.AlternateWeapon,slam=!roller && !sword && p.combo==2;
        float length=(rolling?.9f:sword?kit.altRange:kit.range)*(slam?1.29f:1);
        float fan=rolling?0:sword?6:slam?14:kit.fan;
        if(roller && !rolling) p.cooldown=kit.altPeriod;
        int count=rolling || sword?1:2;
        var ahead=p.Facing*Vector3.forward;
        var right=p.Facing*Vector3.right;
        float radius=kit.radius*(rolling?.83f+.2f*p.rush:sword?.72f:slam?1.14f:.91f);
        if(sword) Lunge(p,ahead);
        for(int i=-count;i<=count;i++) {
            float lane=(float)i/count;
            var dir=Quaternion.AngleAxis(lane*fan,Vector3.up)*ahead;
            var end=p.Eye+dir*length+right*(rolling?lane*.95f:0);
            var along=rolling?default:dir;
            float air(float d)=>rolling || kit.flight<=0?0:d/kit.flight;
            if(Physics.Linecast(p.Eye,end,out var wall,1)) {
                p.points+=Mark(wall,p.team,radius,along,air(wall.distance));
                end=wall.point+wall.normal*.04f;
            }
            float span=Vector3.Distance(p.Eye,end);
            int steps=Mathf.Max(1,Mathf.CeilToInt(span/(radius*1.5f)));
            for(int j=1;j<steps;j++) FloorSplash(p,Vector3.Lerp(p.Eye,end,(float)j/steps),radius,along,air(span*j/steps));
            if(Physics.Raycast(end,Vector3.down,out var floor,3.5f,1)) {
                p.points+=Mark(floor,p.team,radius,along,air(span));
                end=floor.point;
            }
            if(i==0) p.tip=end;
        }
        if(slam) ThirdBeat(p,ahead,length,radius);
        // A roller hits with its speed, so standing still with it is no trap.
        float rush=Mathf.InverseLerp(1.5f,6,new Vector2(p.velocity.x,p.velocity.z).magnitude);
        float power=kit.power*(rolling?Mathf.Lerp(.25f,.8f,rush):sword?1.85f:slam && kit.finish>0?kit.finish:1);
        foreach(var q in crew) {
            if(!Enemy(p,q)) continue;
            var delta=q.Eye-p.Eye;
            float forward=Vector3.Dot(delta,ahead);
            float width=rolling?1.43f:.5f+forward*Mathf.Tan(fan*Mathf.Deg2Rad);
            if(forward<0 || delta.sqrMagnitude>(length+.65f)*(length+.65f) || Mathf.Abs(delta.y)>1.65f ||
               Mathf.Abs(Vector3.Dot(delta,right))>width || Physics.Linecast(p.Eye,q.Eye,1)) continue;
            Hurt(q,p,power);
        }
    }
    static bool Enemy(Pilot p,Pilot q)=>q.Alive && !q.left && q.flight<=0 && q.team!=p.team;
    Vector3 Trace(Pilot p,Vector3 origin,Vector3 dir,float reach,float radius,float power,bool fades=false,bool pierce=false) {
        var kit=cfg.kits[p.kit];
        float full=reach;
        bool surface=Physics.Raycast(origin,dir,out var hit,reach,1);
        if(surface) reach=hit.distance;
        // A conch fort of the other team swallows the shot.
        float open=Ward(p,origin,dir,reach,power);
        bool warded=open<reach;reach=open;
        Pilot target=null,behind=null;
        float near=reach,next=reach;
        int n=Physics.SphereCastNonAlloc(origin,.14f,dir,strikes,reach,1<<8);
        for(int i=0;i<n;i++) {
            float d=strikes[i].distance;
            if(d>=next) continue;
            foreach(var q in crew) if(q.body==strikes[i].collider && Enemy(p,q)) {
                if(d<near) {behind=target;next=near;target=q;near=d;}
                else {behind=q;next=d;}
                break;
            }
        }
        // A full Prism line goes through the first swimmer and keeps some force for the next.
        if(target!=null && !pierce) reach=near;
        Vector3 end=origin+dir*reach;
        float air(float d)=>kit.flight>0?d/kit.flight:0;
        if(p.kit==2) for(float d=.7f;d<reach;d+=1.12f) FloorSplash(p,origin+dir*d,radius*.78f,dir,air(d));
        // Short streams shed ink between the muzzle and the impact. Stagger
        // droplets across shots to avoid painting a solid charger line.
        if((p.kit==0 || p.kit==6 || p.kit==4) && reach>1.1f) {
            float spacing=p.kit==0?2.45f:3.1f;
            float offset=.67f+Mathf.Repeat(p.shot*.618034f,1)*spacing;
            for(float d=offset;d<reach-.3f;d+=spacing)
                FloorSplash(p,origin+dir*d,radius*(p.kit==0?.7f:.59f),dir,air(d)+.05f);
        }
        if(target!=null) Hurt(target,p,power*(fades?Fade(kit,near,full):1));
        if(pierce && behind!=null) Hurt(behind,p,power*.6f);
        bool stopped=target!=null && !pierce || warded;
        if(!stopped && surface) {
            p.points+=Mark(hit,p.team,radius,dir,air(reach));
            audioBank.Play(Cue.Plop,hit.point,.57f);
        }
        if(!stopped && !surface) FloorSplash(p,end,radius,dir,air(reach)+.06f);
        return end;
    }
    Vector3 Focus(Pilot p,float reach) {
        Vector3 start=p.Eye,dir=p.Aim*Vector3.forward;
        if(Physics.Raycast(start,dir,out var hit,reach,1)) return hit.point;
        return start+dir*reach;
    }
    void FloorSplash(Pilot p,Vector3 point,float radius,Vector3 along=default,float wait=0) {
        if(Physics.Raycast(point+Vector3.up*.39f,Vector3.down,out var hit,3.5f,1))
            p.points+=Mark(hit,p.team,radius,along,wait);
    }
    // Where a lob comes down, and the surface it meets there.
    Vector3 Lob(Pilot p,float reach,float yaw,ref float duration,out Vector3 normal) {
        normal=Vector3.up;
        float scale=Mathf.Clamp(1-(p.pitch-7)*.016f,.2f,1);
        Vector3 start=p.Eye,prev=start;
        Vector3 finish=p.Pos+p.Facing*Quaternion.Euler(0,yaw,0)*Vector3.forward*(reach*scale);
        if(Physics.Raycast(finish+Vector3.up*6,Vector3.down,out var floor,9,1)) finish=floor.point;
        for(int i=1;i<=16;i++) {
            float t=i/16f;
            Vector3 pt=Vector3.Lerp(start,finish,t)+Vector3.up*(12*t*(1-t));
            if(Physics.Linecast(prev,pt,out var hit,1)) {
                finish=hit.point+hit.normal*.05f;duration*=t;normal=hit.normal;break;
            }
            prev=pt;
        }
        return finish;
    }
    void Toss(Pilot p,float reach,float radius,float power,float duration,float yaw=0,bool bucket=false,int hops=0) {
        var finish=Lob(p,reach,yaw,ref duration,out _);
        if(bucket && yaw==0) p.tip=finish;
        Queue(p,finish,radius,power,duration,Thrown,bucket,hops,p.Facing*Quaternion.Euler(0,yaw,0)*Vector3.forward);
    }
    void Queue(Pilot p,Vector3 point,float radius,float power,float delay,byte mode,bool echo=false,int hops=0,Vector3 dir=default) {
        if(!Authority) return;
        blooms.Add(new Bloom{owner=p,center=point,radius=radius,power=power,delay=delay,echo=echo,hops=hops,dir=dir});
        BloomView(p,point,delay,mode,radius);
        if(Host) link.Write(Op.Bloom,w=>{w.Write((byte)p.id);Vec(w,point);w.Write(delay);w.Write(mode);w.Write(radius);});
    }
    void Resolve(float dt) {
        for(int i=blooms.Count-1;i>=0;i--) {
            var b=blooms[i];b.delay-=dt;
            if(b.delay>0) {blooms[i]=b;continue;}
            blooms.RemoveAt(i);
            if(b.owner.left) continue;
            Blast(b.owner,b.center,b.radius,b.power);
            if(b.echo) {var perk=cfg.kits[3].perk;Queue(b.owner,b.center,b.radius*perk.gain,perk.limit,perk.time,Swelling);}
            if(b.hops>0) Hop(b.owner,b.center,b.dir,b.hops);
        }
        Feats(dt);
        foreach(var p in crew) {
            float last=p.meter;
            p.meter=p==me && practice?Mathf.Min(1,p.meter+dt*.4f):p.castLeft>0?p.meter:Mathf.Clamp01(p.meter+(p.points-p.previousPoints)/Ult(p).cells);
            p.previousPoints=p.points;
            if(p==me && last<1 && p.meter==1) audioBank.Play(Cue.Ready);
        }
    }
    // Sound and shake of a blast come from its picture, which every peer has.
    void Burst(Vector3 point,float extent) {
        audioBank.Play(Cue.Blast,point,Mathf.Clamp01(.35f+.22f*extent),extent<1.5f?1.35f:extent<2.2f?1.12f:1);
        if(me==null || !me.Alive) return;
        float near=1-Mathf.Clamp01((point-me.Pos).magnitude/(extent*3.2f));
        if(near<=0) return;
        shoulder.Shake(near*Mathf.Clamp01(extent*.2f)*cfg.shake);
        controls.Rumble(.5f*near,.2f*near,.16f);
    }
    readonly List<Marker>[] markers={new(),new(),new(),new()};
    int markerColor=-1;
    Marker NewMarker(int index) {
        var obj=new GameObject("Ink flight");
        obj.transform.SetParent(court.root.transform,false);
        obj.SetActive(false);
        var marker=obj.AddComponent<Marker>();
        marker.landed=Burst;
        markers[index].Add(marker);
        return marker;
    }
    void TidyMarkers(bool fill=false) {
        if(splashes==null) return;
        for(int key=0;key<4;key++) {
            var pool=markers[key];
            foreach(var marker in pool) {
                marker.gameObject.SetActive(false);
                if(markerColor!=accent) Destroy(marker.gameObject);
            }
            if(markerColor!=accent) pool.Clear();
            if(fill) while(pool.Count<(key>=2?cfg.ults[0].count*4:4)) NewMarker(key);
        }
        markerColor=accent;
    }
    void BloomView(Pilot p,Vector3 point,float delay,byte mode,float radius) {
        if(splashes==null) return;
        int key=p.team-1+(mode is Falling or Rocket?2:0);
        var group=markers[key];
        Marker marker=null;
        for(int i=0;i<group.Count;i++) if(!group[i].gameObject.activeSelf) {marker=group[i];break;}
        if(!marker && group.Count<48) marker=NewMarker(key);
        var from=mode==Falling?point+Vector3.up*10:mode==Rocket?point+new Vector3(Mathf.Sin(point.x*7)*3,15,Mathf.Cos(point.z*7)*3):
            mode==Swelling?point:mode==Skipping?p.skipped:p.Eye;
        if(mode is Thrown or Skipping) p.skipped=point;
        bool bucket=mode==Thrown && p.kit==3 && Mathf.Approximately(radius,cfg.kits[3].radius);
        if(mode==Thrown && !bucket) Tossed(p);
        if(mode==Skipping) audioBank.Sing(Chirps.Boing,p.skipped,.7f);
        marker?.Begin(from,point,delay,mode,radius,mode==Skipping?1:mode is Falling or Rocket?0:SubKind(p),splashes,p.team,
            mode is Swelling or Falling or Rocket || bucket);
    }
}
