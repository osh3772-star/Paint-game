using UnityEngine;
using UnityEngine.InputSystem;
public enum Phase : byte { Countdown, Live, End, Score }
public partial class Drift {
    public Phase phase;
    public float remaining;
    public bool soloTest;
    public Chirps audioBank;
    string notice;
    float noticeTime;
    Vector3 Pad(Pilot p) {
        int lane=0;
        foreach(var s in crew) if(s.team==p.team && s.id<p.id) lane++;
        return new Vector3((lane-1.5f)*1.65f,.07f,(p.team==1?-1:1)*cfg.spawnZ);
    }
    void Respawn(Pilot p) {
        p.root.gameObject.SetActive(true);
        p.Warp(practice && p.id>0?new Vector3((p.id-2)*3,.1f,-14):Pad(p));
        p.lastPoint=p.Pos;p.lastMove=Time.realtimeSinceStartup;
        p.dead=0;p.hp=100;p.tank=cfg.capacity;p.hurt=0;
        p.shield=practice && p!=me?0:cfg.shieldTime;
        p.cooldown=0;p.lockout=0;p.correct=false;p.yaw=p.team==1?0:180;p.pitch=14;
        p.killer=-1;p.firing=false;
        System.Array.Clear(p.recent,0,p.recent.Length);
        p.Show(1);p.art?.Spawn();
    }
    public void StartRound() {
        recorded=false;
        if(court.island!=null || court.arena!=mapIndex) ChangeStage(null);
        foreach(var p in crew) {p.root.gameObject.SetActive(false);Destroy(p.root.gameObject);}
        if(fitting!=null) fitting.root.gameObject.SetActive(false);
        DropPodium();crew.Clear();field.Clear();me=null;finishing=false;dabs.Clear();sendIn=0;
        TidyMarkers(true);
        splashes?.Reset(field.a,field.b);
        ArrayClear();blooms.Clear();opened=false;
        field.onDab=Host?dabs.Add:null;
        for(int i=0;i<(soloTest?1:8);i++) {
            var s=link?.seats[i];
            if(Online && (s==null || s.team==0)) continue;
            var p=AddPilot(i,s?.team??(1+i%2));
            if(s!=null) {p.name=s.name;p.kit=Mathf.Clamp(s.kit,0,cfg.kits.Length-1);}
            if(i==(link?.local??0)) {me=p;p.name=nick;if(!Online) p.kit=prefs.kit;}
            Respawn(p);
            if(s?.left==true) {p.left=true;p.root.gameObject.SetActive(false);}
        }
        me??=crew[0];
        if(practice) {
            for(int i=1;i<=3;i++) {
                var dummy=AddPilot(i,2);dummy.name="T"+i;Respawn(dummy);dummy.shield=0;
            }
        }
        Physics.SyncTransforms();
        shoulder.Follow(cam,me,1);
        phase=Phase.Countdown;remaining=cfg.countdown;
        noticeTime=0;
        audioBank.Play(Cue.Clock);
    }
    void ArrayClear()=>System.Array.Clear(remote,0,remote.Length);
    void Announce(string msg,float length=1.6f) {notice=msg;noticeTime=length;}
    void TickRound(float dt) {
        if(dt<=0) return;
        int prev=Mathf.CeilToInt(remaining);
        if(!practice || phase==Phase.Countdown) remaining-=dt;
        int next=Mathf.CeilToInt(remaining);
        noticeTime-=dt;
        if(phase==Phase.Countdown) {
            if(prev!=next) audioBank.Play(Cue.Clock);
            if(remaining<=0) {
                phase=Phase.Live;remaining=cfg.duration;Announce("GO!",.7f);
            }
            return;
        }
        if(phase==Phase.End) {
            if(remaining<0) phase=Phase.Score;
            return;
        }
        if(phase==Phase.Score) {
            return;
        }
        if(remaining<=0) {
            phase=Phase.End;remaining=1.6f;audioBank.Play(Cue.End);
            foreach(var p in crew) p.firing=false;
            return;
        }
        if(prev!=next) {
            if(next==60 || next==10) {Announce(next==60?L("마지막 1분","Last minute"):L("10초 남음","10 seconds"));audioBank.Play(Cue.Alert);}
            if(next<=10) audioBank.Play(Cue.Clock);
        }
        foreach(var p in crew) {
            if(p.left) continue;
            if(!p.Alive) {
                p.dead-=dt;
                if(p.dead<=0) Respawn(p);
                continue;
            }
            if(practice && p!=me) {p.hurt-=dt;p.hit-=dt;p.flash-=dt;continue;}
            Orders o=lab?lab.Sample(p):p==me?Local():Online?(Time.realtimeSinceStartup-p.lastMove>.4f?default:remote[p.id]):Dummy(p);
            TickPilot(p,o,dt);
            remote[p.id]=new Orders{shoot=o.shoot};
        }
        Resolve(dt);
    }
    Orders Dummy(Pilot p) {
        float t=cfg.duration-remaining;
        float sign=p.team==1?1:-1;
        Vector3 goal=new Vector3(Mathf.Sin(t*.46f+p.id*1.74f)*14,0,sign*(1+14*Mathf.Sin(.28f*t+p.id)));
        var toward=goal-p.Pos;toward.y=0;
        Vector3 dir=toward;
        float best=12;
        foreach(var target in crew) {
            if(target.left || target.team==p.team || !target.Alive || target.Hidden) continue;
            Vector3 v=target.Eye-p.Eye;
            if(v.magnitude>=best || Physics.Linecast(p.Eye,target.Eye,1)) continue;
            best=v.magnitude;
            dir=v;
        }
        float yaw=Mathf.Atan2(dir.x,dir.z)*Mathf.Rad2Deg;
        p.yaw=Mathf.MoveTowardsAngle(p.yaw,yaw,260*Time.deltaTime);
        p.pitch=best<12?Mathf.Atan2(.8f-dir.y,best)*Mathf.Rad2Deg:17+11*Mathf.Sin(t*2+p.id);
        var walk=Quaternion.Inverse(p.Facing)*toward.normalized;
        bool dive=p.tank<12 || p.Diving && p.tank<78 && p.ground==p.team;
        return new Orders {move=new Vector2(walk.x,walk.z),jump=(t+p.id*.47f)%1.9f<.12f,shoot=!dive,dive=dive};
    }
    void TickPilot(Pilot p,Orders o,float dt) {
        Travel(p,o.travel);
        if(p.flight>0) {Fly(p,dt);return;}
        var previous=p.form;
        if(!Online || p==me) p.Move(o,field,cfg,dt);
        float side=p.team==1?1:-1;
        if(!AtSea && p.Pos.z*side>cfg.protectedZ) p.body.Move(Vector3.forward*(side*cfg.protectedZ-p.Pos.z));
        if(p.Pos.y<cfg.dropY) {Out(p,null);return;}
        if(previous!=p.form && p.form==Form.Flow) audioBank.Play(Cue.Dive,p.Pos);
        p.hurt-=dt;p.shield-=dt;p.hit-=dt;p.flash-=dt;
        if(p.form==Form.Slowed) Hurt(p,null,dt*cfg.burn);
        else if(p.hurt<0) p.hp=Mathf.Min(100,p.hp+cfg.regeneration*dt);
        if(!p.Alive) return;
        Tools(p,o,dt);
        p.Show(dt);
    }
    void Hurt(Pilot target,Pilot source,float amount) {
        if(!target.Alive || target.shield>0 || target==me && invulnerable) return;
        if(AtSea) {
            if(target==me && easy) amount*=.5f;
            if(target!=me && !EnemyVulnerable(target)) return;
        }
        target.hp-=amount;target.hurt=cfg.recovery;
        if(source!=null) {
            target.recent[source.id]=remaining;
            source.hit=.135f;
            target.flash=.21f;
            if(source==me || target==me) audioBank.Play(Cue.Hit);
        }
        if(target.hp<=0) Out(target,source);
    }
    void Out(Pilot p,Pilot source) {
        p.meter*=.58f;p.charge=0;p.rounds=0;p.held=false;
        p.dead=cfg.respawn;p.hp=0;p.downs++;p.killer=source?.id??-1;
        audioBank.Play(Cue.Out,p.Pos);
        if(source!=null) {
            source.outs++;
            foreach(var q in crew) if(q!=source && q.team==source.team && p.recent[q.id]>0 && p.recent[q.id]-remaining<6) q.assists++;
            if(source==me && !AtSea) Announce(p.name+"  OUT");
            if(Physics.Raycast(p.Eye,Vector3.down,out var ground,3,1)) source.points+=field.Splat(ground,source.team,1.7f);
        }
        p.root.gameObject.SetActive(false);
        if(AtSea) VoyageOut(p);
    }
}
