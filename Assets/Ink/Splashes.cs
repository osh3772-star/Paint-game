using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;
using static UnityEngine.Vector3;

public sealed partial class Splashes {
    struct Bead {
        public float age,life,width,length,loft;
        public int team;
        public Vector3 origin,velocity;
    }
    struct Wave {
        public float age,life,radius,lift;
        public int team;
        public Vector3 center,drift;
        public Quaternion rotation;
    }
    // Reserve a separate range for projectiles. A simultaneous eight-player
    // barrage may replace the oldest spray, never the leading edge of a shot.
    const int Loose=560,Jets=168;
    readonly Bead[] beads=new Bead[Loose+Jets];
    readonly Wave[] arcs=new Wave[8];
    readonly float[] charge=new float[8];
    readonly Wave[] crowns=new Wave[72],wakes=new Wave[40];
    readonly int[] shots=new int[8],downs=new int[8];
    readonly float[] swim=new float[8],step=new float[8],flash=new float[8],drip=new float[8];
    readonly bool[] flowing=new bool[8],clung=new bool[8];
    readonly Material[] inks=new Material[2];
    readonly Matrix4x4[][] matrices={new Matrix4x4[Loose+Jets],new Matrix4x4[Loose+Jets]};
    readonly int[] buckets=new int[2];
    readonly Mesh bead,hoop,wake,star;
    struct Flash {
        public Vector3 at;
        public float age,life,size,turn;
    }
    readonly Flash[] flashes=new Flash[128];
    readonly Matrix4x4[] stars=new Matrix4x4[128];
    readonly Material glow;
    readonly float[] peak=new float[8];
    readonly bool[] stood=new bool[8];
    readonly int[] clicks=new int[8];
    // Drop speeds come from the rules, so the splash and its paint arrive together.
    public Kit[] kits;
    int spark;
    int next,jet,ring,trail;
    bool light;
    uint seed;

    public Splashes() {
        Shader.SetGlobalTexture("_InkFlow",Resources.Load<Texture2D>("InkFlow"));
        var sample=Resources.Load<Material>("Bead");
        for(int i=0;i<inks.Length;i++) {
            // The instancing-enabled material also keeps this shader variant in the build.
            inks[i]=new Material(sample){enableInstancing=true};
            inks[i].SetFloat("_Liquid",1);
        }
        bead=FluidMesh.Drop();hoop=FluidMesh.Crown();wake=FluidMesh.Wake();star=FluidMesh.Star();
        glow=new Material(Resources.Load<Shader>("Spark")){enableInstancing=true};
        Craft();
    }

    public Material FlightInk(int team)=>inks[team-1];
    public Color Pigment(int team) {var c=inks[team-1].GetColor("_BaseColor");c.a=1;return c;}

    public void Reset(Color a,Color b) {
        System.Array.Clear(beads,0,beads.Length);System.Array.Clear(shots,0,8);System.Array.Clear(downs,0,8);
        System.Array.Clear(arcs,0,8);System.Array.Clear(charge,0,8);
        System.Array.Clear(crowns,0,crowns.Length);System.Array.Clear(wakes,0,wakes.Length);
        System.Array.Clear(guarded,0,8);System.Array.Clear(guardHit,0,8);
        System.Array.Clear(flashes,0,flashes.Length);System.Array.Clear(peak,0,8);
        System.Array.Clear(swim,0,8);System.Array.Clear(flash,0,8);System.Array.Clear(flowing,0,8);System.Array.Clear(clung,0,8);
        inks[0].SetColor("_BaseColor",a);inks[1].SetColor("_BaseColor",b);
        seed=92171;next=jet=ring=trail=spark=0;light=Preferences.Light;
    }

    // Extra visual detail must never consume the random stream used for shot spread.
    float Noise() {
        seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;
        return (seed&0xffffff)*(1f/16777216);
    }

    void Drop(Vector3 at,int team,float lifetime,float size,Vector3 velocity,float delay=0) {
        int limit=light?280:Loose;
        if(next>=limit)next=0;
        beads[next++]=new Bead{origin=at,velocity=velocity,team=team,age=-delay,life=lifetime,width=size};
    }

