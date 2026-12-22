using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Mathf;
using static UnityEngine.Vector3;

// The big pictures of the ultimates and thrown skills, drawn on every peer from the same list of feats.
public sealed partial class Splashes {
    public System.Action<int,Vector3,float> sing;
    Mesh shell,spout,moon,barrel,dome;
    readonly List<Mesh> swells=new();
    Material veil,puff;
    Vector3 lens;
    readonly MaterialPropertyBlock look=new();
    static readonly int TintID=Shader.PropertyToID("_Tint"),LookID=Shader.PropertyToID("_Look");
    int swell;
    readonly float[] guarded=new float[8],reel=new float[8],guardHit=new float[8];
    readonly int[] bumped=new int[8];
    void Craft() {
        shell=FluidMesh.Shell();spout=FluidMesh.Spout();moon=FluidMesh.Moon();barrel=FluidMesh.Barrel();dome=FluidMesh.Dome();
        veil=new Material(Resources.Load<Shader>("Veil"));
        puff=new Material(veil);puff.SetFloat("_Cull",2);
    }
    void Scrap() {
        foreach(var m in new[]{shell,spout,moon,barrel,dome}) Object.Destroy(m);
        foreach(var m in swells) Object.Destroy(m);
        Object.Destroy(veil);Object.Destroy(puff);
    }

    public void Glint(Vector3 at,float size,float life)=>Spark(at,size,life);
    public void Smack(Vector3 at,Vector3 normal,int team) {
        Crown(at,normal,team,.95f,.7f,.26f);Spray(at+normal*.1f,normal,team,light?5:10,5,.19f);
    }
    // The moment the gauge is spent.
    public void Flourish(Pilot p) {
        var at=p.Pos+up*.06f;
        Crown(at,up,p.team,1.75f,.62f,.40f);Crown(at,up,p.team,1.1f,.95f,.30f,.05f);
        Globs(at+up*.2f,up,p.team,light?7:12,5.6f,.22f);
        for(int i=0;i<5;i++) Spark(p.Eye+new Vector3(Cos(i*1.257f),.25f+.3f*Noise(),Sin(i*1.257f))*.8f,.7f,.24f,.05f*i);
    }
    public void Firework(Vector3 at,int team,float extent) {
        var middle=at+up*.8f;
        sing?.Invoke(Chirps.Firework,at,.8f);
        int petals=light?16:30;
        for(int i=0;i<petals;i++) {
            float y=1-1.25f*(i+.5f)/petals,r=Sqrt(Max(0,1-y*y)),a=i*2.4f;
            var d=new Vector3(Cos(a)*r,y,Sin(a)*r);
            // Each petal is a comet with a glint at its head that burns out late.
            Stream(middle+d*.3f,d*(extent*(1.15f+.25f*Noise()))-up*.5f,team,.5f+.1f*Noise(),.2f,1.5f,.02f,.45f);
            if(i%2==0) for(int j=1;j<4;j++) Spark(middle+d*(extent*.42f*j),.8f-.13f*j,.15f,.07f*j+.03f*Noise());
            else Drop(middle,team,.7f+.25f*Noise(),.15f+.1f*Noise(),d*(extent*(1.9f+Noise()))+up*1.5f);
        }
        Spark(middle,2.8f*extent,.17f);Spark(middle,1.7f*extent,.2f,.07f);
    }
    // A ring on the floor where something is about to land.
    public void Ring(Vector3 at,int team,float radius,float t) {
        float r=radius*(1.12f-.24f*t)*(1+.03f*Sin(t*40));
        Graphics.RenderMesh(Ink(team),hoop,0,Matrix4x4.TRS(at+up*.02f,Quaternion.Euler(0,t*70,0),new Vector3(r,.13f+.07f*t,r)));
    }
    RenderParams Ink(int team)=>new(inks[team-1]){shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off,receiveShadows=false};
    void Haze(Mesh mesh,Matrix4x4 where,int team,float kind,float fade,float hit,float clock) {
        var c=inks[team-1].GetColor("_BaseColor");
        look.SetColor(TintID,c);look.SetVector(LookID,new Vector4(kind,fade,hit,clock));
        Graphics.RenderMesh(new RenderParams(kind==2?puff:veil){matProps=look,shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off,receiveShadows=false},mesh,0,where);
    }
    void Cloud(Vector3 at,float radius,float height,int team,float fade,float clock,int count) {
        for(int i=0;i<count;i++) {
            float a=i*2.4f+clock*.12f,r=radius*Sqrt((i+.3f)/count)*.86f,size=radius*(.52f+.16f*Sin(i*1.9f+clock*1.3f))*(.6f+.4f*fade);
            var p=at+new Vector3(Cos(a)*r,height*(.45f+.4f*Sin(i*2.7f+clock)),Sin(a)*r);
            float clear=fade*Clamp01(((p-lens).magnitude-size)/(size*.8f));
            if(clear>.02f) Haze(dome,Matrix4x4.TRS(p,Quaternion.identity,new Vector3(size,size*.72f,size)),team,2,clear,0,clock);
        }
    }
    // Streaks on a loop, each pass at another spot: a dense shower without a single live particle.
    void Rain(Vector3 at,float radius,float height,int team,float clock,int count,float pace,float fade) {
        for(int i=0;i<count;i++) {
            float run=clock*pace*(.85f+.3f*Frac(i*.713f))+i*.618034f;int pass=FloorToInt(run);float t=run-pass;
            float a=6.2832f*Frac(i*.7548f+pass*.3819f),r=radius*Sqrt(Frac(i*.5698f+pass*.7321f));
            float wide=(.07f+.06f*Frac(i*.317f))*fade,length=height*.2f*Clamp01(t*5)*Clamp01((1-t)*9);
            if(length<.02f) continue;
            Batch(team,at+new Vector3(Cos(a)*r,height*(1-t),Sin(a)*r),flipped,new Vector3(wide,length,wide));
        }
        Draw(bead);
    }
    static readonly Quaternion flipped=Quaternion.Euler(180,0,0);
    static float Frac(float x)=>x-Floor(x);
    static float Out(float t) {t=Clamp01(t)-1;return 1+2.6f*t*t*t+1.6f*t*t;}
    static Vector3 Arc(Feat f,float t,float lift)=>Lerp(f.from,f.at,t)+up*(lift*t*(1-t));
    void Prop(Feat f,string id,Vector3 at,Quaternion turn,Vector3 size) {
        if(!f.prop) f.prop=CastRig.Load(id,null,Pigment(f.owner.team));
        f.prop.SetPositionAndRotation(at,turn);f.prop.localScale=size;
    }
    bool First(Feat f) {if(f.heard) return false;return f.heard=true;}

