using UnityEngine;
using static UnityEngine.Vector3;

public partial class Drift {
    bool fillSeats;
    readonly Brain[] thinkers=new Brain[8];
    Footpaths walkways;
    static readonly string[] aliases={"Fenn","Lumi","Rook","Koi","Mara","Puck","Tavi","Nori"};
    static string BotName(int i)=>aliases[i]+" · CPU";
    static int BotLook(int seat)=>new Outfit(seat%Outfit.Bodies,seat%5,(seat+2)%5,seat==2?1:0,seat==3?1:0,seat==4?2:0,seat==3?1:0,seat%2).Code;
    int BotKit(int i) {
        // Team pairs alternate close-range cover and long-range paint.
        int[] loadouts={6,0,1,7,5,3,2,4};
        return loadouts[(i+mapIndex*2)%8];
    }
    bool Bot(Pilot p)=>link?.seats[p.id]?.bot==true;
    void FillRoom() {
        int n1=0,n2=0;
        foreach(var seat in link.seats) if(seat!=null) {
            if(seat.team==1) n1++;
            if(seat.team==2) n2++;
        }
        for(int i=1;i<8;i++) if(link.seats[i]==null) {
            int team=n1<=n2?1:2;
            link.seats[i]=new Seat{id=i,team=team,bot=true,ready=true,loaded=true,peer=ulong.MaxValue-(ulong)i-20,
                name=BotName(i),look=BotLook(i),kit=BotKit(i)};
            if(team==1) n1++;else n2++;
        }
    }
    sealed class Brain {
        public float plan,track,walk,stuck,seed,reset,fireFor;
        public int role,decision;
        public Vector3 goal,turn,last,aim,route;
        public Pilot target;
        public bool charge;
    }
    void ResetBrains() {
        walkways=null;
        if(lab || practice || Online && !PeerCheck.Active && (!Host || !link.withBots)) return;
        walkways=new Footpaths();
        var rank=new int[3];
        foreach(var q in crew) {
            thinkers[q.id]=new Brain{role=rank[q.team]++,last=q.Pos,goal=zero,turn=q.Pos,plan=0,walk=0,track=0,seed=3.1f+q.id*.51f};
        }
    }
    float AreaValue(Vector3 at,Pilot actor) {
        if(!Physics.Raycast(at+up*4,down,out var hit,8,1)) return -24;
        int team=field.Read(hit);
        float value=team==0?8:team!=actor.team?14:-6;
        foreach(var q in crew) if(q!=actor && q.team==actor.team && !q.left && q.Alive) {
            float d=(q.Pos-at).sqrMagnitude;
            if(d<20) value-=7;
        }
        return value;
    }
    Vector3 Intent(Pilot p,Brain b) {
        int dir=p.team==1?1:-1;
        int index=b.decision++;
        float elapsed=cfg.duration-remaining;
        if(activeRule==Rule.Courier) {
            var carry=holder<0?null:FindPilot(holder);
            if(carry==p) return CargoGoal(p.team);
            if(carry==null) {
                if(b.role<2 || (p.Pos-buoy).sqrMagnitude<80) return buoy;
                return buoy+new Vector3(b.role==2?-4:4,0,-dir*4);
            }
            if(carry.team!=p.team) return carry.Pos+back*dir*(b.role*1.45f);
            return carry.Pos+new Vector3((b.role%2==0?1:-1)*2.5f,0,dir*3);
        }
        if(activeRule==Rule.Zone) {
            var best=zero;float bestValue=float.MinValue;
            for(int k=0;k<8;k++) {
                var pos=new Vector3(-4.1f+2.73f*((k+p.id+index)%4),0,-4.1f+2.73f*((k/2+index+p.id*3)%4));
                float score=AreaValue(pos,p)-.15f*Distance(pos,p.Pos);
                if(score>bestValue) {bestValue=score;best=pos;}
            }
            if(control==p.team && b.role==3) best=new Vector3(-7.2f*dir,0,6.4f*dir);
            return best;
        }
        if(elapsed<10 && b.decision<3) return new Vector3((b.role-1.5f)*7.4f*dir,0,(-10+7*index)*dir);
        float merit=float.MinValue;
        var dest=zero;
        for(int j=0;j<12;j++) {
            float a=(index*1.41f+p.id*3.741f+j*.73f);
            var cand=p.Pos+new Vector3(Mathf.Sin(a),0,Mathf.Cos(a))*(j%3*4+5);
            cand.x=Mathf.Clamp(cand.x,-15.8f,15.8f);cand.z=Mathf.Clamp(cand.z,-19.2f,19.2f);
            float value=AreaValue(cand,p)*1.6f+.43f*AreaValue(cand+right*2,p)+.43f*AreaValue(cand+forward*2,p)
                -.27f*Distance(cand,p.Pos)+Mathf.Min(cand.z*dir,7)*.36f;
            if(value>merit) {merit=value;dest=cand;}
        }
        return dest;
    }
    Pilot Acquire(Pilot p,Kit kit) {
        Pilot top=null;
        float range=Mathf.Min(kit.kind==1?7.2f:kit.range,kit.kind==2?25:17);
        float score=range*range;
        foreach(var other in crew) {
            if(!Enemy(p,other) || other.Hidden || other.shield>.25f) continue;
            Vector3 v=other.Eye-p.Eye;
            float d=v.sqrMagnitude;
            if(d>range*range || Physics.Linecast(p.Eye,other.Eye,1)) continue;
            if(other.id==holder) d*=.1f;
            if(other.hp<38) d*=.72f;
            if(d<score) {top=other;score=d;}
        }
        return top;
    }
    // When a rival spends the gauge: each ultimate has its own right moment.
    bool Urge(Pilot p,Pilot target,bool aiming,float len)=>cfg.kits[p.kit].ult switch {
        0=>aiming || Mathf.Abs(p.Pos.z)<13,
        1 or 2=>aiming && len<22,
        3=>aiming && len<16,
        4=>aiming && p.hp<75 || crew.Exists(q=>q!=p && q.team==p.team && q.Alive && q.hp<80 && (q.Pos-p.Pos).sqrMagnitude<9),
        5=>aiming || Mathf.Abs(p.Pos.z)<6,
        6=>aiming && len<12,
        _=>aiming && len<13};
    Orders Dummy(Pilot p) {
        var b=thinkers[p.id];
        if(b==null || walkways==null) return default;
        float dt=Time.deltaTime;
        var stats=cfg.kits[p.kit];
        bool carry=activeRule==Rule.Courier && p.id==holder;
        float elapsed=cfg.duration-remaining;
        b.plan-=dt;b.walk-=dt;b.track-=dt;b.seed-=dt;b.reset-=dt;b.fireFor-=dt;
        if(b.plan<=0 || (p.Pos-b.goal).sqrMagnitude<2.44f && b.plan<1) {
            b.plan=activeRule==Rule.Courier?.43f:activeRule==Rule.Zone?1.33f:2.93f;
            b.goal=Intent(p,b);b.walk=0;
        }
        if(b.walk<=0) {
            b.walk=carry?.18f:.31f+.028f*p.id;
            if(!walkways.Find(p.Pos,b.goal,out b.turn)) b.turn=walkways.Nearest(b.goal);
            if((p.Pos-b.last).sqrMagnitude<.08f) b.stuck+=b.walk;
            else b.stuck=0;
            b.last=p.Pos;
            if(b.stuck>(carry?.58f:1.03f)) {b.plan=0;b.reset=.66f;b.stuck=0;}
        }
        if(b.track<=0) {
            b.track=.15f+.017f*p.id;
            b.target=Acquire(p,stats);
            if(b.target!=null) b.aim=b.target.Eye+b.target.velocity*.035f;
        }
        var direction=b.turn-p.Pos;direction.y=0;
        if(b.reset>0) direction+=Quaternion.Euler(0,90,0)*direction.normalized*2.1f;
        bool aiming=b.target!=null && b.target.Alive && !b.target.left;
        if(aiming && stats.kind==1 && !carry) {
            var l=b.target.Pos-p.Pos;l.y=0;
            if((b.target.Pos-p.Pos).sqrMagnitude<23 && (b.target.Pos-b.goal).sqrMagnitude<132) direction=l;
        }
        foreach(var friend in crew) if(p!=friend && !friend.left && friend.Alive && friend.team==p.team) {
            var separation=p.Pos-friend.Pos;separation.y=0;
            if(separation.sqrMagnitude<1.7f) direction+=separation.normalized*1.29f;
        }
        Vector3 aim=aiming?b.aim-p.Pos:direction;
        float len=Mathf.Max(1,Mathf.Sqrt(aim.x*aim.x+aim.z*aim.z));
        float yaw=Mathf.Atan2(aim.x,aim.z)*Mathf.Rad2Deg;
        float pitch=19+8*Mathf.Sin(elapsed*2.6f+p.id);
        if(aiming) {
            yaw+=Mathf.Sin(elapsed*4.46f+p.id)*3.6f-Mathf.Asin(.68f/len)*Mathf.Rad2Deg;
            pitch=stats.kind==3?7+62.5f*(1-len/stats.range):
                Mathf.Atan2(1.54f-aim.y,len)*Mathf.Rad2Deg+Mathf.Cos(4*elapsed+p.id)*2.4f;
        } else if(activeRule==Rule.Zone && Mathf.Abs(p.Pos.x)<5.5f && Mathf.Abs(p.Pos.z)<5.5f) pitch=38;
        p.yaw=Mathf.MoveTowardsAngle(p.yaw,yaw,(aiming?197:237)*dt);
        p.pitch=Mathf.MoveTowards(p.pitch,pitch,165*dt);
        var walk=Quaternion.Inverse(p.Facing)*ClampMagnitude(direction*2,1);
        if(p.tank<Mathf.Max(8,stats.cost)) b.charge=true;
        if(p.tank>=76) b.charge=false;
        bool dive=b.charge && !carry && p.ground==p.team;
        bool shoot=!dive && (!b.charge || p.ground!=p.team && p.tank>=stats.cost);
        if(stats.wind>0 && p.charge>.88f) shoot=false;
        if(stats.kind==1 && aiming && len<3.5f && b.fireFor<=0) {shoot=false;b.fireFor=.47f;}
        bool sub=aiming && len>5 && p.tank>72 && b.seed<=0 && p.cooldown<.16f;
        if(p.Casting(6)) {walk=Vector3.forward;dive=false;}
        if(sub) b.seed=7.8f+p.id*.32f;
        return new Orders{move=new Vector2(walk.x,walk.z),dive=dive,shoot=shoot,sub=sub,
            special=p.meter>=1 && Urge(p,b.target,aiming,len),
            jumpHeld=true,jump=b.reset>.5f && p.grounded || aiming && (elapsed+p.id*.29f)%4.2f<.055f};
    }
}