    // Retain the original event count and random samples on the existing splash paths.
    public void Splash(Vector3 pos,int team,int amount,float size,float delay=0) {
        for(int i=0;i<amount;i++) {
            var vel=(Random.insideUnitSphere+up)*size;
            Drop(pos,team,Random.Range(.18f,.44f),Random.Range(.04f,.15f),vel,delay);
        }
    }
    // A drop shed by something in flight.
    public void Trail(Vector3 at,int team,float size)=>
        Drop(at+new Vector3(Noise()-.5f,Noise()-.5f,Noise()-.5f)*size,team,.3f,size*(.5f+.6f*Noise()),new Vector3(Noise()-.5f,.4f,Noise()-.5f));
    // An empty tank coughs up a few drops.
    public void Dribble(Pilot p) {
        var at=p.art is CrewPilot player?player.Muzzle:p.Eye;
        for(int i=0;i<3;i++) Drop(at,p.team,.32f,.06f+.05f*Noise(),p.Facing*forward*(.7f+Noise())+up*(.6f*Noise()));
    }
    void Spark(Vector3 at,float size,float life,float delay=0) {
        if(spark==flashes.Length)spark=0;
        flashes[spark++]=new Flash{at=at,size=size,life=life,age=-delay,turn=Noise()*50-25};
    }
    // Heavy drops that arc out, land and leave a crown where they fall.
    void Globs(Vector3 at,Vector3 normal,int team,int count,float speed,float size) {
        var align=Quaternion.FromToRotation(up,normal);
        float angle=Noise()*6;
        for(int i=0;i<count;i++) {
            angle+=2.4f;
            float out_=speed*(.32f+.6f*Noise()),rise=speed*(.55f+.75f*Noise());
            var v=align*new Vector3(Cos(angle)*out_,rise,Sin(angle)*out_);
            Drop(at,team,.5f+.34f*Noise(),size*(.6f+.75f*Noise()),v);
            if((i&1)!=0 || light && i%3!=0)continue;
            // y = v.y t - 9 t^2, the fall used by Render.
            float t=(v.y+Sqrt(Max(0,v.y*v.y+36*.7f)))/18;
            var land=at+new Vector3(v.x,0,v.z)*t;
            if(Physics.Raycast(land+up*.6f,down,out var ground,3,1))
                Crown(ground.point,ground.normal,team,.3f+size*.5f,.2f+size*.35f,.24f,t);
        }
    }
    // Out: the body goes up as ink.
    void Burst(Pilot p) {
        int team=3-p.team;
        var at=p.Pos+up*.72f;
        Drop(at,team,.15f,1.7f,up*.5f);
        Globs(at,up,team,light?9:16,6.4f,.36f);
        Spray(at,up,team,light?12:26,5.6f,.15f);
        Spark(at+up*.2f,2.3f,.17f);
        if(!Physics.Raycast(p.Eye,down,out var floor,3,1))return;
        Crown(floor.point,floor.normal,team,1.75f,1.5f,.4f);
        Crown(floor.point,floor.normal,team,.95f,2.1f,.3f,.03f);
    }

    void Crown(Vector3 point,Vector3 normal,int team,float radius,float height,float lifetime,float delay=0) {
        if(ring==crowns.Length)ring=0;
        crowns[ring++]=new Wave{
            center=point+normal*.009f,team=team,radius=radius,lift=height,life=lifetime,age=-delay,
            rotation=Quaternion.FromToRotation(up,normal)*Quaternion.AngleAxis(Noise()*360,up)
        };
    }

    void Spray(Vector3 point,Vector3 normal,int team,int count,float speed,float size,float delay=0) {
        var align=Quaternion.FromToRotation(up,normal);
        float angle=Noise()*2*PI;
        for(int j=0;j<count;j++) {
            angle+=2.4f;
            float speedOut=speed*(.53f+Noise()*.55f);
            var direction=new Vector3(Cos(angle),.36f+.91f*Noise(),Sin(angle));
            Drop(point,team,.16f+.22f*Noise(),size*(.41f+.73f*Noise()),align*direction*speedOut,delay);
        }
    }