    public void Show(Feat f,float dt,int home,Transform eye,Rules cfg) {
        var p=f.owner;int team=p.team;float age=f.age;lens=eye.position;
        switch(f.kind) {
            case Deed.Shower: {
                var u=cfg.ults[0];
                if(First(f)) sing?.Invoke(Chirps.Thunder,f.at,1);
                float fade=Clamp01(age/.3f)*Clamp01((f.life-age)/.5f);
                Cloud(f.at+up*6.3f,u.width+1.5f,.8f,team,fade,age,light?8:13);
                if(age<u.wind+.12f*u.count) Ring(f.at,team,u.width+1.2f,age/(u.wind+.12f*u.count));
                Rain(f.at,u.width+1.1f,5.9f,team,age,light?70:170,1.7f,fade);
                f.seen+=dt*(light?7:16)*(age>u.wind?1:0);
                while(f.seen>1) {
                    f.seen--;
                    float a=Noise()*6.283f,r=(u.width+1)*Sqrt(Noise());
                    var top=f.at+new Vector3(Cos(a)*r,5,Sin(a)*r);
                    if(Physics.Raycast(top,down,out var floor,12,1)) Crown(floor.point,floor.normal,team,.3f+.25f*Noise(),.4f,.24f);
                }
                break;
            }
            case Deed.Surge: {
                if(First(f)) sing?.Invoke(Chirps.Surge,f.at,1);
                Swell(f,cfg.ults[1],dt);break;
            }
            case Deed.Whale: Whale(f,cfg.ults[2],dt);break;
            case Deed.Spout: {
                var u=cfg.ults[3];
                if(age<u.wind) {
                    float t=age/u.wind;var at=Arc(f,t,9);
                    float w=.34f+.05f*Sin(age*40);
                    Graphics.RenderMesh(Ink(team),bead,0,Matrix4x4.TRS(at,Quaternion.Euler(age*500,age*300,0),new Vector3(w*1.7f,w*1.9f,w*1.7f)));
                    Trail(at,team,.2f);Ring(f.at,team,u.radius,t);
                    break;
                }
                if(First(f)) sing?.Invoke(Chirps.Spout,f.at,1);
                float grown=Out((age-u.wind)/.4f),shut=SmoothStep(0,1,(f.life-age)/.3f),wide=u.radius*grown*(.35f+.65f*shut);
                Graphics.RenderMesh(Ink(team),spout,0,Matrix4x4.TRS(f.at+up*.02f,Quaternion.Euler(0,-age*430,0),new Vector3(wide,4.1f*grown*(1.25f-.25f*shut),wide)));
                f.seen+=dt*(light?22:46);
                while(f.seen>1) {
                    f.seen--;
                    float a=Noise()*6.283f,r=u.radius*(.35f+.65f*Noise());
                    var o=new Vector3(Cos(a),0,Sin(a));
                    Drop(f.at+o*r+up*(.12f+.5f*Noise()),team,.42f,.12f+.13f*Noise(),Cross(o,up)*6.5f-o*3.4f+up*(1.6f+2.2f*Noise()));
                }
                break;
            }
            case Deed.Conch: {
                var u=cfg.ults[4];
                if(First(f)) {
                    sing?.Invoke(Chirps.Conch,f.at,1);Crown(f.at,up,team,u.radius*1.1f,1.3f,.42f);
                }
                float open=Out(age/.36f),end=f.ended>=0?1-Clamp01((age-f.ended)/.22f):Clamp01((f.life-age)/.3f);
                float hit=Clamp01(1-(age-f.hitAt)/.24f),s=u.radius*(open+.02f*hit)*(.86f+.14f*end);
                Haze(dome,Matrix4x4.TRS(f.at,Quaternion.identity,new Vector3(s,s*(.94f+.1f*(1-end)),s)),team,0,end*Clamp01(age/.1f),hit,age);
                // The crest is for those who look at the fort; from inside it would only cover the score.
                float crestSize=1.35f*open*end*Clamp01((eye.position-f.at).magnitude/u.radius-1.35f);
                if(crestSize>.02f) Graphics.RenderMesh(Ink(team),shell,0,Matrix4x4.TRS(f.at+up*(s+.5f*crestSize+.07f*Sin(age*2.4f)),Quaternion.Euler(0,age*70,0),one*crestSize));
                Graphics.RenderMesh(Ink(team),hoop,0,Matrix4x4.TRS(f.at+up*.01f,Quaternion.Euler(0,age*18,0),new Vector3(s,.2f*end,s)));
                if(f.ended>=0 && f.seen==0) {f.seen=1;Globs(f.at+up*2,up,team,light?9:18,7,.26f);}
                break;
            }
            case Deed.Rockets: {
                var u=cfg.ults[5];
                if(!First(f)) break;
                sing?.Invoke(Chirps.Rocket,f.at,1);
                for(int i=0;i<u.count;i++) {
                    float a=i*1.257f+.4f;var o=new Vector3(Cos(a),0,Sin(a));
                    Stream(p.Pos+up*1.1f+o*.3f,o*3.4f+up*17,team,.62f,.27f,2.6f,.1f+.075f*i);
                    for(int j=0;j<6;j++) Spark(p.Pos+up*(1.4f+2.5f*j)+o*(.3f+.5f*j),.55f,.13f,.1f+.075f*i+.09f*j);
                }
                break;
            }
            case Deed.Shell: Tumbler(f,cfg.ults[6],dt);break;
            case Deed.Dance: {
                if(First(f)) sing?.Invoke(Chirps.Moon,p.Pos,.8f);
                f.seen+=dt*(light?9:18);
                while(f.seen>1) {
                    f.seen--;float a=age*7+Noise()*2;
                    Drop(p.Pos+new Vector3(Cos(a)*.75f,.2f+1.1f*Noise(),Sin(a)*.75f),team,.36f,.1f+.07f*Noise(),up*(2.2f+Noise())+new Vector3(-Sin(a),0,Cos(a))*2);
                }
                break;
            }
            case Deed.Sticker: {
                var s=cfg.subs[2];
                if(age<s.time) {
                    float t=age/s.time;Prop(f,"sticky-bomb",Arc(f,t,3.4f),Quaternion.Euler(age*560,age*220,0),one*.4f);Trail(f.prop.position,team,.1f);break;
                }
                if(First(f)) {sing?.Invoke(Chirps.Stick,f.at,.9f);Spray(f.at,f.normal,team,6,3,.12f);f.beat=0;}
                float fuse=(age-s.time)/s.wind,squash=Exp(-9*(age-s.time))*Cos(34*(age-s.time)),pulse=.16f*fuse*Sin(28*fuse*fuse*3.4f+age*9);
                if((f.beat-=dt)<=0) {f.beat=Lerp(.26f,.07f,fuse);sing?.Invoke(Chirps.Beep,f.at,.35f+.4f*fuse);Spark(f.at+f.normal*.3f,.32f+.4f*fuse,.07f);}
                Prop(f,"sticky-bomb",f.at,Quaternion.FromToRotation(up,f.normal),new Vector3(1+.4f*squash+pulse,1-.5f*squash+pulse,1+.4f*squash+pulse)*.42f);
                Ring(f.at-f.normal*.04f,team,s.radius*.94f,fuse);
                break;
            }
            case Deed.Mine: {
                var s=cfg.subs[3];
                bool mine=team==home;
                if(age<s.time) {Prop(f,"mine",Arc(f,age/s.time,4),Quaternion.Euler(0,age*700,0),one*.4f);break;}
                if(First(f)) sing?.Invoke(Chirps.Stick,f.at,.5f);
                float set=age-s.time,sunk=SmoothStep(0,1,(set-.15f)/s.wind),near=mine?1:Clamp01(2.4f-(eye.position-f.at).magnitude*.24f);
                float jump=f.ended>=0?Sin(Clamp01((age-f.ended)/.32f)*2.4f):0;
                if(f.ended>=0 && f.seen>=0) {f.seen=-99;sing?.Invoke(Chirps.Beep,f.at,1);Spark(f.at+up*.5f,1.1f,.2f);}
                Prop(f,"mine",f.at+up*(.10f-.075f*sunk+.75f*jump),Quaternion.Euler(0,set*40*(1-sunk)+jump*300,0),one*(.42f+.14f*jump));
                bool seen=f.ended>=0 || sunk<1 || near>.02f;
                if(f.prop.gameObject.activeSelf!=seen) f.prop.gameObject.SetActive(seen);
                if(f.ended<0 && sunk>=1 && (f.beat-=dt)<=0 && seen) {f.beat=1.1f;Spark(f.at+up*.24f,.26f+.2f*near,.12f);}
                break;
            }
            case Deed.Mist: {
                var s=cfg.subs[4];
                if(age<s.time) {Prop(f,"smoke-canister",Arc(f,age/s.time,12),Quaternion.Euler(age*620,0,age*330),one*.44f);Trail(f.prop.position,team,.12f);break;}
                if(First(f)) {sing?.Invoke(Chirps.Mist,f.at,.9f);Crown(f.at,up,team,1.6f,.8f,.34f);Spray(f.at,up,team,light?8:16,5,.2f);}
                float t=age-s.time,fade=Clamp01(t/.35f)*Clamp01((f.life-age)/.7f);
                Prop(f,"smoke-canister",f.at+up*.18f,Quaternion.Euler(90,t*900*Exp(-2*t),0),one*(.44f*Clamp01((f.life-age)*3)));
                Cloud(f.at-up*.45f,s.radius,1.5f,team,fade,age,light?9:15);
                Rain(f.at,s.radius*.92f,1.9f,team,age,light?22:50,1.9f,fade);
                break;
            }
            case Deed.Moon: {
                var u=cfg.ults[7];var dir=f.from;
                if(First(f)) sing?.Invoke(Chirps.Moon,f.at,.55f);
                float t=age/(u.reach/u.speed),fade=Clamp01(age/.05f)*Clamp01((1-t)*5);
                var at=f.at+dir*(u.speed*age);
                var turn=LookRotationSafe(dir)*Quaternion.Euler(0,0,(f.id&1)==0?24:-24);
                Graphics.RenderMesh(Ink(team),moon,0,Matrix4x4.TRS(at,turn,new Vector3(u.width*(.8f+.25f*t),1.5f*fade,u.width)*Max(.05f,fade)));
                f.seen+=dt*(light?18:40);
                while(f.seen>1) {
                    f.seen--;float s=Noise()*2-1;
                    Drop(at+turn*new Vector3(s*u.width,0,-.35f*s*s),team,.3f,.12f+.09f*Noise(),dir*5+up*(.8f*Noise()));
                }
                break;
            }
        }
    }
    static Quaternion LookRotationSafe(Vector3 d)=>d.sqrMagnitude>.0001f?Quaternion.LookRotation(d):Quaternion.identity;

