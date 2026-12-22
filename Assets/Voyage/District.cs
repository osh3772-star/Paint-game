using UnityEngine;
using static UnityEngine.Vector3;
using static EnamelMesh;

internal static partial class IslandArt {
    static Material harbor;
    internal static Material HarborFinish=>harbor?harbor:(harbor=new Material(Resources.Load<Shader>("TideCity")){name="Pier enamel"});
    static void ReleaseHarbor() {
        if(!harbor)return;
        if(Application.isPlaying)Object.Destroy(harbor);else Object.DestroyImmediate(harbor);
        harbor=null;
    }

    // Colours of each place: two paving stones, wall, dark band, three mural paints, trim.
    static readonly int[,] places={
        {0xc9c2b2,0xb6b0a1,0xd5cebb,0x3f7377,0x559aa0,0xe6c48e,0xf6eedb,0x2b8f8e},
        {0xa9b5b1,0x93a09c,0x78908a,0x2c5a5c,0x4a8069,0x8f7391,0xd0e4da,0x4aa992},
        {0xc6c7c0,0xb3b6b4,0xdad8cc,0x63798a,0x4d8a87,0xd9b86e,0x36465a,0xd9b36a},
        {0xafa39b,0xa29791,0x9c8176,0x4f4652,0xd9b083,0x5c4350,0xecd8b0,0xcf8f6a},
        {0xc5bfae,0xada899,0xd9d2be,0x3f7377,0x559aa0,0xe6c48e,0xf6eedb,0x2b8f8e},
        {0xabb2b3,0x949c9e,0x7f8a8f,0x3a4651,0xc6ab72,0xa9bac1,0xeeebe0,0xd9b36a},
        {0xcbbbb4,0xb5a59f,0xddcbc5,0x8c6874,0xc3939a,0x6a9e94,0xf6efe7,0xd98f9c},
        {0xa3adb4,0x87929b,0x868d95,0x41546a,0xb6cbd6,0x6ba5a3,0xe4ebee,0x7fb9bd},
        {0xb4ab9c,0x999287,0x968a7f,0x44454c,0xc9ad84,0x7c9498,0xe9e1ce,0xd9b36a},
        {0x9a919d,0x82798a,0x8d8297,0x4a4660,0xc9ab80,0x5f4f60,0xeedebe,0xd9b36a}};
    // Paving, the two murals of the place and how much they glow at night.
    static readonly Vector4[] kits={new(0,0,1,0),new(1,2,3,.5f),new(2,4,5,.1f),new(3,6,7,.5f),
        new(0,1,0,0),new(2,1,7,.02f),new(1,0,2,.02f),new(1,3,0,.3f),new(2,7,1,.1f),new(3,6,3,.4f)};
    // Width and height of a course in a wall, joint, gloss.
    static readonly Vector4[] bonds={new(3.2f,.30f,.012f,.36f),new(.30f,.30f,.010f,.95f),new(.48f,.24f,.009f,.9f),new(.50f,.17f,.013f,.22f)};
    static readonly int[] walls={0,1,2,3,0,0,1,1,3,3};
    // Bind linear masks once per course. A court has one shared terrain material.
    public static void District(Transform parent,int district) {
        var tints=new Vector4[8];
        for(int i=0;i<8;i++) tints[i]=ColorOf(places[district,i]).linear;
        Shader.SetGlobalVectorArray("_CourtTint",tints);
        Shader.SetGlobalVector("_CourtKit",kits[district]);
        Shader.SetGlobalVector("_CourtBond",bonds[walls[district]]);
        Shader.SetGlobalTexture("_TideMural",Resources.Load<Texture2D>("TideMural"));
        Shader.SetGlobalFloat("_District",district);
        Shader.SetGlobalTexture("_TideSky",Resources.Load<Texture2D>("TideSky"));
        Shader.SetGlobalTexture("_TideSurf",Resources.Load<Texture2D>("TideSurf"));
        Shader.SetGlobalTexture("_TideSurface",Resources.Load<Texture2D>("TideSurface"));
        Shader.SetGlobalTexture("_TideRelief",Resources.Load<Texture2D>("TideRelief"));
        Shader.SetGlobalTexture("_TideMarks",Resources.Load<Texture2D>("TideMarks"));
        bool beach=district>=4;
        if(!beach) {
            foreach(var r in parent.GetComponentsInChildren<MeshRenderer>()) {
                // Keep the original ride, greenhouse and race buildings while
                // replacing the low-poly mountain backdrop with a layered port.
                if(r.name.StartsWith("Coast") || r.name.StartsWith("Nocturne")) {
                    r.enabled=false;
                    continue;
                }
                if(r.name.StartsWith("PierSide") || r.name.StartsWith("GardenSide") ||
                        r.name=="Lantern yard" || r.name=="Tide Line")r.sharedMaterial=HarborFinish;
            }
            Marina(parent,district);
        } else Hinterland(parent,district);
        var air=beach?new Vector3(-11.1f,13.21f,31.6f):new Vector3(10.4f,13.8f,38.5f);
        Wildlife(parent,district);
        BeaconArt("Drifter",parent,air,beach?113:-117,beach?11.7f:12.6f,true);
    }