    // Triggered by the local presentation marker on both host and clients.
    public void Blast(Vector3 point,int team,float extent) {
        var normal=up;
        if(Physics.Raycast(point+up*.35f,down,out var ground,5,1)) {
            point=ground.point;normal=ground.normal;
            Crown(point,normal,team,extent,extent*.36f,.34f);
            Crown(point,normal,team,extent*.57f,extent*.51f,.21f,.014f);
        }
        Spray(point+normal*.07f,normal,team,light?13:24,Clamp(extent*2.3f,4,8),.235f);
        Globs(point+normal*.2f,normal,team,Clamp((int)(extent*(light?2:4)),2,14),Clamp(extent*2.4f,3,8),.1f+extent*.085f);
        Spark(point+normal*(.35f*extent),.55f*extent,.12f);
    }

    void Stream(Vector3 source,Vector3 path,int team,float life,float width,float length,float delay=0,float loft=0) {
        if(path.sqrMagnitude<.001f)return;
        if(jet==Jets)jet=0;
        beads[Loose+jet++]=new Bead{
            origin=source,velocity=path/life,team=team,life=life,age=-delay,width=width,
            length=Min(path.magnitude*.89f,length),loft=loft
        };
    }

    // One travelling crescent per player. Joined tapered segments sweep from
    // the attacking hand across the aim line, then break up into free droplets.
    void Slash(Pilot p,Vector3 start,Vector3 path) {
        bool sword=p.AlternateWeapon;
        int way=p.art is CrewPilot tool?tool.SwingSide:-1;
        var axis=path.normalized;
        // The blade stands the way the tool goes: across on a flick, on a slant for the sword, upright on a slam.
        var edge=way==0?up:(p.Facing*right*-way+up*(sword?.62f:.13f)).normalized;
        var normal=Cross(axis,edge);
        if(normal.sqrMagnitude<.0001f)normal=Cross(axis,up);
        arcs[p.id]=new Wave{
            center=start,drift=path,team=p.team,life=sword?.19f:.142f,
            radius=sword?1.34f:way==0?1.22f:1.04f,lift=sword?.164f:way==0?.36f:.292f,
            rotation=Quaternion.LookRotation(axis,normal)
        };
        for(int i=-4;i<=4;i++) {
            float s=i*.25f;
            Drop(start+edge*(s*.33f),p.team,.14f+.09f*Noise(),.071f+.097f*Noise(),
                axis*(3+Noise()*4)+edge*(s*6)+up*(Noise()*2),.026f*(1+s));
        }
    }

    void Blades(float dt) {
        for(int i=0;i<arcs.Length;i++) {
            ref var a=ref arcs[i];
            if(a.age>=a.life)continue;
            a.age+=dt;
            if(a.age>=a.life)continue;
            float t=a.age/a.life;
            var middle=a.center+a.drift*t;
            var tangent=a.rotation*right*(a.radius*(.24f+.76f*SmoothStep(0,1,t*2)));
            var bend=a.rotation*forward*(a.radius*.47f);
            float width=a.lift*Clamp01((1-t)*4);
            int count=light?7:11;
            Vector3 last=middle-tangent-bend;
            for(int j=1;j<=count;j++) {
                float u=-1+2f*j/count;
                var end=middle+tangent*u-bend*(u*u);
                var segment=end-last;
                float d=width*(1-.76f*u*u);
                Batch(a.team,(end+last)*.5f,Quaternion.FromToRotation(up,segment),
                    new Vector3(d,segment.magnitude*1.7f,d));
                last=end;
            }
        }
    }

