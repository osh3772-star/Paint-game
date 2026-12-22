using UnityEngine;
using System.Collections.Generic;

public enum Deed : byte { Shower, Surge, Whale, Spout, Conch, Rockets, Shell, Dance, Sticker=12, Mine, Mist, Moon }

// What an ultimate or a thrown skill leaves in the world. Every peer runs the same clock and draws it;
// only the authority paints, hurts and decides that it ends early.
public sealed class Feat {
    public int id,steps,shut;
    public Deed kind;
    public Pilot owner;
    // from: where a thrown one left the hand, or the heading of a wave and a crescent.
    public Vector3 from,at,normal=Vector3.up;
    public float age,life,hp,beat,ended=-1,hitAt=-9;
    public readonly List<Pilot> struck=new();
    public readonly Vector3[] lane=new Vector3[7];
    public Transform prop;
    public float seen;
    public bool heard;
}
public partial class Drift {
    readonly List<Feat> feats=new();
    int featCount;
    const float Stride=.8f;
    // Whoever moves a pilot also drags and pushes them.
    bool Moves(Pilot q)=>!Online || q==me || Host && Bot(q);
    float Span(Feat f) {
        var u=f.kind<=Deed.Dance?cfg.ults[(int)f.kind]:f.kind==Deed.Moon?cfg.ults[7]:cfg.subs[(int)f.kind-10];
        return f.kind switch {
            Deed.Shower=>u.wind+u.hold,Deed.Surge=>u.wind+u.reach/u.speed,Deed.Whale or Deed.Shell=>u.wind+u.time,
            Deed.Spout=>u.wind+u.hold,Deed.Conch=>u.hold,Deed.Rockets=>u.wind+u.time+.4f,Deed.Dance=>u.time,
            Deed.Sticker=>u.time+u.wind,Deed.Mine or Deed.Mist=>u.time+u.hold,_=>u.reach/u.speed};
    }
    Feat Place(Deed kind,Pilot p,Vector3 at,Vector3 from,Vector3 normal) {
        if(!Authority) return null;
        var f=new Feat{id=featCount=featCount+1&0xffff,kind=kind,owner=p,at=at,from=from,normal=normal};
        Begin(f);
        if(Host) link.Write(Op.Cast,w=>WriteFeat(w,f));
        return f;
    }
    static void WriteFeat(System.IO.BinaryWriter w,Feat f) {
        w.Write((ushort)f.id);w.Write((byte)f.kind);w.Write((byte)f.owner.id);Vec(w,f.at);Vec(w,f.from);Vec(w,f.normal);w.Write(f.age);
    }
    void ReadFeat(System.IO.BinaryReader r) {
        int id=r.ReadUInt16();var kind=(Deed)r.ReadByte();var p=FindPilot(r.ReadByte());
        var f=new Feat{id=id,kind=kind,owner=p,at=Vec(r),from=Vec(r),normal=Vec(r),age=r.ReadSingle()};
        if(p!=null && !feats.Exists(o=>o.id==id)) Begin(f);
    }
    void Begin(Feat f) {
        f.life=Span(f);
        if(f.kind==Deed.Surge) {
            var side=Vector3.Cross(Vector3.up,f.from);
            for(int i=0;i<7;i++) f.lane[i]=f.at+side*((i-3)/3f*cfg.ults[1].width);
        }
        if(f.kind==Deed.Conch) f.hp=cfg.ults[4].power;
        feats.Add(f);
        if(f.kind<=Deed.Dance) Herald(f);else if(f.kind!=Deed.Moon) Tossed(f.owner);
    }
    // Peers that do not run a pilot's weapons still see and hear the throw.
    void Tossed(Pilot p) {
        if(Online && !Host) p.subtime=1;
        audioBank.Play(Cue.Spray,p.Pos,p==me?.55f:.3f,Chirps.Shot(1,1.35f));
    }
    // Ends ahead of time: a mine that was stepped on, a fort that broke, a crescent that met a wall.
    void Finish(Feat f) {
        if(f.ended>=0) return;
        f.ended=f.age;
        if(Host) link.Write(Op.Fade,w=>w.Write((ushort)f.id));
    }
    void ClearFeats() {
        foreach(var f in feats) if(f.prop) Destroy(f.prop.gameObject);
        feats.Clear();
    }