    // The wave is one sheet laid over the ground its lanes have found, so it climbs steps and thins out beside walls.
    static readonly Vector2[] crest={new(-1.55f,-.05f),new(-1.12f,.17f),new(-.72f,.47f),new(-.36f,.80f),new(0,.99f),new(.34f,1.03f),new(.60f,.88f),
        new(.62f,.76f),new(.40f,.78f),new(.17f,.64f),new(.05f,.40f),new(.09f,.18f),new(.36f,-.05f)};
    const int Across=33;
    static readonly Vector3[] sheet=new Vector3[Across*13];
    static readonly Color32[] froth=new Color32[Across*13];
    static int[] weave;
    readonly float[] lanes=new float[7],floors=new float[7];
    void Swell(Feat f,Skill u,float dt) {
        if(weave==null) {
            int at=0;weave=new int[(Across-1)*12*6];
            for(int i=0;i<Across-1;i++) for(int j=0;j<12;j++) {
                int a=i*13+j,b=a+13;
                weave[at++]=a;weave[at++]=a+1;weave[at++]=b;weave[at++]=b;weave[at++]=a+1;weave[at++]=b+1;
            }
        }
        while(swells.Count<=swell) {var m=new Mesh{name="Big wave"};m.MarkDynamic();swells.Add(m);}
        var mesh=swells[swell++];
        var dir=f.from;var side=Cross(up,dir);
        float t=Max(0,f.age-u.wind),far=u.speed*t,rise=Out(f.age/Max(.01f,u.wind+.12f)),fall=Clamp01((f.life-f.age)/.3f);
        for(int i=0;i<7;i++) {
            floors[i]=f.lane[i].y;
            lanes[i]=(f.shut&1<<i)!=0?0:1;
        }
        var origin=f.at+dir*(far-.25f);origin.y=0;
        float height=2.35f*rise*fall;
        for(int i=0;i<Across;i++) {
            float s=-1+2f*i/(Across-1),lane=(s+1)*3;int a=Min(5,(int)lane);float mix=SmoothStep(0,1,lane-a);
            float ground=Mathf.Lerp(floors[a],floors[a+1],mix),open=Mathf.Lerp(lanes[a],lanes[a+1],mix);
            float h=height*(1-.3f*s*s)*(1+.09f*Sin(8*s+f.age*9)+.05f*Sin(19*s-f.age*13))*SmoothStep(0,1,(1-Abs(s))*5)*open;
            float lean=.12f*Sin(5*s+f.age*6)-.55f*s*s;
            for(int j=0;j<13;j++) {
                var c=crest[j];
                var at=origin+side*(s*(u.width+.55f))+dir*((c.x+.16f*Sin(f.age*8+s*4)*c.y)*(1.05f+.25f*h)*Min(1,h*2)+lean);
                at.y=ground+c.y*h;
                sheet[i*13+j]=at;
                // Whipped lip, and streaks that slide up the back.
                float lip=j is >=5 and <=8?1:j==4?.5f+.5f*Sin(23*s+f.age*11):j>=11?.45f:0;
                float streak=j is >=1 and <=3?Clamp01(3*Sin(15*s+3.1f*Sin(5*s+f.age*2)+j*.9f-f.age*7)-2.35f):0;
                froth[i*13+j]=new Color32((byte)(140+110*Clamp01(c.y)),(byte)(70*Clamp01(c.y)),(byte)(255*Clamp01(Max(lip,streak*.8f))),255);
            }
        }
        mesh.SetVertices(sheet);mesh.SetColors(froth);if(mesh.GetIndexCount(0)==0) mesh.SetTriangles(weave,0);
        mesh.RecalculateNormals();mesh.RecalculateBounds();
        Graphics.RenderMesh(Ink(f.owner.team),mesh,0,Matrix4x4.identity);
        f.seen+=dt*(light?50:120);
        while(f.seen>1) {
            f.seen--;float s=Noise()*2-1;int a=Clamp(RoundToInt((s+1)*3),0,6);
            if(lanes[a]==0) continue;
            var lip=origin+side*(s*u.width)+dir*.65f;lip.y=floors[a]+height*(.86f-.28f*s*s);
            if((spark&1)==0 && Noise()<.12f) Spark(lip+up*.2f,.4f,.1f);
            Drop(lip,f.owner.team,.4f,.13f+.15f*Noise(),dir*(u.speed*.8f+2*Noise())+up*(2.4f*Noise()+.4f)+side*(Noise()-.5f)*2);
        }
    }

