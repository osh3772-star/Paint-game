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
    Vector3 Pad(Pilot p)=>new Vector3(((p.id/2)-1.5f)*1.65f,.07f,(p.team==1?-1:1)*cfg.spawnZ);
    void Respawn(Pilot p) {
        p.root.gameObject.SetActive(true);
        p.Warp(Pad(p));
        p.dead=0;p.hp=100;p.tank=cfg.capacity;p.hurt=0;
        p.shield=cfg.shieldTime;
        p.yaw=p.team==1?0:180;p.pitch=14;
        p.killer=-1;p.firing=false;
        System.Array.Clear(p.recent,0,p.recent.Length);
        p.Show(1);
    }
    public void StartRound() {
        foreach(var p in crew) {p.root.gameObject.SetActive(false);Destroy(p.root.gameObject);}
        crew.Clear();field.Clear();
        for(int i=0;i<(soloTest?1:8);i++) {
            var p=AddPilot(i,1+i%2);
            Respawn(p);
            if(i==0) me=p;
        }
        Physics.SyncTransforms();
        shoulder.Follow(cam,me,1);
        phase=Phase.Countdown;remaining=cfg.countdown;
        noticeTime=0;
        audioBank.Play(Cue.Clock);
    }
    void Announce(string msg,float length=1.6f) {notice=msg;noticeTime=length;}
    void TickRound(float dt) {
        if(dt<=0) return;
        int prev=Mathf.CeilToInt(remaining);
        remaining-=dt;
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
            if(Keyboard.current?.enterKey.wasPressedThisFrame==true || Gamepad.current?.buttonSouth.wasPressedThisFrame==true)
                StartRound();
            return;
        }
        if(remaining<=0) {
            phase=Phase.End;remaining=1.6f;audioBank.Play(Cue.End);
            foreach(var p in crew) p.firing=false;
            return;
        }
        if(prev!=next) {
            if(next==60 || next==10) {Announce(next==60?"마지막 1분":"10초 남음");audioBank.Play(Cue.Alert);}
            if(next<=10) audioBank.Play(Cue.Clock);
        }
        foreach(var p in crew) {
            if(!p.Alive) {
                p.dead-=dt;
                if(p.dead<=0) Respawn(p);
                continue;
            }
            Orders o=p==me?forced??(debugPanel?default:controls.Sample()):Dummy(p);
            TickPilot(p,o,dt);
        }
    }
    Orders Dummy(Pilot p) {
        float t=cfg.duration-remaining;
        float sign=p.team==1?1:-1;
        Vector3 goal=new Vector3(Mathf.Sin(t*.46f+p.id*1.74f)*14,0,sign*(1+14*Mathf.Sin(.28f*t+p.id)));
        var toward=goal-p.Pos;toward.y=0;
        Vector3 dir=toward;
        float best=12;
        foreach(var target in crew) {
            if(target.team==p.team || !target.Alive || target.Hidden) continue;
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
        var previous=p.form;
        p.Move(o,field,cfg,dt);
        float side=p.team==1?1:-1;
        if(p.Pos.z*side>cfg.protectedZ) p.body.Move(Vector3.forward*(side*cfg.protectedZ-p.Pos.z));
        if(p.Pos.y<cfg.dropY) {Out(p,null);return;}
        if(previous!=p.form && p.form==Form.Flow) audioBank.Play(Cue.Dive,p.Pos);
        p.cooldown-=dt;p.hurt-=dt;p.shield-=dt;p.hit-=dt;p.flash-=dt;
        p.firing=o.shoot && !p.Diving && p.lockout<=0;
        if(!p.firing) p.tank=Mathf.Min(cfg.capacity,p.tank+dt*
            (p.form==Form.Flow || p.form==Form.Climb?cfg.refill:cfg.dryRefill));
        if(p.form==Form.Slowed) Hurt(p,null,dt*cfg.burn);
        else if(p.hurt<0) p.hp=Mathf.Min(100,p.hp+cfg.regeneration*dt);
        if(!p.Alive) return;
        if(p.firing && p.cooldown<=0) Spray(p);
        p.Show(dt);
    }
    void Hurt(Pilot target,Pilot source,float amount) {
        if(!target.Alive || target.shield>0 || target==me && invulnerable) return;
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
        p.dead=cfg.respawn;p.hp=0;p.downs++;p.killer=source?.id??-1;
        audioBank.Play(Cue.Out,p.Pos);
        if(source!=null) {
            source.outs++;
            foreach(var q in crew) if(q!=source && q.team==source.team && p.recent[q.id]>0 && p.recent[q.id]-remaining<6) q.assists++;
            if(source==me) Announce(p.name+"  OUT");
            if(Physics.Raycast(p.Eye,Vector3.down,out var ground,3,1)) source.points+=field.Splat(ground,source.team,1.7f);
        }
        p.root.gameObject.SetActive(false);
    }
}