    void Unleash(Pilot p) {
        int kind=cfg.kits[p.kit].ult;var u=cfg.ults[kind];
        p.meter=0;p.uses++;p.tank=cfg.capacity;p.charge=0;p.rounds=0;p.cooldown=0;
        p.cast=kind;p.castAge=0;p.castLeft=kind is 2 or 6?u.wind+u.time:kind==7?u.time:.55f;
        var ahead=p.Facing*Vector3.forward;
        switch(kind) {
            case 0: {
                var center=Focus(p,u.reach);
                Place(Deed.Shower,p,center,p.Eye,Vector3.up);
                for(int i=0;i<u.count;i++) {
                    var point=center+Quaternion.Euler(0,360f*i/Mathf.Max(1,u.count-1),0)*Vector3.forward*(i==0?0:u.width);
                    Queue(p,point,u.radius,u.power,u.wind+.12f*i,Falling);
                }
                break;
            }
            case 1: Place(Deed.Surge,p,p.Pos+ahead*.7f,ahead,Vector3.up);break;
            case 3: Place(Deed.Spout,p,Floored(Focus(p,u.reach)),p.Eye,Vector3.up);break;
            case 4: Place(Deed.Conch,p,Floored(p.Pos),ahead,Vector3.up);break;
            default: Place((Deed)kind,p,p.Pos,ahead,Vector3.up);break;
        }
    }
    static Vector3 Floored(Vector3 at)=>Physics.Raycast(at+Vector3.up*.6f,Vector3.down,out var floor,12,1)?floor.point:at;

    void Throw(Pilot p,int kind,Skill s) {
        if(kind==0) {Toss(p,s.reach,s.radius,s.power,s.time);return;}
        if(kind==1) {Toss(p,s.reach,s.radius,s.power,s.time,0,false,s.count);return;}
        float time=s.time;Vector3 normal;
        var at=Lob(p,s.reach,0,ref time,out normal);
        if(kind==2 && Physics.Raycast(p.Eye,p.Aim*Vector3.forward,out var hit,s.reach,1)) {at=hit.point+hit.normal*.05f;normal=hit.normal;}
        if(kind==3) {
            var mine=feats.FindAll(f=>f.kind==Deed.Mine && f.owner==p && f.ended<0);
            if(mine.Count>=s.count) Finish(mine[0]);
            at=Floored(at);normal=Vector3.up;
        }
        Place((Deed)(10+kind),p,at,p.Eye,normal);
    }
    void Hop(Pilot p,Vector3 from,Vector3 dir,int left) {
        var s=cfg.subs[1];
        var start=from+Vector3.up*.35f;var goal=start+dir*s.width;
        if(Physics.Raycast(start,dir,out var wall,s.width,1)) {
            dir=Vector3.ProjectOnPlane(Vector3.Reflect(dir,wall.normal),Vector3.up).normalized;
            goal=wall.point+wall.normal*.3f+dir*((s.width-wall.distance)*.7f);
        }
        if(Physics.Raycast(goal+Vector3.up*2.2f,Vector3.down,out var floor,14,1)) goal=floor.point;
        Queue(p,goal,s.radius,s.power,s.rate,Skipping,false,left-1,dir);
    }

    // The round splash of every bomb. A wall it clings to is painted head-on.
    void Blast(Pilot by,Vector3 at,float radius,float power,Vector3 normal=default) {
        var pos=at+(normal==default?Vector3.up:normal)*.35f;
        if(normal!=default && normal.y<.6f && Physics.Raycast(pos,-normal,out var face,1,1)) by.points+=field.Splat(face,by.team,radius*.95f);
        if(Physics.Raycast(pos,Vector3.down,out var ground,5,1)) {
            by.points+=field.Splat(ground,by.team,radius);
            if(normal==default || normal.y>=.6f) pos=ground.point+Vector3.up*.55f;
        }
        for(int j=0;j<8;j++) {
            var dir=Quaternion.Euler(0,j*45,0)*Vector3.forward;
            if(Physics.Raycast(pos,dir,out var wall,radius,1)) field.Splat(wall,by.team,radius*.68f,Vector3.down);
        }
        for(int i=crew.Count-1;i>=0;i--) {
            var q=crew[i];
            float d=(q.Eye-pos).magnitude;
            if(Enemy(by,q) && d<radius && !Physics.Linecast(pos,q.Eye,1))
                Hurt(q,by,power*Mathf.Lerp(1,cfg.blastEdge,Mathf.InverseLerp(cfg.blastCore*radius,radius,d)),pos);
        }
    }