    // One round of an automatic: a fat glob in front, smaller ones tumbling after it and loose
    // drops that peel off and fall. Large enough to follow with the eye from the shooter's back.
    void Volley(Vector3 start,Vector3 delta,int team,float time,float width,int tail) {
        Stream(start,delta,team,time,width,width*2.3f,0,.05f);
        Drop(start,team,.075f,width*1.35f,zero);
        for(int j=1;j<=tail;j++) {
            var off=new Vector3(Noise()-.5f,Noise()-.5f,Noise()-.5f)*(width*1.25f);
            float size=width*(.84f-.17f*j+.22f*Noise());
            Stream(start+off*.4f,delta+off,team,time*(1+.06f*j),size,size*1.8f,j*.019f,.05f);
        }
        for(int j=light?1:0;j<2;j++) {
            float t=.2f+.7f*Noise();
            Drop(start+delta*t,team,.3f+.12f*Noise(),width*(.34f+.26f*Noise()),delta/time*.17f+up*(.7f*Noise()),time*t);
        }
    }

    void Puff(Vector3 at,Vector3 axis,int team,int count,float speed,float size,float spread) {
        var turn=Quaternion.FromToRotation(up,axis);
        float angle=Noise()*6;
        for(int i=0;i<count;i++) {
            angle+=2.4f;
            var aside=turn*new Vector3(Cos(angle),0,Sin(angle));
            Drop(at,team,.13f+.12f*Noise(),size*(.55f+.7f*Noise()),(axis*(.6f+.5f*Noise())+aside*spread)*speed);
        }
    }
    void Muzzle(Pilot p,int kit,Vector3 at,Vector3 axis,float power) {
        int team=p.team;
        var side=p.Facing*right;
        switch(kit) {
            case 0 when p.AlternateWeapon:
                Crown(at,axis,team,.43f,.34f,.14f);
                Puff(at,axis,team,light?3:6,4.2f,.15f,.7f);
                break;
            case 0:
                Spark(at,.38f,.045f);
                Crown(at,axis,team,.26f,.2f,.1f);
                Puff(at,axis,team,light?2:3,4,.12f,.32f);
                break;
            case 2:
                for(int i=0;i<(power>=.98f?3:power>=.55f?2:1);i++)
                    Crown(at+axis*(.46f*i),axis,team,.23f+.2f*power-.05f*i,.13f,.14f+.03f*i,.03f*i);
                break;
            case 4:
                Spark(at,.34f,.05f);
                Puff(at,axis,team,light?1:2,5.4f,.085f,.24f);
                break;
            case 5 when p.AlternateWeapon:
                Crown(at,axis,team,.66f,.36f,.17f);
                Crown(at,axis,team,.34f,.52f,.13f,.02f);
                Puff(at,axis,team,light?4:8,4.8f,.14f,.62f);
                break;
            case 5:
                for(int i=-1;i<=1;i++)Crown(at+side*(i*.13f),axis+side*(i*.24f),team,.13f+.12f*power,.18f,.11f);
                break;
            case 6:
                Spark(at,.33f,.04f);
                var turn=Quaternion.FromToRotation(up,axis);
                for(int i=0;i<5;i++) {
                    float a=i*1.2566f+p.shot*.6f;
                    Drop(at,team,.12f,.115f,turn*new Vector3(Cos(a),.35f,Sin(a))*3.1f);
                }
                break;
        }
    }