    void Whale(Feat f,Skill u,float dt) {
        var p=f.owner;int team=p.team;
        var from=p.art is CrewPilot tool?tool.Muzzle:p.Eye+p.Facing*new Vector3(.25f,-.1f,.6f);
        var dir=p.Aim*forward;
        if(f.age<u.wind) {
            if(First(f)) sing?.Invoke(Chirps.Whale,p.Pos,1);
            float t=f.age/u.wind,ball=.12f+.62f*t*t;
            Graphics.RenderMesh(Ink(team),bead,0,Matrix4x4.TRS(from+dir*ball*.4f,Quaternion.Euler(f.age*700,f.age*430,0),one*ball*(1+.1f*Sin(f.age*60))));
            f.seen+=dt*60;
            while(f.seen>1) {f.seen--;var o=new Vector3(Noise()-.5f,Noise()-.5f,Noise()-.5f).normalized;Drop(from+o*1.5f,team,.2f,.12f,-o*6.5f+up*1.4f);}
            return;
        }
        float reach=u.reach;var start=p.Eye;
        var goal=Physics.Raycast(start,dir,out var hit,reach,1)?hit.point:start+dir*reach;
        if((p.tip-start).magnitude+.8f<(goal-start).magnitude && Dot((p.tip-start).normalized,dir)>.985f) goal=start+dir*(p.tip-start).magnitude;
        var path=goal-from;float length=path.magnitude;if(length<.05f) return;
        path/=length;
        float full=Clamp01((f.age-u.wind)/.09f)*Clamp01((f.life-f.age)/.16f),wide=u.width*1.05f*full;
        length*=Clamp01((f.age-u.wind)/.12f+.15f);
        var turn=Quaternion.FromToRotation(up,path);
        const float Link=1.35f;
        float slide=Repeat(f.age*24,Link);
        for(float d=slide-Link;d<length;d+=Link) {
            float a=Max(0,d),b=Min(length,d+Link*1.12f);
            if(b-a<.03f) continue;
            float swellAt=1+.14f*Sin(d*2.1f-f.age*31),nose=Clamp01(.44f+a*.16f);
            Batch(team,from+path*((a+b)*.5f),turn*Quaternion.Euler(0,d*77+f.age*260,0),new Vector3(wide*swellAt*nose,b-a,wide*swellAt*nose));
        }
        Draw(barrel);
        // Shock rings race down the jet, and a ball keeps boiling at its mouth.
        for(float d=Repeat(f.age*19,2.6f);d<length;d+=2.6f) {
            float open=Clamp01(d*.16f+.44f);
            Batch(team,from+path*d,turn*Quaternion.Euler(0,d*50,0),new Vector3(wide*1.5f*open,.5f,wide*1.5f*open));
        }
        Draw(hoop);
        float boil=.62f*full*(1+.12f*Sin(f.age*57));
        Batch(team,from+path*.1f,Quaternion.Euler(f.age*900,f.age*610,0),one*boil);
        Draw(bead);
        f.seen+=dt*(light?32:74);
        var across=Cross(path,up).normalized;
        while(f.seen>1) {
            f.seen--;
            float a=Noise()*6.283f,d=length*Noise();
            var o=across*Cos(a)+Cross(across,path)*Sin(a);
            Stream(from+path*d+o*wide*1.15f,path*5+o*(.8f*Noise()),team,.2f,.13f+.09f*Noise(),1.1f);
        }
        if((f.hitAt-=dt)<0) {
            f.hitAt=.055f;
            var normal=hit.collider?hit.normal:-path;
            Crown(goal,normal,team,1.5f+.5f*Noise(),1.1f,.22f);Spray(goal+normal*.15f,normal,team,light?4:9,8,.28f);
            Spark(from+path*.3f,.95f+.3f*Noise(),.06f);Crown(from+path*.35f,path,team,.62f,.4f,.1f);
        }
    }