    // A conch fort keeps out whatever starts outside of it.
    float Ward(Pilot p,Vector3 origin,Vector3 dir,float reach,float power) {
        foreach(var f in feats) {
            if(f.kind!=Deed.Conch || f.ended>=0 || f.owner.team==p.team) continue;
            float r=cfg.ults[4].radius;
            var to=f.at-origin;
            if(to.sqrMagnitude<r*r) continue;
            float along=Vector3.Dot(to,dir),off=to.sqrMagnitude-along*along;
            if(along<0 || off>r*r) continue;
            float enter=along-Mathf.Sqrt(r*r-off);
            if(enter>=reach || enter<0) continue;
            reach=enter;Dent(f,power);
        }
        return reach;
    }
    void Dent(Feat f,float power) {
        f.hitAt=f.age;
        if(!Authority) return;
        f.hp-=power;
        if(f.hp<=0) Finish(f);
    }
    bool Sheltered(Pilot target,Vector3 from,float amount) {
        foreach(var f in feats) {
            float r=cfg.ults[4].radius;
            if(f.kind!=Deed.Conch || f.ended>=0 || f.owner.team!=target.team) continue;
            if((target.Pos+Vector3.up*.6f-f.at).sqrMagnitude>r*r || (from-f.at).sqrMagnitude<r*r) continue;
            Dent(f,amount);return true;
        }
        return false;
    }

    void Perks(Pilot p,float dt) {
        var perk=Trick(p);
        if(p.beatSeen!=p.hits) {
            if(p.kit==0 && p.hits>p.beatSeen) {
                p.beats=Mathf.Min((int)perk.limit,p.beats+p.hits-p.beatSeen);p.beatFor=perk.time;
            }
            p.beatSeen=p.hits;
        }
        if((p.beatFor-=dt)<=0) p.beats=0;
        bool rolling=p.kit==1 && p.firing && p.held && new Vector2(p.velocity.x,p.velocity.z).sqrMagnitude>9;
        p.rush=Mathf.MoveTowards(p.rush,rolling?1:0,dt/(rolling?perk.time:.3f));
        if(Parasol(p)) {
            if(p.mend>0) {p.mend-=dt;if(p.mend<=0 && p.guard<=0) p.guard=.5f;}
            else p.guard=Mathf.Min(1,p.guard+perk.gain*dt);
        }
    }
    // An open parasol soaks up what comes from the front.
    bool Parried(Pilot q,Vector3 from,float amount) {
        if(!Parasol(q) || !q.firing || q.guard<=0 || Vector3.Dot(q.Facing*Vector3.forward,(from-q.Eye).normalized)<.5f) return false;
        var perk=Trick(q);
        q.guard=Mathf.Max(0,q.guard-amount/perk.limit);
        q.mend=q.guard<=0?perk.time:Mathf.Max(q.mend,.9f);
        return true;
    }
    void Lunge(Pilot p,Vector3 ahead) {
        if(!Moves(p) || !p.grounded) return;
        bool near=Vector3.Dot(p.velocity,ahead)>.5f;
        if(!near) foreach(var q in crew) if(Enemy(p,q) && Vector3.Dot(q.Pos-p.Pos,ahead)>.8f && (q.Pos-p.Pos).sqrMagnitude<25) {near=true;break;}
        if(near) p.shove=ahead*Trick(p).gain;
    }
    void ThirdBeat(Pilot p,Vector3 ahead,float length,float radius) {
        var perk=Trick(p);
        float far=perk.reach;
        if(Physics.Raycast(p.Eye,ahead,out var wall,far,1)) far=wall.distance;
        for(int i=0;length+i*.85f<far;i++) FloorSplash(p,p.Eye+ahead*(length+i*.85f),radius*(.92f-.07f*i),ahead,.05f+.035f*i);
        foreach(var q in crew) {
            if(!Enemy(p,q)) continue;
            var to=q.Pos-p.Pos;float along=Vector3.Dot(to,ahead);
            if(along<length+.4f || along>far+.3f || Mathf.Abs(to.y)>1.2f || (to-ahead*along).sqrMagnitude>1.1f) continue;
            Hurt(q,p,perk.limit);
        }
    }
    void Crescent(Pilot p) {
        if(!Authority) return;
        var dir=(Shoulder.Target(p,cfg.ults[7].reach)-p.Eye).normalized;
        Place(Deed.Moon,p,p.Eye+Vector3.down*.42f+dir*.7f,dir,Vector3.up);
    }