    static bool BeaconArt(string id,Transform parent,Vector3 at,float yaw,float scale,bool moving=false) {
        if(!Resources.Load<GameObject>("Cast/"+id))return false;
        var t=CastRig.Load(id,parent,Color.clear);
        t.localPosition=at;
        t.localRotation=Quaternion.Euler(0,yaw,0);
        t.localScale=one*scale;
        if(moving)t.gameObject.AddComponent<HarborMotion>().Setup(id);
        return true;
    }

    // A blocked steel surface is kept distinguishable from the paintable ceramic.
    public static void Freight(Transform parent,Vector3 size) {
        var m=new EnamelMesh();
        m.Brick(zero,size,0x233c54);
        float height=size.y*.5f;
        for(int s=0;s<4;s++) {
            var front=Radial(s,4);
            var left=Cross(up,front);
            float width=(s%2==0?size.x:size.z)*.5f;
            float depth=(s%2==0?size.z:size.x)*.5f;
            var face=front*(depth+.004f);
            float inset=width-.085f;
            float cap=height-.065f;
            float step=2*width/Mathf.Ceil(width*6);
            var angle=up*(90*s);
            for(float x=-width+step*.5f;x<width;x+=step) {
                m.Brick(face+left*x,new(.108f,size.y-.188f,.054f),0x396379,angle);
            }
            for(int edge=-1;edge<=1;edge+=2) {
                m.Brick(face+up*(cap*edge),new(width*2,.126f,.061f),black,angle);
                m.Brick(face+left*((width-.054f)*edge),new(.104f,size.y-.258f,.081f),steel,angle);
                m.Brick(face+left*(inset*edge)+up*(cap-.071f),new(.111f,.081f,.106f),sun,angle);
                m.Brick(face+left*(inset*edge)-up*(cap-.071f),new(.111f,.081f,.106f),ivory,angle);
            }
            var decal=face+front*.053f;
            m.Plaque(decal,left*Mathf.Min(.61f,width*.66f),up*Mathf.Min(.29f,height*.59f),0xf18532,Motif.Stripes);
            if(width>1.5f) {
                m.Plaque(decal+left*(width-.46f),left*.284f,up*.31f,dark,Motif.Louvre);
                m.Plaque(decal-left*(width-.46f),left*.279f,up*.31f,dark,Motif.Fish);
            }
        }
        m.Build(parent,"Salt-proof case",coast:true);
    }

