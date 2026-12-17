using UnityEngine;
using System.Collections.Generic;

public partial class Drift {
    struct Bloom {
        public Pilot owner;
        public float radius,power,delay;
        public Vector3 center;
    }
    readonly List<Bloom> blooms=new();
    readonly RaycastHit[] strikes=new RaycastHit[16];
    void Tools(Pilot p,Orders input,float dt) {
        var kit=cfg.kits[p.kit];
        p.cooldown-=dt;p.signalTime-=dt;p.subtime-=dt;
        p.firing=input.shoot && !p.Diving && p.lockout<=0;
        if(input.ping>0 && p.signalTime<1) {p.signal=input.ping;p.signalTime=2;}
        if(p.Diving) {p.charge=0;p.rounds=0;}
        if(input.sub && !p.Diving && p.subtime<=0 && p.tank>=cfg.seedCost) {
            if(p!=me || !infinite) p.tank-=cfg.seedCost;
            p.subtime=1;
            Toss(p,cfg.seedReach,cfg.seedRadius,cfg.seedPower,cfg.seedTravel);
        }
        if(input.special && p.meter>=1) {
            p.meter=0;p.uses++;p.tank=cfg.capacity;
            var center=Focus(p,18);
            for(int i=0;i<cfg.burstCount;i++) {
                var point=center+Quaternion.Euler(0,360f*i/Mathf.Max(1,cfg.burstCount-1),0)*Vector3.forward*(i==0?0:cfg.burstSpan);
                Queue(p,point,cfg.burstRadius,cfg.burstPower,.38f+.12f*i,true);
            }
        }
        if(!p.firing && p.rounds<=0) p.tank=Mathf.Min(cfg.capacity,p.tank+dt*
            (p.form==Form.Flow || p.form==Form.Climb?cfg.refill:cfg.dryRefill));
        if(kit.kind==2 || kit.kind==4) {
            if(p.firing && p.cooldown<=0 && p.rounds==0 && p.tank>=kit.cost)
                p.charge=Mathf.Min(1,p.charge+dt/kit.wind);
            if(!p.firing && p.charge>0) {
                if(p.charge>=.18f) {
                    if(kit.kind==2) Spray(p,Mathf.Lerp(.28f,1,p.charge));
                    else p.rounds=Mathf.CeilToInt(p.charge*kit.volley);
                }
                p.charge=0;
            }
            if(p.rounds>0 && p.cooldown<=0) {Spray(p);p.rounds--;}
        } else if(p.firing && p.cooldown<=0) Spray(p);
        p.held=p.firing;
    }
    void Spray(Pilot p,float intensity=1) {
        var kit=cfg.kits[p.kit];
        if(p.tank<kit.cost) return;
        p.cooldown=kit.period;
        if(!(p==me && infinite)) p.tank-=kit.cost;
        p.shot++;p.tip=p.Pos+p.Facing*new Vector3(.2f,.52f,1.3f);
        audioBank.Play(Cue.Spray,p.Pos,p==me?.9f:.46f);
        if(kit.kind==1) {
            bool swing=!p.held;
            int lanes=swing?5:3;
            for(int i=0;i<lanes;i++) {
                Vector3 spot=p.Pos+p.Facing*new Vector3((i-(lanes-1)*.5f)*kit.radius*.8f,0,swing?kit.range*.67f:.82f);
                FloorSplash(p,spot,kit.radius);
            }
            foreach(var q in crew) {
                var d=q.Pos-p.Pos;float dist=d.magnitude;
                if(Enemy(p,q) && dist<(swing?kit.range:1.7f) && Vector3.Dot(p.Facing*Vector3.forward,d.normalized)>.2f
                    && !Physics.Linecast(p.Eye,q.Eye,1)) Hurt(q,p,kit.power*(swing?1:.55f));
            }
        } else if(kit.kind==3) Toss(p,kit.range,kit.radius,kit.power,.56f);
        else {
            Vector2 spread=Random.insideUnitCircle*kit.spread;
            var aim=Quaternion.LookRotation(Shoulder.Target(p,kit.range)-p.Eye);
            var dir=aim*Quaternion.Euler(spread.x,spread.y,0)*Vector3.forward;
            Trace(p,p.Eye,dir,kit,intensity);
        }
        FloorSplash(p,p.Pos,.49f);
    }
    static bool Enemy(Pilot p,Pilot q)=>q.Alive && !q.left && q.flight<=0 && q.team!=p.team;
    void Trace(Pilot p,Vector3 origin,Vector3 dir,Kit kit,float intensity) {
        float reach=kit.range*intensity;
        bool surface=Physics.Raycast(origin,dir,out var hit,reach,1);
        if(surface) reach=hit.distance;
        Pilot target=null;
        int n=Physics.SphereCastNonAlloc(origin,.14f,dir,strikes,reach,1<<8);
        for(int i=0;i<n;i++) {
            if(strikes[i].distance>=reach) continue;
            foreach(var q in crew) if(q.body==strikes[i].collider && Enemy(p,q)) {
                target=q;reach=strikes[i].distance;break;
            }
        }
        Vector3 end=origin+dir*reach;
        p.tip=end;
        if(kit.kind==2) for(float d=.7f;d<reach;d+=1.12f) FloorSplash(p,origin+dir*d,kit.radius*.78f);
        if(kit.kind==5) {
            Queue(p,end,kit.radius,kit.power,.12f,false);
        } else if(target!=null) Hurt(target,p,kit.power*intensity);
        if(target==null && surface) {
            p.points+=field.Splat(hit,p.team,kit.radius);
            audioBank.Play(Cue.Plop,hit.point,.57f);
        }
        if(target==null && !surface) FloorSplash(p,end,kit.radius);
    }
    Vector3 Focus(Pilot p,float reach) {
        Vector3 start=p.Eye,dir=p.Aim*Vector3.forward;
        if(Physics.Raycast(start,dir,out var hit,reach,1)) return hit.point;
        return start+dir*reach;
    }
    void FloorSplash(Pilot p,Vector3 point,float radius) {
        if(Physics.Raycast(point+Vector3.up*.39f,Vector3.down,out var hit,3.5f,1))
            p.points+=field.Splat(hit,p.team,radius);
    }
    void Toss(Pilot p,float reach,float radius,float power,float duration) {
        float scale=Mathf.Clamp(1-(p.pitch-7)*.016f,.2f,1);
        Vector3 start=p.Eye,prev=start;
        Vector3 finish=p.Pos+p.Facing*Vector3.forward*(reach*scale);
        if(Physics.Raycast(finish+Vector3.up*6,Vector3.down,out var floor,9,1)) finish=floor.point;
        for(int i=1;i<=16;i++) {
            float t=i/16f;
            Vector3 pt=Vector3.Lerp(start,finish,t)+Vector3.up*(12*t*(1-t));
            if(Physics.Linecast(prev,pt,out var hit,1)) {
                finish=hit.point+hit.normal*.05f;duration*=t;break;
            }
            prev=pt;
        }
        Queue(p,finish,radius,power,duration,false);
    }
    void Queue(Pilot p,Vector3 point,float radius,float power,float delay,bool high) {
        blooms.Add(new Bloom{owner=p,center=point,radius=radius,power=power,delay=delay});
        BloomView(p,point,delay,high,radius);
        if(Host) link.Write(Op.Bloom,w=>{w.Write((byte)p.id);Vec(w,point);w.Write(delay);w.Write(high);w.Write(radius);});
    }
    void Resolve(float dt) {
        for(int i=blooms.Count-1;i>=0;i--) {
            var b=blooms[i];b.delay-=dt;
            if(b.delay>0) {blooms[i]=b;continue;}
            blooms.RemoveAt(i);
            if(b.owner.left) continue;
            var pos=b.center+Vector3.up*.35f;
            if(Physics.Raycast(pos,Vector3.down,out var ground,5,1)) {
                b.owner.points+=field.Splat(ground,b.owner.team,b.radius);
                pos=ground.point+Vector3.up*.55f;
            }
            for(int j=0;j<8;j++) {
                var dir=Quaternion.Euler(0,j*45,0)*Vector3.forward;
                if(Physics.Raycast(pos,dir,out var wall,b.radius,1)) field.Splat(wall,b.owner.team,b.radius*.68f);
            }
            foreach(var q in crew) if(Enemy(b.owner,q) && (q.Eye-pos).sqrMagnitude<b.radius*b.radius && !Physics.Linecast(pos,q.Eye,1))
                Hurt(q,b.owner,b.power);
            audioBank.Play(Cue.Blast,pos,1);
        }
        foreach(var p in crew) {
            float last=p.meter;
            p.meter=Mathf.Clamp01(p.meter+(p.points-p.previousPoints)/cfg.burstCells);
            p.previousPoints=p.points;
            if(p==me && last<1 && p.meter==1) audioBank.Play(Cue.Ready);
        }
    }
    readonly List<Marker>[] markers={new(),new(),new(),new()};
    int markerColor=-1;
    Marker NewMarker(int index) {
        var obj=Pico.Model(index>=2?"WPN_Shower_A":"WPN_Seed_A",court.root.transform,ColorOf(index%2+1)).gameObject;
        obj.SetActive(false);
        var marker=obj.AddComponent<Marker>();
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
            if(fill) while(pool.Count<(key>=2?cfg.burstCount*4:4)) NewMarker(key);
        }
        markerColor=accent;
    }
    void BloomView(Pilot p,Vector3 point,float delay,bool high,float radius) {
        if(splashes==null) return;
        int key=p.team-1+(high?2:0);
        var group=markers[key];
        Marker marker=null;
        for(int i=0;i<group.Count;i++) if(!group[i].gameObject.activeSelf) {marker=group[i];break;}
        if(!marker && group.Count<48) marker=NewMarker(key);
        marker?.Begin(high?point+Vector3.up*10:p.Eye,point,delay,high,radius,p.kit,p.subLook);
    }
}