    void Feats(float dt) {
        for(int i=feats.Count-1;i>=0;i--) {
            if(i>=feats.Count) continue;
            var f=feats[i];
            f.age+=dt;
            bool bound=f.kind is Deed.Whale or Deed.Shell or Deed.Dance;
            bool lost=f.owner.left || bound && (!f.owner.Alive || f.owner.kit>=cfg.kits.Length);
            bool over=lost || f.age>=f.life || f.ended>=0 && f.age-f.ended>=(f.kind==Deed.Mine?.32f:.3f);
            if(!over) {if(f.ended<0) Act(f,dt);continue;}
            feats.Remove(f);
            if(!lost) Close(f);
            if(f.prop) Destroy(f.prop.gameObject);
        }
    }
    void Close(Feat f) {
        var p=f.owner;
        Skill u;
        switch(f.kind) {
            case Deed.Spout: u=cfg.ults[3];Pop(f.at,u.width,p.team);if(Authority) Blast(p,f.at,u.width,u.power);break;
            case Deed.Shell: u=cfg.ults[6];Pop(p.Pos,u.width,p.team);if(Authority) Blast(p,p.Pos,u.width,u.power);if(Moves(p)) {p.vertical=6.5f;p.castLeft=0;}break;
            case Deed.Sticker: u=cfg.subs[2];Pop(f.at,u.radius,p.team);if(Authority) Blast(p,f.at,u.radius,u.power,f.normal);break;
            case Deed.Mine: u=cfg.subs[3];Pop(f.at,u.radius,p.team);if(Authority) Blast(p,f.at,u.radius,u.power);break;
            case Deed.Conch: Pop(f.at,2.4f,p.team);break;
        }
    }
    void Pop(Vector3 at,float extent,int team) {splashes?.Blast(at,team,extent);Burst(at,extent);}