    static void Hinterland(Transform parent,int district) {
        var rng=new System.Random(9182+district*11);
        float R(float min,float max)=>Mathf.Lerp(min,max,(float)rng.NextDouble());
        int stone=district switch {5=>0x8f8a80,6=>0xb89a8c,7=>0x66718f,8=>0xa0836a,9=>0x7a6a86,_=>0xa59c86};
        int leaf=district switch {6=>0x3f9d7a,7=>0x2c7f86,8=>0x748045,9=>0x4d6f6a,_=>0x4c9a4c};
        int lush=district switch {6=>0xe88fa0,7=>0x45a79b,8=>0xb08a3e,9=>0x8a7fa8,_=>0x8fc04e};
        for(int sector=0;sector<4;sector++) {
            var m=new EnamelMesh();
            for(int j=0;j<7;j++) {
                int i=sector*7+j;
                var dir=Radial(i,28);
                float r=R(8,17);
                float h=(i%3==0?R(15,25):R(6,16))*(Mathf.Abs(dir.x)<.15f?.55f:1);
                var p=dir*R(60,88)+down*2.45f;
                float slim=i%3==0?R(.46f,.62f):R(.8f,1);
                for(int l=0;l<3;l++) {
                    float scale=1-l*.27f;
                    var center=p+right*R(-.6f,.6f)*r+forward*R(-.6f,.6f)*r;
                    if(l==0) center=p;
                    float peak=h*(l==0?1:R(.3f,.62f)),radius=r*scale*(l==0?slim:R(.6f,.9f)),own=R(0,1);
                    m.Stack(center,radius,peak,stone,own,i%3==0&&l==0?.20f:.38f,.22f,l==0?26:18,l==0?14:10);
                    int count=l==0?9:4;
                    for(int t=0;t<count;t++) {
                        float lay=R(0,6.283f),reach=radius*(l==0?.52f:.45f)*Mathf.Sqrt(R(.1f,1)),size=R(1.2f,2.5f)*(1+peak*.022f);
                        var at=center+new Vector3(Mathf.Sin(lay)*reach,peak*.86f,Mathf.Cos(lay)*reach);
                        m.Bush(at,new Vector3(1,R(.8f,1.15f),1)*size,t%3==0?lush:leaf,R(0,1),8,4);
                    }
                    if(l==0 && i%2==1) {
                        var top=center+up*peak*.97f;
                        m.Brick(top+up*.86f,new(3.2f,2.76f,2.6f),ivory);
                        m.Plaque(top+up*1.1f-dir*1.45f,Cross(up,-dir)*.9f,up*.5f,dark,Motif.Glass,3,1);
                        m.Barrel(top+up*2.2f,top+up*3.6f,2.5f,.1f,red,4);
                        m.Barrel(top,top+up*5.71f,.19f,.15f,dark,6);
                        m.Globe(top+up*5.86f,one*.27f,sun,6);
                    }
                }
            }
            m.Build(parent,"Windward ridge "+sector,coast:true);
        }
    }
    static void Skiff(EnamelMesh m,Vector3 at,Quaternion turn,float size,int hull,int stripe,int sail) {
        Vector3 At(float x,float y,float z)=>at+turn*(new Vector3(x,y,z)*size);
        float[] zs={-1.9f,-1.1f,0,1.1f,1.9f,2.5f},ws={.52f,.72f,.80f,.66f,.36f,.02f},rise={.52f,.48f,.47f,.54f,.66f,.82f};
        for(int i=0;i<5;i++) for(int k=-1;k<=1;k+=2) {
            var a=At(k*ws[i]*.62f,-.3f,zs[i]);var b=At(k*ws[i+1]*.62f,-.3f,zs[i+1]);
            var c=At(k*ws[i],rise[i]*.55f,zs[i]);var d=At(k*ws[i+1],rise[i+1]*.55f,zs[i+1]);
            var e=At(k*ws[i],rise[i],zs[i]);var f=At(k*ws[i+1],rise[i+1],zs[i+1]);
            if(k>0) {m.Face(a,b,d,c,hull);m.Face(c,d,f,e,stripe);} else {m.Face(b,a,c,d,hull);m.Face(d,c,e,f,stripe);}
        }
        for(int i=0;i<5;i++) m.Face(At(-ws[i],rise[i]-.06f,zs[i]),At(-ws[i+1],rise[i+1]-.06f,zs[i+1]),At(ws[i+1],rise[i+1]-.06f,zs[i+1]),At(ws[i],rise[i]-.06f,zs[i]),0xc79a63);
        m.Face(At(.52f,-.3f,-1.9f),At(-.52f,-.3f,-1.9f),At(-.52f,.52f,-1.9f),At(.52f,.52f,-1.9f),stripe);
        var e0=turn.eulerAngles;
        if(sail==0) {
            m.Brick(At(0,.88f,-.35f),new Vector3(.92f,.86f,1.25f)*size,ivory,e0);
            m.Brick(At(0,1.36f,-.35f),new Vector3(1.10f,.10f,1.5f)*size,stripe,e0);
            m.Brick(At(0,1.0f,-.35f),new Vector3(.96f,.30f,1.02f)*size,dark,e0);
            m.Barrel(At(0,1.4f,-.6f),At(0,2.2f,-.6f),.04f*size,.03f*size,dark,5);
            return;
        }
        m.Barrel(At(0,.3f,.35f),At(0,4.7f,.35f),.055f*size,.035f*size,0xf2ead6,6);
        void Cloth(Vector3 a,Vector3 b,Vector3 c,int tint) {m.Tri(a,b,c,tint);m.Tri(a,c,b,tint);}
        Vector3 head=At(0,4.55f,.30f),tack=At(0,.95f,.30f),clew=At(.34f,.95f,-1.75f),belly=At(.30f,2.5f,-.62f);
        Cloth(head,belly,tack,sail);Cloth(tack,belly,clew,sail);Cloth(At(0,4.1f,.42f),At(.16f,.95f,.55f),At(0,.85f,2.35f),0xfff7df);
    }
    static void Wildlife(Transform parent,int place) {
        var rng=new System.Random(55+place);
        float R(float a,float b)=>a+(b-a)*(float)rng.NextDouble();
        var birds=new EnamelMesh();
        for(int i=0;i<13;i++) {
            float turn=R(0,6.283f),far=R(20,47);
            birds.Bird(new Vector3(Mathf.Sin(turn)*far,R(9.5f,19),Mathf.Cos(turn)*far),R(.75f,1.15f),R(.05f,.95f));
        }
        birds.Build(parent,"Gulls",coast:true,reach:70);
        if(place<4) return;
        int[] sails={0xff7a4d,0xfff7df,0x37c3b2,0xffc445};
        for(int i=0;i<4;i++) {
            var boat=new EnamelMesh();
            Skiff(boat,zero,Quaternion.identity,R(1.15f,1.6f),i%2==0?0xf4efe0:0x274b66,i%2==0?0x1f7f8c:0xffc445,sails[(i+place)%4]);
            var t=boat.Build(parent,"Sail boat",coast:true);
            t.localPosition=Quaternion.Euler(0,i*90+20,0)*new Vector3(0,-1.93f,0)+Quaternion.Euler(0,i*90+20,0)*right*R(40,46);
            t.localRotation=Quaternion.Euler(0,i*90+20,0);
            t.gameObject.AddComponent<HarborMotion>().Setup("Sail");
        }
    }
    static void Marina(Transform parent,int scene) {
        var rng=new System.Random(781+scene*123);
        float R(float a,float b)=>a+(b-a)*(float)rng.NextDouble();
        bool glass=scene==1, express=scene==2;
        int orange=0xff7842;
        int pop=scene switch {0=>orange,1=>0x41e0bf,2=>sun,_=>red};
        int[] paints={0x588ca0,0xc0dce0,0xabafb3,0x5782a1,0xaac5b9,0xe9c095};
        for(int s=0;s<4;s++) {
            var m=new EnamelMesh();
            var outwards=Radial(s,4);
            var along=Cross(up,outwards);
            float angle=90*s;
            var rot=up*angle;
            float reach=s%2==0?27:18;
            Vector3 P(float x,float z,float y)=>along*x+outwards*(reach+z)+up*y;
            void Slab(float x,float z,float y,float w,float d,float h,int color) {
                m.Brick(P(x,z,y),new Vector3(w,h,d),color,rot);
            }
            void Sign(float x,float z,float y,float w,float h,int color,Motif stamp,float cols=1,float rows=1) {
                m.Plaque(P(x,z,y),-along*(w*.5f),up*(h*.5f),color,stamp,cols,rows);
            }
            void Pole(float x,float z,float baseY,float height,float r,int color) {
                m.Barrel(P(x,z,baseY),P(x,z,baseY+height),r,r*.91f,color,7);
            }
            float front=scene>1 && s%2==0?11:9.2f;
            m.As(Motif.Quay,()=>{
                Slab(0,front+17,-1.02f,120,34,2.1f,glass?0x3c6470:scene==3?0x6d5f66:0x9aa7a8);
                Slab(0,front+.2f,.10f,120,.62f,.20f,glass?0x5f9aa0:0xd8d3c0);
            });
            for(int i=-7;i<=7;i++) {
                float x=i*7.7f;
                Slab(x,front-.10f,-.72f,.86f,.34f,.92f,black);
                Pole(x+3.8f,front+.55f,.1f,.58f,.17f,dark);
                Pole(x+3.8f,front+.55f,.60f,.12f,.27f,pop);
            }
            void Tree(float x,float z,float size) {
                var foot=P(x,z,0);float own=R(0,1);
                int leaf=scene switch {0=>i2(own,0x3f9a5c,0x5fae52),1=>i2(own,0x1f8a86,0x7a58b0),2=>i2(own,0xe79ab0,0xf3b9c4),_=>i2(own,0x5a7d4a,0xc27a3c)};
                m.Barrel(foot,foot+up*size*.62f,.17f*size*.5f,.11f*size*.5f,0x6e4a34,6);
                m.Bush(foot+up*size*.62f,new Vector3(.40f,.34f,.40f)*size,leaf,own);
                m.Bush(foot+up*size*.86f+along*size*.20f,new Vector3(.27f,.25f,.27f)*size,leaf,own*.7f);
                m.Bush(foot+up*size*.80f-along*size*.22f+outwards*.2f,new Vector3(.25f,.22f,.25f)*size,leaf,own*.4f);
            }
            static int i2(float pick,int one,int two)=>pick<.5f?one:two;
            bool terrace=scene>1 && s%2==1;
            for(int i=-6;i<6;i++) if(terrace?Mathf.Abs(i+.5f)<4 && i%2==0:(i+s)%4!=0) {
                float size=terrace?2.5f:R(2.9f,4.3f),x=terrace?(i+.5f)*6.1f:(i+.5f)*7.6f,z=terrace?5.1f:front+1.7f;
                if(terrace) Slab(x,z,.32f,1.3f,1.3f,.5f,pop);
                Tree(x,z,size);
            }
            // Overlapping rooflines and a few tall beacons leave room for the sky.
            for(int i=-5;i<=5;i++) {
                float x=i*8.67f+R(-1,1),z=R(24,41),w=R(5.4f,10.42f),h=R(7.6f,19.6f);
                if(s%2==0 && Mathf.Abs(i)<2) h*=.68f;
                int color=paints[rng.Next(paints.Length)];
                if(glass) {
                    if(i%2==0) {
                        m.Dome(P(x,z,0),w*.46f,h*.62f,0x2f6f78,R(0,.94f));
                        m.Barrel(P(x,z,h*.62f+w*.38f),P(x,z,h*.62f+w*.38f+1.9f),.12f,.05f,neon,6);
                        m.Globe(P(x,z,h*.62f+w*.38f+1.9f),one*.24f,sun,8);
                    } else {
                        m.Tower(P(x,z,0),w,6,h,angle,0x2f5a6b,teal,R(0,.94f),1.6f,1.7f);
                        for(int k=-1;k<=1;k++) m.Bush(P(x+k*w*.3f,z,h+.3f),new(w*.19f,R(.7f,1.6f),1.7f),k==0?0x2a9a86:0x23788a,R(0,1));
                    }
                } else {
                    m.Tower(P(x,z,0),w,6,h,angle,color,i%3==0?pop:steel,R(0,.94f),R(1.5f,2.1f),R(1.45f,1.8f));
                    if((i+s)%3==0) {
                        Slab(x-w*.24f,z,h+1.2f,2.84f,3.2f,1.49f,dark);
                        Pole(x-1,z,h+1.8f,R(2.3f,4.7f),.106f,steel);
                        Pole(x+1.57f,z,h+.45f,2.98f,.91f,ice);
                        Pole(x+1.57f,z,h+3.31f,.249f,.94f,orange);
                    } else if((i+s)%3==1) {
                        float bw=w*.62f,bh=2.1f;int row=(int)(i%2==0?kits[scene].y:kits[scene].z);
                        for(int k=-1;k<=1;k+=2) Pole(x+k*bw*.36f,z-1.8f,h+.4f,1.2f,.10f,dark);
                        Slab(x,z-1.8f,h+1.5f+bh*.5f,bw+.24f,.22f,bh+.24f,dark);
                        var mid=P(x,z-1.93f,h+1.5f+bh*.5f);
                        m.Panel(mid+along*(bw*.5f)-up*(bh*.5f),mid-along*(bw*.5f)-up*(bh*.5f),mid-along*(bw*.5f)+up*(bh*.5f),
                            mid+along*(bw*.5f)+up*(bh*.5f),0xffffff,Motif.Mural,bw/bh,1,row*.125f,i*1.3f);
                    } else for(int k=0;k<3;k++) Slab(x+R(-.4f,.4f)*w,z+R(-2,2),h+.8f,R(.7f,1.7f),R(.7f,1.5f),R(.5f,1.1f),k==1?0x7f949c:steel);
                }
            }
            if(scene<2) for(int k=-1;k<=1;k+=2) {
                float x=k*(s%2==0?19.6f:3.9f)+R(-1,1);
                Skiff(m,P(x,front-1.6f,-1.93f),rot2(angle+90+R(-6,6)),R(.95f,1.2f),k>0?0xf4efe0:0x274b66,k>0?pop:0xffc445,k*s>0?0xfff7df:0);
            }
            static Quaternion rot2(float yaw)=>Quaternion.Euler(0,yaw,0);
            for(int i=-2;i<=2;i++) if(i!=0) {
                float x=i*(s%2==0?6.9f:9.4f),z=scene>1?(s%2==0?2.0f:1.55f):3.3f,foot=scene>1?.1f:-1.9f;
                if(s%2==0 && Mathf.Abs(x-4.55f)<4.6f) continue;
                Pole(x,z,foot,5.3f-foot,.085f,ivory);Pole(x,z,5.3f,.12f,.17f,pop);
                m.Barrel(P(x-.06f,z,5.08f),P(x+1.42f,z,5.08f),.045f,.045f,ivory,6);
                m.Banner(P(x+.10f,z,5.05f),along*1.22f,2.9f,(int)(i%2==0?kits[scene].y:kits[scene].z),i*1.7f+s);
            }
            if(!glass) {
                // Crane with a truss boom and a hanging pallet beyond the race lanes.
                float x=s%2==0?19:-15,z=s%2==0?18:20,y=R(12,17);
                Slab(x,z,-.16f,6,5,2.2f,dark);
                Slab(x,z,y*.5f,1.5f,1.5f,y,pop);
                for(int i=0;i<6;i++)Slab(x,z,y*(.094f+i*.152f),1.61f,1.61f,.219f,ivory);
                Slab(x,z,y,4.2f,3.2f,2.28f,ivory);
                Sign(x,z-1.611f,y+.14f,4.05f,1.28f,dark,Motif.Glass,3,1);
                Slab(x-4,z,y+1.55f,18.5f,.58f,.43f,pop);
                Slab(x-4,z,y+2.57f,18.5f,.58f,.28f,pop);
                for(int i=0;i<18;i++) {
                    var a=P(x+5-i,z,y+1.55f+i%2);
                    var b=P(x+4-i,z,y+1.55f+(1-i%2));
                    m.Barrel(a,b,.107f,.107f,pop,5,false);
                }
                Slab(x+4,z,y+1,2.4f,2.04f,1.3f,steel);
                Slab(x-11,z,y-.64f,.06f,.06f,4.15f,black);
                Slab(x-11,z,y-3.38f,1.58f,1.36f,1.5f,sun);
                Sign(x-11,z-.7f,y-3.38f,1.11f,.67f,dark,Motif.Stripes);
            }
            // A perimeter kiosk behind the edge line. No geometry intrudes on the court.
            float cx=s%2==0?4.55f:0,cz=express||scene==3?1.85f:2.62f;
            int awning=glass?teal:s%2==0?pop:0xff5b53;
            float baseY=scene>1?.13f:-.21f;
            Slab(cx,cz,baseY-1.05f,7.17f,2.91f,2.02f,dark);
            Slab(cx,cz,baseY,7.26f,2.95f,.125f,0xfbc55b);
            Slab(cx-.77f,cz+.22f,baseY+1.29f,4.63f,1.62f,2.75f,steel);
            Sign(cx-.77f,cz-.6f,baseY+1.58f,4.46f,1.58f,dark,Motif.Glass,4,1);
            Slab(cx-.77f,cz-.89f,baseY+.46f,4.67f,.69f,.91f,awning);
            Slab(cx-.77f,cz-.88f,baseY+.943f,4.84f,.88f,.104f,ivory);
            Sign(cx-.77f,cz-1.251f,baseY+.454f,.76f,.76f,dark,Motif.Fish);
            for(int k=-1;k<=1;k+=2) {
                Pole(cx-.77f+2.25f*k,cz-.93f,baseY+.97f,1.57f,.072f,ivory);
                Sign(cx-.77f+1.46f*k,cz-1.251f,baseY+.454f,1.17f,.45f,awning,Motif.Stripes);
            }
            for(int i=0;i<10;i++) {
                int tone=i%2==0?awning:ivory;
                float x=cx-2.98f+i*.49f;
                Slab(x,cz-.27f,baseY+2.53f,.488f,2.14f,.15f,tone);
                Slab(x,cz-1.345f,baseY+2.38f,.488f,.11f,.28f,tone);
                if(i%4!=0)Pole(x,cz-.94f,baseY+1.01f,R(.16f,.37f),.09f,i%3==0?sun:i%3==1?red:teal);
            }
            Slab(cx-.77f,cz,baseY+3.058f,4.44f,.282f,.99f,black);
            Sign(cx-.77f,cz-.151f,baseY+3.058f,1.02f,.94f,awning,Motif.Fish);
            for(int j=-1;j<=1;j+=2)Sign(cx-.77f+1.32f*j,cz-.154f,baseY+3.058f,1.36f,.49f,black,Motif.Stripes);
            BeaconArt("Cooler",parent,P(cx+2.41f,cz-.57f,baseY+.065f),angle+180,2.26f);
            if(scene==0 || scene==1) {
                for(int j=-1;j<=1;j+=2) {
                    float x=cx+j*5.42f;
                    Pole(x,cz,-1.55f,6.12f,.134f,dark);
                    Pole(x,cz,4.55f,.34f,.23f,awning);
                    Slab(x,cz,4.86f,2.78f,.27f,.83f,dark);
                    for(int l=-1;l<=1;l++)Sign(x+l*.83f,cz-.151f,4.86f,.72f,.56f,ivory,Motif.Lamp);
                }
            }
            m.Build(parent,"Harbour block "+s,coast:true);
        }
    }
}
