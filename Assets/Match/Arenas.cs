using UnityEngine;
using static UnityEngine.Vector3;
using static EnamelMesh;

public sealed partial class Court {
    void OtherArena(int layout) {
        for(int s=-1;s<=1;s+=2) {
            if(layout==1) {
                // Two staggered greenhouse terraces, with a low crossfire lane.
                Box(7*s,12*s,10,2.1f,6);
                Ramp(7*s,17.5f*s,6,2.1f,5,s);
                Box(-7*s,15*s,5,1.45f,2.5f);
                Box(12*s,4*s,4,1.15f,5);
                Box(-4*s,4*s,3,2.4f,3);
                Ramp(-4*s,8*s,3,2.4f,5,s);
                Box(15*s,-11*s,2,2.6f,3,0,false);
                Box(9*s,-3*s,3.5f,1.4f,3);
                Box(1.5f*s,-7*s,2,1.22f,3);
            } else if(layout==2) {
                // Long paired platforms, ramps facing away from the crossing.
                Box(9*s,6.5f*s,5,2.75f,14);
                Ramp(9*s,16.5f*s,5,2.75f,6,s);
                Box(-9*s,10*s,4.5f,1.42f,6);
                Ramp(-9*s,15*s,4.5f,1.42f,4,s);
                Box(-3*s,6*s,2.2f,1.2f,4);
                Box(2*s,15*s,4,1.45f,3);
                Box(14.5f*s,-2*s,2.2f,2.3f,6,0,false);
                Box(14.5f*s,16*s,2,1.2f,4);
                Box(-2*s,1.5f*s,2.3f,1.15f,2);
            } else {
                // A broad raised capture platform with two offset approaches.
                Ramp(1.65f*s,6*s,4,1.35f,4,s);
                Box(8.5f*s,5*s,4,2.9f,7);
                Ramp(8.5f*s,11.5f*s,4,2.9f,6,s);
                Box(13.5f*s,-5*s,4,1.8f,6);
                Ramp(13.5f*s,-10*s,4,1.8f,4,-s);
                Box(-4*s,12*s,6,1.55f,4);
                Box(3*s,18*s,5,1.6f,2,0,false);
                Box(-10*s,17.5f*s,3,1.4f,3);
                Box(7.5f*s,-3.4f*s,2.5f,1.35f,3);
            }
        }
        if(layout==3) Box(0,0,9,1.35f,8);
    }
}
internal static partial class IslandArt {
    public static Transform Arena(int scene,Transform parent,Color first,Color second) {
        SunMap.Bake(parent);
        var hub=Holder("Arena panorama",parent);
        if(scene<2) Pico.Model(scene==0?"MAP_SunPier_A":"MAP_Atrium_A",hub,Color.white);
        var m=new EnamelMesh();
        bool rail=scene==2;
        bool works=scene==3;
        int pop=rail?sun:0xff7d43,wall=rail?0xe5eed7:0x476486;
        for(int side=-1;side<=1;side+=2) {
            var c=side<0?first:second;
            Use("ARN_Spawn_A",hub,new(0,.02f,23.4f*side),c,side<0?0:180);
            if(Use("ARN_Speaker_A",hub,new(11*side,1.5f,29*side),c,side<0?0:180)) {
                m.Brick(new(11*side,.51f,29*side),new(1.59f,1.98f,1.21f),dark);
                m.Brick(new(11*side,1.39f,29*side),new(1.61f,.09f,1.23f),sun);
            }
            Use("ARN_Flag_A",hub,new(-10*side,0,29*side),c,side<0?0:180);
            if(scene==1) Use("ARN_Garden_A",hub,new(24*side,-.5f,-15*side),c,-90*side);
            if(scene==0) Use("ARN_Hangar_A",hub,new(25*side,-.8f,15*side),c,-90*side);
            if(scene<2) continue;
            int tint=side<0?0xff6839:0x4272fd;
            int quay=rail?0x9aa7a8:0x7a6a70,kerb=rail?0xd8d3c0:0xa88f84;
            m.As(Motif.Quay,()=>{
                m.Brick(new(23*side,-1,0),new(7.9f,2.2f,66),quay);
                m.Brick(new(0,-1,33*side),new(47,2.1f,9),quay);
                m.Brick(new(19.32f*side,.06f,0),new(.62f,.17f,57),kerb);
                m.Brick(new(0,.02f,28.77f*side),new(38,.12f,.58f),kerb);
            });
            for(int p=-6;p<=6;p++) {
                var center=new Vector3(20.4f*side,.1f,4*p);
                if(!Use("ARN_Baffle_A",hub,center,c,-90*side)) {
                    m.Brick(center+up*.7f,new(.34f,1.4f,3.94f),wall);
                    m.Brick(center+up*1.17f,new(.39f,.22f,3.95f),pop);
                }
            }
            for(int j=-2;j<=2;j++) {
                Vector3 p=new(29*side,-1,j*12);
                float h=5+Mathf.Abs(j*side+1)*2;
                if(works && Use("ARN_Hangar_A",hub,p,c,-90*side)) continue;
                m.Tower(new(p.x,.05f,p.z),8,11.3f,h,0,j%2==0?wall:rail?0x8fb3b8:0x8a5a4e,pop,.07f+.17f*(j+2)+(side<0?.09f:0),1.9f,1.65f);
                if(works) {
                    m.Barrel(p+up*h,p+up*(h+3.7f),1.79f,1.1f,dark,8);
                    m.Barrel(p+up*(h+3),p+up*(h+3.56f),1.3f,1.18f,red,8);
                }
            }
            for(int j=-1;j<=1;j++) {
                var post=new Vector3(21*side,.4f,j*22);
                if(!Use("ARN_Mast_A",hub,post,c,-side*90)) {
                    m.Barrel(post,post+up*8,.24f,.17f,dark,7);
                    m.Brick(post+up*8,new(.46f,1.33f,3.3f),dark);
                    for(int z=-1;z<2;z++) m.Globe(post+up*8+forward*z,new(.38f,.46f,.41f),ivory,7);
                }
            }
            var end=forward*(34*side);
            if(rail) {
                if(Installed("ARN_Tram_A")) {
                    m.Brick(end+up*1.98f,new(50,.37f,4.34f),steel);
                    for(int r=-1;r<=1;r+=2) m.Brick(end+up*2.22f+forward*r*1.32f,new(50,.12f,.16f),ice);
                    for(int k=-3;k<=3;k++) m.Brick(end+right*k*7+up*.93f,new(1.25f,1.8f,3.5f),dark);
                }
                for(int j=-2;j<=2;j++) {
                    var wagon=end+right*(j*8.51f)+up*2.28f;
                    if(Use("ARN_Tram_A",hub,wagon,c,90*side)) continue;
                    m.Brick(wagon+up*1.45f,new(8.26f,2.88f,3.16f),ivory);
                    m.Brick(wagon+up*.38f,new(8.29f,.63f,3.21f),tint);
                    for(int u=-2;u<=2;u++) m.Brick(wagon+up*1.75f+right*(u*1.57f),new(1.37f,1.13f,3.24f),dark);
                    m.Brick(wagon+up*2.95f,new(8.4f,.31f,3.23f),pop);
                    m.Brick(wagon+down*.74f,new(8.52f,1.35f,4.7f),steel);
                }
                m.As(Motif.Ribs,()=>m.Brick(end+up*9,new(52,.6f,8),0x4d6f80));
                for(int r=-1;r<=1;r+=2) {
                    m.Brick(end+up*8.95f+forward*(r*4.06f),new(52.2f,.78f,.16f),pop);
                    for(int k=-5;k<=5;k++) m.As(Motif.Lamp,()=>m.Brick(end+up*8.62f+forward*(r*2.1f)+right*k*4.6f,new(2.6f,.10f,.22f),ivory),.3f);
                }
                for(int j=-3;j<=3;j++) m.Brick(end+right*j*7+up*4.6f,new(.41f,9.2f,.74f),pop);
            } else {
                for(int j=-2;j<=2;j++) {
                    Vector3 hang=end+right*(j*8);
                    var a=hang+up*(6+Mathf.Abs(j)*1.5f);
                    m.Barrel(hang,a,.6f,.53f,steel,10);
                    m.Barrel(a,a+up*1.2f,2.7f,2.15f,pop,12);
                    m.As(Motif.Lamp,()=>m.Globe(a+up*2.8f,new(2.23f,2.65f,2.25f),0xffa843,16),.74f);
                    m.Barrel(a+up*4.82f,a+up*5.52f,1.34f,1.13f,dark,9);
                    for(int k=-1;k<2;k++) m.Barrel(a+up*(2.8f+k),a+up*(2.92f+k),k==0?2.31f:2.16f,k==0?2.31f:2.16f,red,16);
                }
            }
            for(int i=-4;i<=4;i++) {
                float h=13+7*Mathf.Sin(i*7.4f+side*2);
                m.Tower(new(i*11,0,58*side),10,9,h-1,0,rail?(i%2==0?0xc9d2cf:0x7f9fa8):(i%2==0?0x6b5a72:0x8a6660),i%3==0?pop:steel,.04f+.1f*(i+4),1.8f,1.7f);
            }
        }
        if(scene>1 || Installed("ARN_Speaker_A")) m.Build(hub,rail?"Tide Line":"Lantern yard");
        return hub;
    }
}