    void Shot(Pilot p,Vector3 start,Vector3 delta) {
        float distance=delta.magnitude;
        int kit=p.art is CrewPilot?p.kit:0;
        int team=p.team;
        float power=charge[p.id];
        float pace=kits!=null && kit<kits.Length && kits[kit].flight>0?kits[kit].flight:75;
        float time=Clamp(distance/pace,.05f,.36f);
        var facing=p.Facing;
        var side=facing*right;
        var ahead=facing*forward;
        Muzzle(p,kit,start,delta/Max(distance,.001f),power);
        switch(kit) {
            case 1:
                // Wide crest on the first flick, then a low line under the drum.
                bool swing=Dot(p.tip-p.Pos,ahead)>1.62f;
                for(int i=-3;i<=3;i++) {
                    var row=side*(i*.195f);
                    var edge=(swing?p.Pos+ahead*.85f:p.tip)+up*.13f+row;
                    // The sheet leaves the drum halfway up its whip.
                    if(swing)Stream(start+row+up*.36f,p.tip-start-up*.36f+row*1.36f,team,.19f,
                        .31f-.023f*Abs(i),1.16f,.018f,.44f+Noise()*.42f);
                    Drop(edge,team,.16f,.145f,row*1.7f+ahead*1.51f+up*(.34f+Noise()));
                }
                return;
            case 2:
                Stream(start,delta,team,time,.15f+.13f*power,distance*.83f);
                Stream(start,delta,team,time,.085f,distance*.87f,.035f);
                Spray(start,delta.normalized,team,6,2.4f,.09f);
                if(power>=.98f) {
                    // A full line leaves rings of drops along its path.
                    Spark(start+delta.normalized*.2f,.85f,.11f);
                    for(float d=1.6f;d<distance;d+=light?3.4f:2.1f) {
                        float at=d/distance;
                        for(int i=0;i<3;i++) {
                            var push=Quaternion.AngleAxis(Noise()*360,delta)*side*(1.3f+Noise());
                            Drop(start+delta*at,team,.3f,.1f+.08f*Noise(),push,time*at);
                        }
                    }
                }
                break;
            case 3:
                // Marker owns the three payload trajectories. Only draw the
                // sheet leaving the rim here, never a fourth straight shot.
                for(int i=-3;i<=3;i++)
                    Drop(start+side*(i*.058f),team,.17f,.15f+Noise()*.09f,
                        ahead*(3+Noise())+side*(i*.18f)+up*(3+Noise()*2));
                return;
            case 4:
                float phase=p.shot*2.4f;
                var barrel=(side*Cos(phase)+up*Sin(phase))*.081f;
                Volley(start+barrel,delta-barrel,team,time,.23f,2);
                Drop(start,team,.12f,.081f,barrel*24+ahead*4);
                break;
            case 5:
                if(p.AlternateWeapon) {
                    for(int i=-2;i<=2;i++) {
                        float lift=i==0?0:(Abs(i)==2?-.039f:.047f);
                        var fan=Quaternion.AngleAxis(i*8f,up)*delta+up*(distance*lift);
                        Stream(start+side*(i*.072f),fan,team,time,.245f,.66f,0,.102f);
                    }
                    Spray(start,delta.normalized,team,7,3,.105f);
                } else {
                    int span=power<.25f?0:1;
                    for(int i=-span;i<=span;i++) {
                        var fan=Quaternion.AngleAxis(i*Mathf.Lerp(8,1.25f,power),up)*delta;
                        var notch=side*(i*.091f);
                        Stream(start+notch,fan-notch,team,time,.2f,1.5f+power,0,.15f*(1-power));
                        Stream(start+notch,fan-notch,team,time,.076f,.61f,.022f,.15f*(1-power));
                    }
                }
                break;
            case 6:
                // CrewPilot supplies the currently firing hand's muzzle.
                Volley(start,delta,team,time,.235f,2);
                Drop(start,team,.143f,.096f,side*((p.shot&1)==0?2:-2)+ahead*4);
                break;
            case 7:
                Slash(p,start,delta);
                time=arcs[p.id].life;
                break;
            default:
                Volley(start,delta,team,time,.3f,3);
                break;
        }
        var axis=(p.tip-p.Eye).normalized;
        if(Physics.Raycast(p.tip-axis*.29f,axis,out var impact,.43f,1)) {
            bool other=p.art is CrewPilot && p.AlternateWeapon;
            var (wide,tall,last,drops,burst,bead)=kit switch {
                0 when other=>(.76f,.42f,.25f,11,3.2f,.18f),
                2=>(.5f+.42f*power,.55f+.75f*power,.27f,9,4.6f,.14f),
                4=>(.42f,.34f,.18f,5,3.1f,.12f),
                5 when other=>(.95f,.3f,.26f,12,4,.16f),
                5=>(.52f,.66f,.24f,7,3.4f,.13f),
                6=>(.46f,.28f,.2f,7,4.2f,.105f),
                7=>(.8f,.4f,.24f,8,3.8f,.15f),
                _=>(.6f,.5f,.23f,9,3.5f,.15f)
            };
            Crown(impact.point,impact.normal,team,wide,tall,last,time*.9f);
            Spray(impact.point,impact.normal,team,light?(drops+1)/2:drops,burst,bead,time*.92f);
            if(kit==2 && power>=.98f)Spark(impact.point+impact.normal*.25f,.95f,.11f,time);
        }
    }