    void Tumbler(Feat f,Skill u,float dt) {
        var p=f.owner;int id=p.id&7,team=p.team;
        if(First(f)) {sing?.Invoke(Chirps.Whirl,p.Pos,1);reel[id]=0;bumped[id]=p.bumps;}
        if(f.age<u.wind) return;
        var flat=ProjectOnPlane(p.velocity,up);float speed=flat.magnitude;
        var ahead=speed>.6f?flat/speed:p.Facing*forward;
        reel[id]+=(speed+2)*dt*(180/PI)/.62f;
        float t=f.age-u.wind,grow=Out(t/.22f),bump=p.bumps!=bumped[id]?1:0;
        if(bump>0) {
            bumped[id]=p.bumps;f.beat=.0f;sing?.Invoke(Chirps.Boing,p.Pos,1);
            Smack(p.Pos+up*.6f-ahead*.4f,ahead,team);Spark(p.Pos+up*.7f-ahead*.5f,1.5f,.12f);
        }
        float hop=.06f*Abs(Sin(f.age*17));
        var at=p.Pos+up*(.63f+hop);
        Graphics.RenderMesh(Ink(team),shell,0,Matrix4x4.TRS(at,Quaternion.LookRotation(ahead)*Quaternion.Euler(0,0,-6*Sin(f.age*5))*Quaternion.Euler(reel[id],0,0),
            new Vector3(1.32f,1.32f*(1+.05f*Sin(f.age*30)),1.32f)*grow));
        f.seen+=dt*(light?26:60);
        // The shell is drawn from the feat's own spare clock, never from the one that paints.
        var side=Cross(up,ahead);
        while(f.seen>1) {
            f.seen--;float s=Noise()<.5f?-1:1;
            Drop(p.Pos+side*(s*.36f)+up*.1f-ahead*.2f,team,.4f,.15f+.13f*Noise(),-ahead*(2+3*Noise())+side*(s*(1.6f+2*Noise()))+up*(2+2.6f*Noise()));
        }
        if(trail==wakes.Length) trail=0;
        if(speed>3 && Time.frameCount%3==0) wakes[trail++]=new Wave{center=p.Pos+up*.012f,drift=ahead*1.4f,rotation=Quaternion.LookRotation(ahead),radius=.62f,lift=.3f,life=.3f,team=team};
    }