    void Act(Feat f,float dt) {
        var p=f.owner;
        switch(f.kind) {
            case Deed.Shower: {
                var u=cfg.ults[0];
                if(!Authority) break;
                while(f.steps*u.rate<Mathf.Min(f.age-u.wind,u.hold-.1f)) {
                    var o=Scatter(f.id,f.steps++)*(u.width+1);
                    if(!Physics.Raycast(f.at+new Vector3(o.x,7,o.y),Vector3.down,out var floor,14,1)) continue;
                    p.points+=field.Splat(floor,p.team,.95f);
                    for(int i=crew.Count-1;i>=0;i--) if(Enemy(p,crew[i]) && (crew[i].Pos-floor.point).sqrMagnitude<1.4f) Hurt(crew[i],p,u.edge,floor.point+Vector3.up*7);
                }
                break;
            }
            case Deed.Surge: {
                var u=cfg.ults[1];
                var dir=f.from;var side=Vector3.Cross(Vector3.up,dir);
                float far=u.speed*Mathf.Max(0,f.age-u.wind);
                while(f.steps*Stride<far && f.shut!=127) {
                    f.steps++;
                    for(int i=0;i<7;i++) {
                        if((f.shut&1<<i)!=0) continue;
                        var eye=f.lane[i]+Vector3.up*1.35f;
                        if(Physics.Raycast(eye,dir,out var wall,Stride+.15f,1) && Mathf.Abs(wall.normal.y)<.5f) {
                            f.shut|=1<<i;
                            if(Authority) p.points+=field.Splat(wall,p.team,u.radius*1.2f,Vector3.up);
                            splashes?.Smack(wall.point,wall.normal,p.team);
                        } else if(Physics.Raycast(eye+dir*Stride,Vector3.down,out var floor,4.6f,1)) {
                            f.lane[i]=floor.point;
                            if(Authority && (i+f.steps&1)==0) p.points+=field.Splat(floor,p.team,u.radius,dir);
                        } else f.shut|=1<<i;
                    }
                }
                if(f.shut==127) {f.life=Mathf.Min(f.life,f.age+.3f);break;}
                for(int n=crew.Count-1;n>=0;n--) {
                    var q=crew[n];
                    if(!Enemy(p,q) || f.struck.Contains(q)) continue;
                    var to=q.Pos-f.at;float ahead=Vector3.Dot(to,dir),across=Vector3.Dot(to,side);
                    int i=Mathf.Clamp(Mathf.RoundToInt(across/u.width*3)+3,0,6);
                    if(Mathf.Abs(across)>u.width+.5f || ahead<far-1.7f || ahead>far+.8f || (f.shut&1<<i)!=0 || Mathf.Abs(q.Pos.y-f.lane[i].y)>2.3f) continue;
                    f.struck.Add(q);
                    if(Moves(q)) {q.shove=dir*9;q.vertical=Mathf.Max(q.vertical,4);}
                    if(Authority) Hurt(q,p,u.power,q.Eye-dir*2);
                }
                break;
            }
            case Deed.Whale: {
                var u=cfg.ults[2];
                if(f.age<u.wind || (f.beat-=dt)>0) break;
                f.beat+=u.rate;f.steps++;
                var start=p.Eye;var dir=(Shoulder.Target(p,u.reach)-start).normalized;
                bool surface=Physics.Raycast(start,dir,out var hit,u.reach,1);
                float wall=surface?hit.distance:u.reach,far=Ward(p,start,dir,wall,u.power*u.rate);
                p.tip=start+dir*far;
                if(!Authority) break;
                if(surface && far>=wall) p.points+=field.Splat(hit,p.team,u.radius,dir);
                for(float d=1.3f+Mathf.Repeat(f.steps*.93f,2.5f);d<far;d+=2.5f) FloorSplash(p,start+dir*d,1.35f,dir);
                for(int n=crew.Count-1;n>=0;n--) {
                    var q=crew[n];
                    if(!Enemy(p,q)) continue;
                    var to=q.Eye-start;float along=Mathf.Clamp(Vector3.Dot(to,dir),0,far);
                    float wide=u.width+.35f;
                    if((to-dir*along).sqrMagnitude<wide*wide && !Physics.Linecast(start+dir*Mathf.Max(0,along-1),q.Eye,1)) Hurt(q,p,u.power*u.rate);
                }
                break;
            }
            case Deed.Spout: {
                var u=cfg.ults[3];
                float t=f.age-u.wind;
                if(t<0) break;
                bool beat=(f.beat-=dt)<=0;if(beat) f.beat+=.25f;
                for(int n=crew.Count-1;n>=0;n--) {
                    var q=crew[n];
                    if(!Enemy(p,q)) continue;
                    var to=f.at-q.Pos;float rise=to.y;to.y=0;float r=to.magnitude;
                    if(r>u.radius || Mathf.Abs(rise)>2.8f) continue;
                    if(Moves(q) && r>.35f) {
                        var into=to/r;
                        q.body.Move((into*Mathf.Min(u.speed,r/dt)+Vector3.Cross(Vector3.up,into)*2.2f)*dt);
                    }
                    if(!Authority) continue;
                    q.tank=Mathf.Max(0,q.tank-u.rate*dt);
                    if(beat) Hurt(q,p,u.edge,f.at+Vector3.up);
                }
                const int marks=30;
                if(Authority) while(f.steps<marks && f.steps<t/(u.hold*.7f)*marks) {
                    float a=f.steps*2.4f,r=u.radius*.94f*Mathf.Sqrt((f.steps+.4f)/marks);f.steps++;
                    FloorSplash(p,f.at+new Vector3(Mathf.Cos(a)*r,1,Mathf.Sin(a)*r),1.3f);
                }
                break;
            }
            case Deed.Conch: {
                if(!Authority) break;
                var u=cfg.ults[4];
                while(f.steps<13 && f.steps*.03f<f.age) {
                    float a=f.steps*Mathf.PI/3+(f.steps>6?.52f:0),r=f.steps==0?0:f.steps<7?u.radius*.42f:u.radius*.82f;f.steps++;
                    FloorSplash(p,f.at+new Vector3(Mathf.Cos(a)*r,.8f,Mathf.Sin(a)*r),1.5f);
                }
                foreach(var q in crew) if(q.team==p.team && q.Alive && !q.left && (q.Pos+Vector3.up*.6f-f.at).sqrMagnitude<u.radius*u.radius) {
                    q.tank=Mathf.Min(cfg.capacity,q.tank+u.rate*dt);q.hp=Mathf.Min(100,q.hp+u.speed*dt);
                }
                break;
            }
            case Deed.Rockets: {
                var u=cfg.ults[5];
                if(!Authority || f.steps>0 || f.age<u.wind) break;
                f.steps=1;
                var goals=new List<Pilot>();
                foreach(var q in crew) if(Enemy(p,q) && !q.Hidden && (q.Pos-p.Pos).sqrMagnitude<u.reach*u.reach) goals.Add(q);
                goals.Sort((a,b)=>(a.Pos-p.Pos).sqrMagnitude.CompareTo((b.Pos-p.Pos).sqrMagnitude));
                var center=Floored(Focus(p,18));
                for(int i=0;i<u.count;i++) {
                    var point=i<goals.Count?goals[i].Pos+Vector3.ProjectOnPlane(goals[i].velocity,Vector3.up)*.4f:
                        (goals.Count>0?goals[i%goals.Count].Pos:center)+Quaternion.Euler(0,i*144+40,0)*Vector3.forward*(u.width*(i==0?0:1));
                    Queue(p,Floored(point+Vector3.up),u.radius,u.power,u.time+.12f*i,Rocket);
                }
                break;
            }
            case Deed.Shell: {
                var u=cfg.ults[6];
                if(f.age<u.wind) break;
                f.beat-=new Vector2(p.velocity.x,p.velocity.z).magnitude*dt;
                if(f.beat<=0) {f.beat+=.85f;if(Authority) FloorSplash(p,p.Pos+Vector3.up*.5f,u.radius,p.velocity.normalized);}
                if((f.seen-=dt)<=0) {f.struck.Clear();f.seen=.7f;}
                for(int n=crew.Count-1;n>=0;n--) {
                    var q=crew[n];
                    if(!Enemy(p,q) || f.struck.Contains(q) || (q.Pos-p.Pos).sqrMagnitude>2.1f) continue;
                    f.struck.Add(q);
                    if(Moves(q)) {q.shove=(q.Pos-p.Pos).normalized*11;q.vertical=5;}
                    if(Authority) Hurt(q,p,u.power);
                }
                break;
            }
            case Deed.Sticker: break;
            case Deed.Mine: {
                var u=cfg.subs[3];
                if(!Authority || f.age<u.time+u.wind) break;
                foreach(var q in crew) if(Enemy(p,q) && (q.Pos-f.at).sqrMagnitude<u.width*u.width) {Finish(f);break;}
                break;
            }
            case Deed.Mist: {
                var u=cfg.subs[4];
                if(f.age<u.time) break;
                if(Authority && f.steps==0) {f.steps=1;FloorSplash(p,f.at+Vector3.up*.3f,u.radius*.62f);}
                bool beat=(f.beat-=dt)<=0;if(beat) f.beat+=.4f;
                for(int n=crew.Count-1;n>=0;n--) {
                    var q=crew[n];
                    if(!Enemy(p,q) || (q.Pos-f.at).sqrMagnitude>u.radius*u.radius) continue;
                    if(Moves(q)) q.mire=.2f;
                    if(!Authority) continue;
                    q.tank=Mathf.Max(0,q.tank-u.rate*dt);
                    if(beat) Hurt(q,p,u.power,f.at);
                }
                break;
            }
            case Deed.Moon: {
                var u=cfg.ults[7];
                var dir=f.from;var side=Vector3.Cross(Vector3.up,dir).normalized;
                float far=u.speed*f.age;
                while(f.steps<far) {
                    f.steps++;
                    var at=f.at+dir*f.steps;
                    if(Physics.Raycast(at-dir,dir,out var wall,1.1f,1)) {
                        if(Authority) {p.points+=field.Splat(wall,p.team,u.radius*1.3f,dir);}
                        splashes?.Smack(wall.point,wall.normal,p.team);
                        f.life=f.age;break;
                    }
                    if(Authority) FloorSplash(p,at,u.radius,dir);
                }
                for(int n=crew.Count-1;n>=0;n--) {
                    var q=crew[n];
                    if(!Enemy(p,q) || f.struck.Contains(q)) continue;
                    var to=q.Pos+Vector3.up*.75f-f.at;float along=Vector3.Dot(to,dir);
                    if(along<far-1.3f || along>far+.7f || Mathf.Abs(Vector3.Dot(to,side))>u.width+.3f || Mathf.Abs(to.y-dir.y*along)>1.3f) continue;
                    f.struck.Add(q);
                    if(Authority) Hurt(q,p,u.power,q.Eye-dir);
                }
                break;
            }
        }
    }
}