    void Passage(Pilot p,int id,Chirps audio) {
        var pos=p.Pos;
        bool inFlow=p.form==Form.Flow && p.flight<=0;
        bool crossing=flowing[id]!=inFlow;
        flowing[id]=inFlow;
        // Runs on every peer, so an online player hears both the plunge and the way out.
        if(crossing && p.flight<=0) audio.Play(Cue.Dive,p.Pos,(inFlow?1:.55f)*(p.localView?1:.7f),inFlow?1:1.5f);
        bool climbing=p.form==Form.Climb;
        if(clung[id] && !climbing && p.flight<=0 && Max(p.vertical,p.velocity.y)>1)
            Spray(p.Pos+up*.2f,up,p.team,light?7:12,3.6f,.15f);
        clung[id]=climbing;
        if((p.Hidden && !p.localView) || p.flight>0)return;
        if((crossing || (inFlow && !p.Hidden && swim[id]<=0)) &&
           Physics.Raycast(pos+up*.36f,down,out var floor,.75f,1)) {
            var point=floor.point;var normal=floor.normal;
            if(crossing) {
                // In: a deep plop that throws a wall of ink. Out: a burst that follows the leap.
                Crown(point,normal,p.team,inFlow?.78f:.7f,inFlow?.42f:.62f,.3f);
                if(inFlow)Crown(point,normal,p.team,.4f,.58f,.22f,.03f);
                Spray(point,normal,p.team,inFlow?9:14,inFlow?2.9f:3.8f,.16f);
            }
            if(!inFlow || p.Hidden)return;
            var lateral=ProjectOnPlane(p.velocity,normal);
            float speed=lateral.magnitude;
            if(speed<.1f)return;
            var axis=lateral/speed;
            float gain=Clamp01(speed*.12f);
            if(trail==wakes.Length)trail=0;
            wakes[trail++]=new Wave{
                center=point+normal*.012f,drift=lateral*.16f,rotation=Quaternion.LookRotation(axis,normal),
                radius=.34f+.16f*gain,lift=.09f+.07f*gain,life=.27f,team=p.team
            };
            var side=Cross(normal,axis);
            for(int j=-1;j<=1;j+=2)
                Drop(point+side*(j*.21f),p.team,.23f,.064f+Noise()*.065f,
                    normal*(1.07f+Noise()*1.55f)+side*(j*.97f)-axis*Noise());
            swim[id]=Lerp(.14f,.065f,gain);
        } else if(p.form==Form.Climb && swim[id]<=0) {
            Spray(pos+p.Facing*forward*.26f+up*.29f,down,p.team,3,1.31f,.11f);
            swim[id]=.092f;
        }
    }

    // The drum or the wet bristles come down with their full weight.
    void Slam(Pilot p,CrewPilot tool,Chirps audio) {
        bool drum=p.kit==1;
        audio.Play(Cue.Spray,p.Pos,(p.localView?.85f:.42f)*(drum?1:.8f),Chirps.Shot(12,drum?.92f:1.2f));
        var side=p.Facing*right;
        for(int i=drum?-1:0;i<=(drum?1:0);i++) {
            if(!Physics.Raycast(tool.Muzzle+side*(i*.36f)+up*.6f,down,out var floor,1.7f,1))continue;
            Crown(floor.point,floor.normal,p.team,drum?.5f:.74f,drum?.28f:.42f,.21f,Abs(i)*.012f);
            Spray(floor.point,floor.normal,p.team,light?3:drum?5:9,3.2f,.12f);
        }
    }

