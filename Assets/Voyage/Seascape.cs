using UnityEngine;
using static UnityEngine.Vector3;
using static EnamelMesh;

internal static partial class IslandArt {
    // Keep the horizon outside play. All default silhouettes share a single draw.
    public static void Scenery(Transform parent,Passage route) {
        var m=new EnamelMesh();
        int theme=route.id;
        SunMap.Bake(parent);
        District(parent,theme+4);
        int accent=theme switch {1=>0xf79839,2=>0xff5c83,3=>0x65f3d9,4=>0xffb43b,5=>0xff6558,_=>teal};
        var rng=new System.Random(237+theme*91);
        float R(float a,float b)=>a+(b-a)*(float)rng.NextDouble();
        bool Import(string id,Vector3 p,float yaw=0)=>Use(id,parent,p,Color.white,yaw);
        void Reef(Vector3 pos,float radius) {
            var core=pos+up*.42f;
            var water=new Vector3(pos.x,-1.942f,pos.z);
            int rock=theme==3?0x6a7f9c:theme==5?0x86768f:theme==2?0xb99c8e:0xa59c86;
            m.Stack(new(pos.x,-2.7f,pos.z),radius*1.04f,core.y+2.72f,rock,R(0,1),.42f,.30f,24,12,theme==4?-.5f:.06f);
            const int ring=20;
            for(int j=0;j<ring;j++) {
                var l=Radial(j,ring);var r=Radial(j+1,ring);
                m.Panel(water+l*radius*1.34f,water+r*radius*1.34f,water+r*radius*.86f,water+l*radius*.86f,ice,Motif.Foam);
            }
            for(int j=0;j<6;j++) {
                float a=R(0,6.283f),far=radius*R(.72f,1.02f);
                m.Stack(new(pos.x+Mathf.Sin(a)*far,-2.4f,pos.z+Mathf.Cos(a)*far),R(.5f,1.05f),R(.9f,1.75f),0x5f7886,R(0,1),.30f,.5f,10,6,-1,false);
            }
            if(theme!=4) for(int j=0;j<9;j++) {
                float a=R(0,6.283f),far=radius*Mathf.Sqrt(R(.04f,1))*.50f,size=R(.55f,1.15f);
                int bush=theme==2?(j%3==0?0xf4909a:0x3f9d7a):theme==3?0x3aa79c:theme==5?(j%3==0?0x9a86bd:0x4d7f74):(j%3==0?0x9ac94f:0x2f8f56);
                m.Bush(new(pos.x+Mathf.Sin(a)*far,core.y-.12f*size-.2f*far/radius,pos.z+Mathf.Cos(a)*far),new Vector3(1,.78f,1)*size,bush,R(0,1),8,4);
            }
            var stone=Use("SEA_Rock_A",parent,core,Color.white,R(-180,180));
            if(stone)stone.localScale*=R(.65f,1.12f);
        }
        void Crate(Vector3 p,float yaw,int color) {
            var turn=new Vector3(0,yaw,0);var q=Quaternion.Euler(turn);
            m.As(Motif.Ribs,()=>m.Brick(p,new(2.12f,1.86f,4.3f),color,turn));
            for(int e=-1;e<=1;e+=2) {
                for(int k=-1;k<=1;k+=2) {
                    m.Brick(p+q*new Vector3(k*1.05f,0,e*2.14f),new(.16f,2.0f,.16f),steel,turn);
                    m.Brick(p+q*new Vector3(0,k*.94f,e*2.14f),new(2.1f,.13f,.14f),steel,turn);
                    m.Brick(p+q*new Vector3(k*1.05f,e*.94f,0),new(.13f,.13f,4.3f),steel,turn);
                }
                var side=q*right*e;
                m.Plaque(p+side*1.075f+q*forward*(1.1f*e),Cross(up,side)*.55f,up*.5f,color,e>0?Motif.Fish:Motif.Stripes);
                m.Barrel(p+q*new Vector3(e*.3f,-.8f,-2.2f),p+q*new Vector3(e*.3f,.8f,-2.2f),.035f,.035f,ivory,5);
            }
        }
        void Palm(Vector3 foot,float h) {
            float sway=R(-1,1);
            var middle=foot+up*h*.49f+right*h*.14f*sway;
            var top=foot+up*h+right*h*.264f*sway;
            m.Barrel(foot,middle,.32f,.235f,0x854b26,8);
            m.Barrel(middle,top,.238f,.156f,0xc9894d,8);
            for(int k=0;k<8;k++) {
                var at=k<4?Lerp(foot,middle,k*.25f):Lerp(middle,top,(k-4)*.235f);
                float rad=.349f-.021f*k;
                m.Barrel(at,at+up*.104f,rad,rad*.935f,0x965424,7,false);
            }
            for(int j=0;j<11;j++) {
                var dir=Radial(j,11);
                var side=Cross(up,dir);
                float length=h*R(.353f,.589f);
                float droop=j%2==0?.71f:.449f;
                var mid=top;
                var left=top;
                var rightEdge=top;
                for(int n=1;n<=5;n++) {
                    float t=.2f*n;
                    float lift=length*(t*.68f-droop*t*t*1.38f);
                    var tip=top+dir*(length*t)+up*lift;
                    float width=length*.136f*Mathf.Sin(t*Mathf.PI);
                    var a=tip+side*width+down*(width*.46f);
                    var b=tip-side*width+down*(width*.46f);
                    int fore=j%2==0?0x12926a:0x63bf45;
                    int back=j%2==0?0x55cc64:0xaede43;
                    m.Face(mid,tip,a,left,fore);m.Face(left,a,tip,mid,0x257752);
                    m.Face(mid,rightEdge,b,tip,back);m.Face(tip,b,rightEdge,mid,0x29915e);
                    mid=tip;left=a;rightEdge=b;
                }
            }
            for(int j=0;j<3;j++)m.Globe(top+Radial(j,3)*.31f+down*.23f,one*.267f,sun,7);
        }
        void Blossom(Vector3 p,float size) {
            var coral=Use("SEA_Coral_A",parent,p+down*.25f,Color.white,R(0,360));
            if(coral) {
                coral.localScale*=size*.565f;
                return;
            }
            m.Barrel(p,p+up*size*.48f,.39f,.15f,steel,7);
            for(int k=0;k<6;k++) {
                var b=p+up*size*.22f;var v=Radial(k,6);
                var end=p+size*(up*R(.52f,1)+v*R(.15f,.41f));
                var tip=end+up*size*.21f;
                m.Barrel(b,end,.22f,.25f,k%2==0?accent:0xee6783,6);
                m.Barrel(end,tip,.27f,.45f,accent,7);
                m.Globe(tip,new(.46f,.35f,.46f),k%2==0?ice:sun,7);
            }
        }
        void Crane(Vector3 foot,float angle) {
            if(Import("SEA_Crane_A",foot,angle)) return;
            var dir=Quaternion.Euler(0,angle,0)*forward;
            m.Barrel(foot,foot+up*5,.84f,.74f,steel,8);
            m.Barrel(foot+up*3.7f,foot+up*5.1f,1.13f,1,accent,8);
            var head=foot+up*5.7f;
            m.Brick(head,new(2.6f,2,2.8f),ivory,new(0,angle,0));
            m.Brick(head+up*.25f,new(2.65f,.77f,2.85f),dark,new(0,angle,0));
            var last=head+up*4+dir*7;
            m.Barrel(head,last,.6f,.42f,sun,5);
            m.Barrel(last,last+down*3.5f,.06f,.06f,dark,5);
            m.Brick(last+down*4,new(1.41f,1.2f,1.15f),accent);
        }
        void Beacon(Vector3 foot) {
            if(Import("SEA_Beacon_A",foot,180)) return;
            m.Barrel(foot,foot+up*1.56f,3.3f,2.55f,dark,12);
            for(int j=0;j<5;j++) m.Barrel(foot+up*(1.5f+2*j),foot+up*(3.5f+2*j),2.6f-.22f*j,2.38f-.22f*j,j%2==0?ivory:red,12);
            var v=foot+up*11.4f;
            m.Barrel(v,v+up*.48f,2.57f,2.6f,dark,14);
            m.Barrel(v+up*.48f,v+up*2.46f,1.57f,1.57f,neon,12);
            for(int j=0;j<8;j++) {
                var post=v+Radial(j,8)*1.64f;
                m.Barrel(post,post+up*2.58f,.12f,.12f,dark,5);
            }
            m.Barrel(v+up*2.38f,v+up*3.91f,2.55f,.27f,red,12);
            m.Globe(v+up*3.94f,one*.41f,sun,7);
        }
        foreach(var pad in route.piers) {
            float w=pad.w*.5f,d=pad.d*.5f;
            var basePoint=pad.at;
            m.Brick(basePoint+down*.8f,new(pad.w+.1f,.24f,pad.d+.1f),steel);
            m.Brick(basePoint+down*1.35f,new(pad.w-.29f,.95f,pad.d-.29f),dark);
            for(int i=0;i<4;i++) {
                float dx=i%2==0?1:-1,dz=i<2?1:-1;
                var pin=basePoint+new Vector3(dx*(w-.31f),0,dz*(d-.31f));
                if(!Import("MOD_Pylon_A",pin+down*.12f))
                    m.Barrel(pin+down*(3+basePoint.y),pin+up*.08f,.44f,.39f,dark,8);
                m.Barrel(pin+up*.079f,pin+up*.16f,.37f,.31f,accent,8);
                m.Barrel(pin+up*.16f,pin+up*.17f,.16f,.16f,ivory,8);
                if(i<2) {
                    var attach=basePoint+forward*d*dx;
                    Import("MOD_Fascia_A",attach,dx<0?180:0);
                }
            }
        }
        foreach(var link in route.lanes) {
            var (a,b)=route.DeckEnds(link.a,link.b);
            var side=Cross(up,(b-a).normalized).normalized;
            for(int s=-1;s<=1;s+=2) {
                var offset=side*(s*2.125f)-up*.08f;
                m.Barrel(a+offset,b+offset,.125f,.125f,dark,7);
                for(int i=0;i<5;i++) {
                    Vector3 c=Lerp(a,b,i*.2f)+offset;
                    m.Barrel(c,c+(b-a)*.113f,.145f,.145f,sun,7);
                }
            }
        }
        for(int i=0;i<12;i++) {
            float side=i%2==0?1:-1,z=(i/2)*10-25;
            var p=new Vector3(R(25,32)*side,-.8f,z+R(-1,1));
            Reef(p,R(3.7f,5.7f));
            var foot=p+up*.32f;
            if(theme==0 || theme==2 && i%3==0) {
                Palm(foot,R(4.8f,8.15f));
                if(i%2==1) {
                    var sapling=Use("SEA_Palm_A",parent,foot+new Vector3(.84f,.04f,1.17f),Color.white,R(0,360));
                    if(sapling)sapling.localScale*=.849f;
                }
            }
            else if(theme==2 || theme==3 || theme==5 && i%2==0) Blossom(foot,R(3,6));
            else if(i%3==0) Crane(foot,-90*side+R(-30,30));
            else {
                float yaw=R(-24,24);var q=Quaternion.Euler(0,yaw,0);
                Crate(foot+q*new Vector3(-1.15f,.86f,0),yaw,accent);
                Crate(foot+q*new Vector3(1.12f,.86f,R(-.5f,.5f)),yaw,theme==1?0x3f7f93:0x7f949c);
                Crate(foot+q*new Vector3(R(-.5f,.5f),2.78f,R(-.4f,.4f)),yaw+R(-9,9),theme==5?0x4f6a8c:0xe9dfc6);
            }
            var buoy=new Vector3(18.6f*side,-1.91f,z);
            if(i%3==1 && BeaconArt("Buoy",parent,buoy,90*-side,1.86f,true))continue;
            if(!Import("PRP_Float_A",buoy)) {
                m.Barrel(buoy,buoy+up*.54f,.44f,.31f,red,8);
                m.Barrel(buoy+up*.54f,buoy+up*1.2f,.16f,.15f,ivory,8);
                m.Globe(buoy+up*1.25f,one*.23f,sun,7);
            }
        }
        var beacon=new Vector3(theme==5?0:6,-.52f,theme==5?33:42);
        Reef(beacon,7);Beacon(beacon);
        if(theme==4) Import("SEA_Wreck_A",new(-6,-1.81f,28),38);
        Import("SEA_Ferry_A",new(-7,-1.88f,-31),24);
        Import("MOD_Rail_A",route.home+back*2.87f);
        Import("MOD_Pipe_A",new(0,-.63f,-26.28f));
        Import("PRP_Barrel_A",route.home+new Vector3(3.94f,0,-2));
        Import("PRP_Net_A",route.home+new Vector3(-3.55f,0,-2));
        Import("PRP_Toolbox_A",route.home+new Vector3(-2.09f,0,-2));
        m.Build(parent,"Breakwater",coast:true);
    }
}
