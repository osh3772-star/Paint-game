using UnityEngine;
using static UnityEngine.Vector3;
using static EnamelMesh;

internal static partial class IslandArt {
    // Keep the horizon outside play. All default silhouettes share a single draw.
    public static void Scenery(Transform parent,Passage route) {
        var m=new EnamelMesh();
        int theme=route.id;
        int accent=theme switch {1=>0xf79839,2=>0xff5c83,3=>0x65f3d9,4=>0xffb43b,5=>0xff6558,_=>teal};
        var rng=new System.Random(237+theme*91);
        float R(float a,float b)=>a+(b-a)*(float)rng.NextDouble();
        bool Import(string id,Vector3 p,float yaw=0)=>Use(id,parent,p,Color.white,yaw);
        void Reef(Vector3 pos,float radius) {
            m.Barrel(pos+down*1.9f,pos+up*.15f,radius,radius*.79f,steel,9);
            m.Barrel(pos+up*.15f,pos+up*.42f,radius*.79f,radius*.68f,0xffe5a1,9);
            if(Import("SEA_Rock_A",pos+up*.41f)) return;
            for(int i=0;i<3;i++) {
                var at=pos+Radial(i,3)*1.21f;
                m.Globe(at+up*.55f,new(R(.8f,1.9f),R(.6f,1.35f),1.5f),i%2==0?0x657793:steel,7);
            }
        }
        void Palm(Vector3 foot,float h) {
            if(Import("SEA_Palm_A",foot,R(0,360))) return;
            var middle=foot+up*h*.54f+right*h*.15f;
            var top=foot+up*h+right*h*.09f;
            m.Barrel(foot,middle,.36f,.21f,0x956038,7);
            m.Barrel(middle,top,.23f,.18f,0xb5763a,7);
            for(int j=0;j<8;j++) {
                var dir=Radial(j,8);float len=(j%2==0?.56f:.42f)*h;
                var crown=top+dir*len*.51f+up*len*.23f;
                var leaf=top+dir*len+down*len*(j%2==0?.3f:.04f);
                int c=j%2==0?0x16a97a:0x9bdf48;
                m.Barrel(top,crown,.16f,len*.179f,c,5);
                m.Barrel(crown,leaf,len*.18f,0,c,5);
            }
            for(int j=0;j<3;j++) m.Globe(top+Radial(j,3)*.3f+down*.18f,one*.28f,sun,6);
        }
        void Blossom(Vector3 p,float size) {
            if(Import("SEA_Coral_A",p)) return;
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
        for(int j=0;j<24;j++) {
            var v=Radial(j,24);
            float r=R(45,79);var p=r*v+down*2;
            float radius=R(6,14),peak=R(6,23);
            if(j==0 || j==12) peak*=.5f;
            m.Barrel(p,p+up*peak,radius,radius*.56f,theme==2?0x5c9caa:0x517f92,7);
            m.Barrel(p+up*peak,p+up*(peak+1.7f),radius*.59f,radius*.48f,theme%2==0?0x74ce89:0x599ba3,7);
            if(theme==1 || theme==4) {
                var tower=p+up*(peak+4);
                m.Brick(tower,new(6,8,6),ice);
                for(int i=0;i<3;i++) m.Brick(tower+up*2*i,new(6.12f,.96f,6.12f),steel);
            }
        }
        for(int i=0;i<12;i++) {
            float side=i%2==0?1:-1,z=(i/2)*10-25;
            var p=new Vector3(R(23,31)*side,-.8f,z+R(-1,1));
            Reef(p,R(3.7f,5.7f));
            var foot=p+up*.32f;
            if(theme==0 || theme==2 && i%3==0) Palm(foot,R(4.3f,7));
            else if(theme==2 || theme==3 || theme==5 && i%2==0) Blossom(foot,R(3,6));
            else if(i%3==0) Crane(foot,-90*side+R(-30,30));
            else {
                for(int b=0;b<4;b++) {
                    var center=foot+new Vector3(b%2*2.3f-1.15f,1+(b/2)*2,0);
                    m.Brick(center,new(2.21f,1.91f,4.2f),b%2==0?steel:accent);
                    m.Brick(center+up*.5f,new(2.25f,.19f,4.29f),ivory);
                }
            }
            var buoy=new Vector3(18.6f*side,-1.91f,z);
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
        m.Build(parent,"Breakwater");
    }
}