    // Feet that come down from a height splash the ink they land in.
    void Touchdown(Pilot p,int id) {
        bool ground=p.grounded || p.form==Form.Climb || p.flight>0;
        if(!ground)peak[id]=stood[id]?p.Pos.y:Max(peak[id],p.Pos.y);
        else if(!stood[id]) {
            float fall=peak[id]-p.Pos.y;
            if(fall>.7f && p.form!=Form.Climb && !p.Hidden && Physics.Raycast(p.Pos+up*.3f,down,out var floor,.8f,1)) {
                float hard=Clamp01(fall/3);
                if(p.ground>0) {
                    Crown(floor.point,floor.normal,p.ground,.6f+.5f*hard,.35f+.5f*hard,.26f);
                    Spray(floor.point,floor.normal,p.ground,5+(int)(7*hard),2.2f+2*hard,.13f);
                }
            }
        }
        stood[id]=ground;
    }

    public void Step(Pilot p,float dt,Chirps audio) {
        int id=p.id;
        if(downs[id]!=p.downs) {
            downs[id]=p.downs;
            Burst(p);
        }
        if(!p.Alive || p.left) {flowing[id]=clung[id]=false;return;}
        if(p.flash>flash[id]+.025f && !p.Hidden) {
            Spray(p.Eye,up,3-p.team,light?6:10,3.4f,.19f);
            Spark(p.Eye+up*.05f,.75f,.085f);
        }
        Touchdown(p,id);
        flash[id]=p.flash;
        if(shots[id]!=p.shot) {
            shots[id]=p.shot;
            var start=p.art is Machine enemy && enemy.muzzle?enemy.muzzle.position:
                p.art is CrewPilot player?player.Muzzle:p.Eye+p.Facing*new Vector3(.32f,-.22f,.72f);
            Vector3 delta=p.tip-start;
            if(delta.sqrMagnitude<1700 && delta.sqrMagnitude>.04f) {
                Shot(p,start,delta);
                Splash(p.kit==3 && p.art is CrewPilot?start:p.tip,p.team,5,2,p.kit==3 || kits==null || kits[p.kit].flight<=0?0:delta.magnitude/kits[p.kit].flight);
            } else if(delta.sqrMagnitude<=.04f && p.kit==1 && p.art is CrewPilot)Shot(p,start,delta);
            Splash(start,p.team,3,1.4f);
        }
        if(p.art is CrewPilot hands) {
            if(hands.Struck)Slam(p,hands,audio);
            if(clicks[id]!=hands.Clicks) {
                clicks[id]=hands.Clicks;
                if(p.kit==4 || p.kit==2)audio.Play(Cue.Spray,p.Pos,(p.localView?.42f:.16f)*(p.kit==2?.55f:1),
                    Chirps.Shot(13,(p.kit==2?1.35f:.72f)+.75f*hands.Pace));
            }
            if(p.kit==5 && !p.AlternateWeapon && p.charge>0 && charge[id]<=0)
                audio.Play(Cue.Spray,p.Pos,p.localView?.5f:.18f,Chirps.Shot(14));
        }
        charge[id]=Clamp01(p.charge);
        step[id]-=dt;swim[id]-=dt;drip[id]-=dt;
        if(drip[id]<0 && !p.firing && !p.Diving && p.art is CrewPilot hot && hot.Warmth>.3f) {
            Drop(hot.Muzzle,p.team,.42f,.045f+.045f*Noise(),down*(.1f+.4f*Noise()));
            drip[id]=.1f+.12f*Noise();
        }
        Tumbled(p,id);
        Passage(p,id,audio);
        bool footfall=!p.Diving && p.art is CrewPilot pilot && pilot.Motion.Stepped;
        bool timed=p.Diving || p.art is not CrewPilot;
        if(step[id]<0 && (footfall || timed && p.velocity.sqrMagnitude>2) && (p.grounded || p.form==Form.Climb)) {
            float gain=p.Diving?.42f:.29f;
            audio.Play(p.Diving?Cue.Flow:Cue.Step,p.Pos,gain);
            step[id]=p.Diving?.218f:footfall?.125f:.31f;
            if(footfall && p.ground>0)Spray(p.Pos,up,p.ground,3,1.34f,.087f);
        }
    }

