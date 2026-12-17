using UnityEngine;
using static UnityEngine.Vector3;
using Unit=Passage.Unit;

// A visible wind-up precedes every area attack. The target is fixed when the warning appears.
public partial class Drift {
    sealed class Watch {
        public Pilot p;
        public Unit type;
        public Vector3 nest;
        public float next,mend,stun;
        public int attacks;
        public VoyageSettings.PatrolStats profile;
    }
    sealed class Warning {
        public Watch source;
        public float left,span,radius;
        public Vector3 point;
        public Transform rim,inside;
    }
    void Guard(Unit type,Vector3 at) {
        var q=new Pilot(crew.Count,2,court.root.transform,ColorOf(2),cfg,0,false,true);
        crew.Add(q);
        var s=new Watch {p=q,nest=at,type=type,profile=seaCfg.units[(int)type]};
        bool boss=type==Unit.Carillon;
        q.name=type switch {Unit.Skater=>L("게 순찰차","Skater"),Unit.Puffer=>L("복어 포대","Puffer"),
            Unit.Ray=>L("수리 가오리","Repair ray"),_=>L("수호자 카리용","Carillon")};
        if(boss) guardian=s;
        if(splashes!=null) q.art=new Machine(q,type,ColorOf(2));
        sentries.Add(s);Revive(s,at);
    }
    void Revive(Watch w,Vector3 at) {
        var q=w.p;
        q.root.gameObject.SetActive(true);q.Warp(at+up*.06f);
        q.body.radius=w.type switch {Unit.Carillon=>1.48f,Unit.Puffer=>.59f,Unit.Ray=>.51f,_=>.49f};
        q.body.height=w.type switch {Unit.Carillon=>3.6f,Unit.Puffer=>1.54f,Unit.Ray=>1.16f,_=>1.1f};
        q.eyeHeight=w.type switch {Unit.Carillon=>1.86f,Unit.Puffer=>.95f,Unit.Ray=>1.46f,_=>.71f};
        q.body.center=up*(w.type==Unit.Ray?1.41f:q.body.height*.5f);
        q.yaw=180;q.pitch=6;q.hp=w.profile.hp;q.dead=0;q.firing=false;
        q.killer=-1;q.showingWarning=false;
        w.next=.9f+.21f*q.id;w.mend=1.8f;w.stun=0;w.nest=at;
        q.art?.Spawn();q.Show(.1f);
    }
    bool EnemyVulnerable(Pilot p)=>guardian==null || guardian.p!=p || activated>=2;
    void Patrol(Watch s,float dt) {
        var p=s.p;
        var k=s.profile;
        p.hurt-=dt;p.hit-=dt;p.flash-=dt;
        s.next-=dt;s.mend-=dt;s.stun-=dt;
        var offset=me.Eye-p.Eye;
        var planar=new Vector3(offset.x,0,offset.z);
        float dist=planar.magnitude;
        bool boss=s==guardian;
        bool canSee=me.Alive && (!me.Hidden || dist<3.1f) && dist<k.range && !Physics.Linecast(p.Eye,me.Eye,1);
        bool locked=!EnemyVulnerable(p);
        p.firing=false;
        bool frenzy=boss && p.hp<k.hp*.48f;
        if(s.stun>0 || !me.Alive || locked) {
            p.velocity=zero;p.showingWarning=false;s.next=Mathf.Max(.48f,s.next);
            p.Show(dt);return;
        }
        float goal=canSee?Mathf.Atan2(planar.x,planar.z)*Mathf.Rad2Deg:180+Mathf.Sin(elapsed*1.3f+p.id)*45;
        p.yaw=Mathf.MoveTowardsAngle(p.yaw,goal,(boss?123:199)*dt);
        if(s.type==Unit.Ray && s.mend<=0) {
            Watch ally=null;float low=.96f;
            foreach(var w in sentries) if(w!=s && w.p.Alive && EnemyVulnerable(w.p)) {
                float value=w.p.hp/w.profile.hp;
                if(value>=low || (w.p.Pos-p.Pos).sqrMagnitude>169 || Physics.Linecast(p.Eye,w.p.Eye,1)) continue;
                ally=w;low=value;
            }
            if(ally!=null) {
                ally.p.hp=Mathf.Min(ally.profile.hp,ally.p.hp+22);
                p.shot++;p.tip=ally.p.Eye;
                splashes?.Splash(ally.p.Eye,2,7,1.4f);s.mend=3.8f;
            }
        }
        if(k.speed>0) {
            var aim=s.nest+new Vector3(2.1f*Mathf.Sin(p.id+elapsed),0,1.67f*Mathf.Cos(elapsed+p.id));
            if(canSee && dist>3.2f && (p.Pos-s.nest).sqrMagnitude<55) aim=me.Pos;
            var v=aim-p.Pos;v.y=0;
            var step=ClampMagnitude(v,1)*k.speed;
            var probe=p.Pos+step.normalized*.81f+up*.4f;
            if(!Physics.Raycast(probe,down,out var under,1.25f,1) || under.normal.y<.66f || Physics.Raycast(p.Eye,step.normalized,1,1))
                step=zero;
            p.velocity=MoveTowards(p.velocity,step,11*dt);
            p.body.Move((p.velocity+down*(s.type==Unit.Ray?0:3))*dt);
            if(s.type==Unit.Ray && Physics.Raycast(p.Pos+up*.6f,down,out var floor,2,1))
                p.body.Move(up*Mathf.Clamp(floor.point.y+.02f-p.Pos.y,-dt*3,dt*3));
            if(p.Pos.y<cfg.dropY) {p.Warp(s.nest+up*.06f);Revive(s,s.nest);}
        }
        if(!canSee) s.next=Mathf.Max(.38f,s.next);
        if(canSee && s.next<=0) {
            p.firing=true;p.shot++;p.tip=me.Eye;
            var point=me.Pos+ClampMagnitude(me.velocity*.19f,1.1f);
            Telegraph(s,point,k.tell,k.radius);
            if(boss) {
                var transverse=Cross(up,planar.normalized)*3.4f;
                Telegraph(s,point+transverse,k.tell+.19f,k.radius);
                Telegraph(s,point-transverse,k.tell+.19f,k.radius);
                if(frenzy || s.attacks%2!=0) {
                    Telegraph(s,point+planar.normalized*3.4f,k.tell+.47f,k.radius);
                    Telegraph(s,point-planar.normalized*3.4f,k.tell+.47f,k.radius);
                }
                if(s.attacks%3==1) foreach(var w in sentries) if(w!=s && !w.p.Alive && w.type==Unit.Skater) {Revive(w,w.nest);break;}
            }
            s.attacks++;
            s.next=k.period*(frenzy?.8f:1);
            audioBank.Play(boss?Cue.BossWarn:Cue.Clock,point,.66f);
        }
        p.showingWarning=canSee && s.next<.32f;
        p.Show(dt);
    }
    void Telegraph(Watch s,Vector3 at,float delay,float r) {
        if(!Physics.Raycast(at+up*3,down,out var ground,6,1)) return;
        var v=new Warning{source=s,left=delay,span=delay,radius=r,point=ground.point};
        if(splashes!=null) {
            v.rim=IslandArt.Ring(court.root.transform,v.point,r,0xff293c,0,.16f);
            v.inside=IslandArt.Ring(court.root.transform,v.point,r,0xffce57,4,.23f);
            v.rim.rotation=v.inside.rotation=Quaternion.FromToRotation(up,ground.normal);
        }
        warnings.Add(v);
    }
    void WarningsTick(float dt) {
        for(int i=warnings.Count-1;i>=0;i--) {
            var w=warnings[i];
            w.left-=dt;
            if(w.inside) {w.inside.localScale=one*Mathf.Clamp(1-w.left/w.span,.1f,1);w.inside.Rotate(up*dt*126);}
            var p=w.source.p;
            if(w.left>0 && p.Alive) continue;
            if(w.rim) Destroy(w.rim.gameObject);
            if(w.inside) Destroy(w.inside.gameObject);
            warnings.RemoveAt(i);
            if(!p.Alive) continue;
            FloorSplash(p,w.point,w.radius);
            audioBank.Play(Cue.Blast,w.point,.9f);
            splashes?.Splash(w.point+up*.48f,2,12,3.4f);
            if(me.Alive && (me.Pos-w.point).sqrMagnitude<w.radius*w.radius && !Physics.Linecast(w.point+up*.6f,me.Eye,1))
                Hurt(me,p,w.source.profile.power);
        }
    }
    Watch NearestTarget(float range) {
        Watch nearest=null;float score=range*range;
        foreach(var s in sentries) {
            if(!s.p.Alive || !EnemyVulnerable(s.p)) continue;
            float d=(s.p.Eye-me.Eye).sqrMagnitude;
            if(d>=score || Physics.Linecast(me.Eye,s.p.Eye,1)) continue;
            nearest=s;score=d;
        }
        return nearest;
    }
    void TriggerGadget() {
        int g=logbook.gadget;
        int level=logbook.tuning[g];
        if(g==0) {
            var target=NearestTarget(seaCfg.gadgetRange);
            if(target==null) {Announce(L("사거리 안에 적이 없습니다","No target in range"),1);return;}
            Hurt(target.p,me,75+level*23);
            Queue(me,target.p.Pos,1.45f,21,.3f,true);
        } else if(g==1) {
            me.shield=Mathf.Max(me.shield,3.1f+level*.42f);
            me.hp=Mathf.Min(100,me.hp+41+level*13);
        } else {
            float extent=6.5f+.7f*level;
            FloorSplash(me,me.Pos,extent);
            foreach(var w in sentries) {
                var q=w.p;
                if(!q.Alive || !EnemyVulnerable(q) || (me.Pos-q.Pos).sqrMagnitude>extent*extent || Physics.Linecast(me.Eye,q.Eye,1)) continue;
                Hurt(q,me,82+level*17);w.stun=1.1f;
                if(q.Alive && w.profile.speed>0) {
                    var away=(q.Pos-me.Pos).normalized;
                    if(Physics.Raycast(q.Pos+away*1.4f+up,down,1.65f,1)) q.body.Move(away*1.36f);
                }
            }
        }
        support=GadgetDelay(g);burstTime=.41f;
        splashes?.Splash(buddy.art is Pico helper && helper.Port?helper.Port.position:buddy.Pos,1,24,3.7f);
        audioBank.Play(Cue.Gadget);Announce(Gadget(g),1);
    }
    void FollowBuddy(float dt) {
        burstTime-=dt;
        var anchor=me.Pos+me.Facing*new Vector3(-1.19f,1.11f+.12f*Mathf.Sin(elapsed*4),.21f);
        if(Physics.Linecast(me.Eye,anchor,1)) anchor=me.Eye+up*1.06f;
        buddy.root.position=(anchor-buddy.Pos).sqrMagnitude>64?anchor:Lerp(buddy.Pos,anchor,1-Mathf.Exp(-dt*8));
        buddy.yaw=Mathf.MoveTowardsAngle(buddy.yaw,me.yaw+Mathf.Sin(elapsed*1.5f)*23,dt*240);
        buddy.firing=burstTime>0;buddy.velocity=me.velocity*.44f;
        buddy.Show(dt);
    }
}