    readonly bool[] rolls=new bool[8];
    void Tumbled(Pilot p,int id) {
        bool now=p.form==Form.Tumble;
        if(now==rolls[id]) return;
        rolls[id]=now;
        var way=ProjectOnPlane(p.velocity,up);way=way.sqrMagnitude>.2f?way.normalized:p.Facing*forward;
        var at=p.Pos+up*.05f;
        if(now) {
            sing?.Invoke(Chirps.Roll,p.Pos,p.localView?1:.6f);
            Spray(at+up*.15f,(up*.7f-way).normalized,p.team,light?6:12,5.2f,.18f);Crown(at,up,p.team,.95f,.42f,.24f);
        } else {Spray(at+up*.1f,(up*.5f+way).normalized,p.team,light?4:7,3.6f,.14f);Crown(at,up,p.team,.7f,.26f,.2f);}
        for(int i=0;i<4;i++) wakes[(trail=(trail+1)%wakes.Length)]=new Wave{center=at-way*(.28f*i),drift=way*(now?-1.6f:.8f),rotation=Quaternion.LookRotation(way),radius=.42f+.08f*i,lift=.2f,life=.24f+.03f*i,team=p.team};
    }

    // The parasol's guard, for whoever holds one open.
    public void Guard(Pilot p,float dt) {
        int id=p.id&7;
        bool open=p.kit==5 && p.AlternateWeapon && p.firing && p.guard>0 && p.Alive;
        if(p.guard<guarded[id]-.004f) {
            guardHit[id]=1;
            var at=p.Eye+p.Facing*new Vector3(0,-.2f,1);
            sing?.Invoke(Chirps.Guard,at,.8f);Spark(at,.8f,.09f);
            if(p.guard<=0) {Spray(at,p.Facing*forward,p.team,light?9:18,5,.2f);Crown(at,p.Facing*forward,p.team,1.1f,.6f,.3f);}
        }
        guarded[id]=p.guard;guardHit[id]=Max(0,guardHit[id]-dt*5);
        if(!open) return;
        var middle=p.Eye+p.Aim*new Vector3(0,-.22f,.42f);
        float s=1.02f+.05f*guardHit[id];
        Haze(dome,Matrix4x4.TRS(middle,p.Aim*Quaternion.Euler(90,0,0),new Vector3(s,.62f,s)),p.team,1,.35f+.65f*p.guard,guardHit[id],Time.time);
    }
    public void Settle()=>swell=0;
}