    void Batch(int team,Vector3 point,Quaternion rotation,Vector3 scale) {
        matrices[team-1][buckets[team-1]++]=Matrix4x4.TRS(point,rotation,scale);
    }

    void Draw(Mesh shape) {
        for(int i=0;i<2;i++) if(buckets[i]>0) {
            var parameters=new RenderParams(inks[i]){shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false};
            Graphics.RenderMeshInstanced(parameters,shape,0,matrices[i],buckets[i]);
            buckets[i]=0;
        }
    }

    void Roll(Wave[] waves,bool split,float dt) {
        for(int i=0;i<waves.Length;i++) {
            ref var wave=ref waves[i];
            if(wave.age>=wave.life)continue;
            wave.age+=dt;
            if(wave.age<0 || wave.age>=wave.life)continue;
            float t=wave.age/wave.life;
            float outwards=1-(1-t)*(1-t);
            float span=wave.radius*(split?.66f+outwards*.72f:.16f+.84f*outwards);
            // Sheets fall back through the surface they came from. Pressing them flat instead
            // would leave a pale ring lying on the floor.
            float rise=wave.lift*(1-.3f*t)*(split?1.08f:Clamp01(.21f+t*5.4f));
            float sink=SmoothStep(0,1,(t-.28f)/.72f)*1.3f*rise;
            var point=wave.center+wave.drift*wave.age-wave.rotation*up*sink;
            Batch(wave.team,point,wave.rotation,new Vector3(span,rise,split?wave.radius:span));
        }
        Draw(split?wake:hoop);
    }

    public void Render(float dt,Transform eye) {
        light=Preferences.Light;
        for(int i=0;i<beads.Length;i++) {
            ref var b=ref beads[i];
            if(b.age>=b.life)continue;
            b.age+=dt;
            if(b.age<0 || b.age>=b.life)continue;
            float t=b.age/b.life,diameter=b.width;
            Vector3 point=b.origin+b.age*b.velocity;
            Vector3 speed=b.velocity;
            float length;
            if(i<Loose) {
                point.y-=9*b.age*b.age;
                speed.y-=18*b.age;
                diameter*=Clamp01((1-t)*2.54f);
                length=diameter*(1+Min(speed.sqrMagnitude*.036f,2.6f));
            } else {
                point.y+=4*b.loft*t*(1-t);
                speed.y+=4*b.loft*(1-2*t)/b.life;
                if(speed.sqrMagnitude<.0001f)continue;
                length=Min(b.length,2*t*b.velocity.magnitude*b.life);
                diameter*=Clamp01((1-t)*7);
                // Put the rounded nose at the ballistic tip and let the tail stream behind.
                point-=speed*(length*.49f/speed.magnitude);
            }
            var align=Quaternion.FromToRotation(up,speed);
            Batch(b.team,point,align,new Vector3(diameter,Max(length,.001f),diameter));
        }
        Draw(bead);
        Blades(dt);
        Draw(bead);
        Roll(crowns,false,dt);Roll(wakes,true,dt);
        int lit=0;
        for(int i=0;i<flashes.Length;i++) {
            ref var f=ref flashes[i];
            if(f.age>=f.life)continue;
            f.age+=dt;
            if(f.age<0 || f.age>=f.life)continue;
            float t=f.age/f.life,size=f.size*(.45f+.55f*Min(1,t*5))*(1-t*t);
            stars[lit++]=Matrix4x4.TRS(f.at-eye.forward*.25f,eye.rotation*Quaternion.Euler(0,0,f.turn),new Vector3(size,size,size));
        }
        if(lit>0)Graphics.RenderMeshInstanced(new RenderParams(glow){shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false},star,0,stars,lit);
    }
    public void Dispose() {
        Object.Destroy(hoop);Object.Destroy(bead);Object.Destroy(wake);Object.Destroy(star);Object.Destroy(glow);
        foreach(var ink in inks)Object.Destroy(ink);
        Scrap();
    }
}
