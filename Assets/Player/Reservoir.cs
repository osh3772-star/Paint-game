using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using static UnityEngine.Mathf;

public sealed partial class CrewPilot {
    readonly Reservoir pack;

    // One static mesh and material shared by the whole crew. The pilot supplies
    // only the tank level, the team dye and a small inertial tilt per renderer.
    sealed class Reservoir {
        static Mesh geometry;
        static Material surface,nacre;
        static readonly int Liquid=Shader.PropertyToID("_LiquidState");
        static readonly int Dye=Shader.PropertyToID("_ColorTeam");
        readonly MeshRenderer lens;
        readonly MaterialPropertyBlock paint=new MaterialPropertyBlock();
        readonly float capacity;
        readonly Rules rules;
        float ready;
        readonly Transform socket;
        float slosh,tilt,lag,lift;
        readonly Quaternion resting;
        Vector4 previous=new Vector4(-1,0,0,0);
        readonly bool shell;
        readonly Transform model;
        readonly Renderer hair;
        readonly SkinnedMeshRenderer straps;
        readonly CastRig.Joint head,chest,left,right;
        readonly Vector3 core,half;
        readonly MaterialPropertyBlock breeze=new MaterialPropertyBlock();
        Vector3 path,pace,swing,swingSpeed,wave,waveSpeed;
        float hop,hopSpeed,room;
        bool worn;
        static readonly int Sway=Shader.PropertyToID("_Swing");
        static readonly Vector3 hook=new(0,-.035f,-.135f);
        // Balls that fill the hair behind the head, relative to the head.
        static readonly Vector3[] fringe={new(-.097f,-.292f,-.241f),new(.125f,-.268f,-.235f),new(-.07f,-.186f,-.376f),new(.09f,-.19f,-.392f)};
        const float Tuft=.07f;

        public Reservoir(CastRig rig,Color team,Rules settings,float initial,string body=null) {
            capacity=Max(.001f,settings?.capacity??initial);
            rules=settings;
            shell=body=="Popo";
            if(shell) {
                if(!nacre)nacre=Nacre("popo-tank");
                rig.Dress("popo-harness",team);
                model=rig.root;
                straps=model.Find("popo-harness").GetComponent<SkinnedMeshRenderer>();
                foreach(var r in model.GetComponentsInChildren<MeshRenderer>(true))
                    if(r.name=="locks-popo")hair=r;
                head=rig["Head"];chest=rig["Chest"];left=rig["ForeL"];right=rig["ForeR"];
                core=nacre.GetVector("_Vessel");half=nacre.GetVector("_VesselSize");
            } else {
                if(!geometry)geometry=new Builder().Bake();
                if(!surface)surface=new Material(Resources.Load<Shader>("Reservoir")){name="Reservoir enamel"};
            }
            socket=rig["Chest"].Mount();
            resting=socket.localRotation;
            if(shell)Tether(rig);
            var ob=socket.gameObject;
            ob.AddComponent<MeshFilter>().sharedMesh=shell?CastRig.Fitted("popo-tank","Bare"):geometry;
            lens=ob.AddComponent<MeshRenderer>();
            lens.sharedMaterial=shell?nacre:surface;
            lens.shadowCastingMode=ShadowCastingMode.Off;
            lens.lightProbeUsage=LightProbeUsage.Off;
            lens.reflectionProbeUsage=ReflectionProbeUsage.Off;
            team.a=1;
            paint.SetColor(Dye,team);
        }
        static Material Nacre(string id) {
            var m=new Material(Resources.Load<Shader>("Reservoir")){name=id};
            m.EnableKeyword("_SHELL");
            m.mainTexture=Resources.Load<Texture2D>("Cast/"+id);
            // The box "Vessel" in the model marks where the ink can stand.
            var box=CastRig.Asset(id).transform.Find("Vessel").GetComponent<MeshFilter>().sharedMesh.bounds;
            m.SetVector("_Vessel",box.center);m.SetVector("_VesselSize",box.extents);
            return m;
        }
        // The strap ends are weighted to Root, which nothing else uses. They hold on to the shell with it.
        void Tether(CastRig rig) {
            var root=rig["Root"].bone;
            var end=new GameObject("Tether").transform;
            end.SetPositionAndRotation(root.position,root.rotation);end.localScale=root.lossyScale;
            end.SetParent(socket,true);
            var bones=straps.bones;
            for(int i=0;i<bones.Length;i++)if(bones[i]==root)bones[i]=end;
            straps.bones=bones;
        }
        void Hang(CrewPilot owner,float dt) {
            if(dt<=0)return;
            var gait=owner.movement;
            var at=chest.bone.position;
            var step=at-path;path=at;
            if(!worn || step.sqrMagnitude>1 || dt>.12f) {worn=true;pace=owner.p.velocity;step=pace*dt;}
            var change=(Vector3.ClampMagnitude(step/dt,14)-pace)*(1-Exp(-30*dt));
            pace+=change;
            var pull=Vector3.ClampMagnitude(change/dt,60);
            var frame=model.rotation*chest.Rotation;
            var g=Quaternion.Inverse(frame)*pull;
            if(owner.surface<dt*4) {
                swing=new Vector3(15,0,0);swingSpeed=default;hop=-.028f;hopSpeed=0;
            }
            float roll=(-3.4f*gait.Swing+1.8f*gait.Turn)*(1-.65f*gait.Brace);
            var goal=new Vector3(6*gait.Landing-1.9f*gait.VerticalSway+.2f*g.z-.3f*g.y,.3f*roll+.10f*g.x,roll-.14f*g.x);
            var up=Quaternion.Inverse(socket.rotation)*(Vector3.up*23+pull*.35f);
            float tall=Max(up.y,4);
            var level=new Vector3(Clamp(-.5f*up.x/tall*half.x/half.y,-.2f,.2f),0,Clamp(-.5f*up.z/tall*half.z/half.y,-.2f,.2f));
            int steps=CeilToInt(dt*120);float h=dt/steps;
            for(int i=0;i<steps;i++) {
                swingSpeed+=((goal-swing)*240-swingSpeed*13)*h;
                swing+=swingSpeed*h;
                if(swing.x<-1.5f) {swing.x=-1.5f;swingSpeed.x=.6f*Abs(swingSpeed.x);}
                hopSpeed+=((-.0007f*g.y-hop)*420-hopSpeed*15)*h;
                hop+=hopSpeed*h;
                if(hop<-.03f || hop>.022f) {hop=Clamp(hop,-.03f,.022f);hopSpeed*=-.3f;}
                waveSpeed+=((level-wave)*210-waveSpeed*5.5f)*h;
                wave+=waveSpeed*h;
            }
            var back=Quaternion.Inverse(chest.Rotation);
            float Reach(CastRig.Joint elbow)=>Clamp01((-(back*(elbow.Point-chest.Point)).z-.05f)/.11f);
            float l=Reach(left),r=Reach(right),bump=l-r;
            var turn=Quaternion.Euler(Min(swing.x,17),Clamp(swing.y,9*r-9,9-9*l)-11*bump,Clamp(swing.z,11*l-11,11-11*r)+5*bump);
            var shift=new Vector3(.016f*bump,hop,0);
            var mid=hook+turn*(core-hook)+shift;
            float need=0;
            var gust=Vector3.zero;
            if(hair) {hair.GetPropertyBlock(breeze);gust=model.InverseTransformVector(breeze.GetVector(Sway))*.85f;}
            foreach(var f in fringe) {
                var tip=back*(head.Point+head.Rotation*f+gust-chest.Point)-mid;
                float x=tip.x/(half.x+Tuft),z=tip.z/(half.z+Tuft),dome=1-x*x-z*z;
                if(dome>0)need=Max(need,(half.y+Tuft)*Sqrt(dome)+.014f-tip.y);
            }
            need=Min(need,.125f);
            room=Lerp(room,need,1-Exp(-(need>room?70:6)*dt));
            socket.localPosition=resting*(hook-turn*hook+shift+new Vector3(0,-room,-.06f*room));
            socket.localRotation=resting*turn;
        }
        public void Pose(CrewPilot owner,float dt) {
            bool visible=!owner.hideWeapon;
            if(straps && straps.enabled!=visible)straps.enabled=visible;
            if(socket.gameObject.activeSelf!=visible)socket.gameObject.SetActive(visible);
            if(!visible)return;
            float level=Clamp01(owner.p.tank/capacity);
            if(rules?.subs!=null) ready=Clamp01(rules.subs[rules.SubOf(owner.p)].cost/capacity);
            float blend=1-Exp(-14*dt);
            var gait=owner.movement;
            // Keep the harness on the shoulders. The lower end trails the
            // changing direction of the rib cage for a fraction of a step.
            lag=Lerp(lag,(-3.4f*gait.Swing+1.8f*gait.Turn)*(1-.65f*gait.Brace),blend);
            lift=Lerp(lift,gait.Landing*5-gait.VerticalSway*1.65f,blend);
            if(shell)Hang(owner,dt);
            else socket.localRotation=resting*Quaternion.Euler(lift,lag*.37f,lag);
            slosh=Lerp(slosh,Clamp(gait.Turn*.08f+gait.Swing*.052f,-.095f,.095f),blend);
            tilt=Lerp(tilt,(gait.VerticalSway*.028f+owner.kick*.042f-gait.Landing*.068f),blend);
            var state=shell?new Vector4(level,wave.x,wave.z,ready):new Vector4(level,slosh,tilt,ready);
            if((state-previous).sqrMagnitude<.0000001f && (level>=ready)==(previous.x>=ready))return;
            paint.SetVector(Liquid,state);
            lens.SetPropertyBlock(paint);
            previous=state;
        }

        // All coordinates are relative to the bind-space chest. Each profile is
        // revolved in place, so the buckles, valves and tube share one draw.
        sealed class Builder {
            readonly List<Vector3> vertices=new(1800),normals=new(1800);
            readonly List<Color32> colors=new(1800);
            readonly List<Vector2> finish=new(1800);
            readonly List<int> triangles=new(9000);
            static readonly Color32 navy=new(18,21,42,255),slate=new(50,53,81,255),
                rubber=new(34,35,58,255),ivory=new(250,247,223,255),
                lime=new(208,255,48,255),nickel=new(138,161,187,255);
            static readonly Vector3 drum=new(0,-.131f,-.258f);
            static readonly Quaternion back=Quaternion.Euler(-90,0,0);

            void Add(Vector3 point,Vector3 normal,Color32 color,Vector2 finishData) {
                vertices.Add(point);normals.Add(normal);colors.Add(color);finish.Add(finishData);
            }
            void Join(int first,int count,bool capA=false,bool capB=false) {
                for(int i=0;i<count;i++) {
                    int a=first+i,b=first+(i+1)%count;
                    if(!capA){triangles.Add(a);triangles.Add(a+count);triangles.Add(b);}
                    if(!capB){triangles.Add(b);triangles.Add(a+count);triangles.Add(b+count);}
                }
            }
            void Lathe(Vector3 center,Quaternion rotation,Color32 color,int slices,int type,float spec,
                    params (float y,float radius)[] rings) {
                for(int j=0;j<rings.Length;j++) {
                    var ring=rings[j];
                    var prev=rings[Max(j-1,0)];var next=rings[Min(j+1,rings.Length-1)];
                    var tangent=new Vector2(next.y-prev.y,prev.radius-next.radius).normalized;
                    int start=vertices.Count;
                    for(int i=0;i<slices;i++) {
                        float a=2*PI*i/slices;
                        var radial=rotation*new Vector3(Sin(a),0,-Cos(a));
                        var axis=rotation*Vector3.up;
                        Add(center+radial*ring.radius+axis*ring.y,radial*tangent.x+axis*tangent.y,
                            color,new Vector2(type,spec));
                    }
                    if(j>0)Join(start-slices,slices,prev.radius==0,ring.radius==0);
                }
            }
            void Rim(float y,float radius,float height,Color32 paint,int type=0) {
                float b=Min(.006f,height*.28f);
                Lathe(drum,Quaternion.identity,paint,20,type,.59f,
                    (y,radius-.015f),(y,radius-b),(y+b,radius),
                    (y+height-b,radius),(y+height,radius-b),(y+height,radius-.015f));
            }
            void Fastener(Vector3 center,float radius,float depth,Color32 color,int type=0,int count=10) {
                Lathe(center,back,color,count,type,.54f,
                    (0,radius*.86f),(.003f,radius),(depth-.003f,radius),(depth,.81f*radius),(depth,0));
            }
            void Line(Color32 color,float width,float thick,int type,params Vector3[] points) {
                const int sides=8;
                var axis=(points[1]-points[0]).normalized;
                var x=Abs(axis.x)>.93f?Vector3.up:Vector3.right;
                for(int j=0;j<points.Length;j++) {
                    var p=points[j];
                    var along=(points[Min(j+1,points.Length-1)]-points[Max(0,j-1)]).normalized;
                    var z=Vector3.Cross(x,along).normalized;
                    x=Vector3.Cross(along,z);
                    int start=vertices.Count;
                    for(int i=0;i<sides;i++) {
                        float a=i*PI*2/sides;
                        var u=x*Sin(a);
                        var v=-z*Cos(a);
                        Add(p+u*width+v*thick,(u*thick+v*width).normalized,color,new Vector2(type,.25f));
                    }
                    if(j>0)Join(start-sides,sides);
                }
            }
            public Mesh Bake() {
                // Twin padded rails, harness webbing and two captive fasteners.
                foreach(float s in new[]{-1f,1f}) {
                    Line(navy,.043f,.038f,0,
                        new(s*.087f,-.26f,-.095f),new(s*.083f,-.232f,-.147f),
                        new(s*.081f,-.038f,-.148f),new(s*.09f,.035f,-.094f));
                    Line(rubber,.026f,.013f,0,
                        new(s*.1f,-.18f,-.144f),new(s*.124f,-.026f,-.141f),
                        new(s*.128f,.052f,-.099f),new(s*.119f,.1f,-.045f),
                        new(s*.117f,.113f,0),new(s*.115f,.094f,.041f),
                        new(s*.109f,.025f,.073f),new(s*.095f,-.038f,.083f));
                    Fastener(new Vector3(.116f*s,-.04f,-.143f),.038f,.034f,navy);
                    Fastener(new Vector3(.116f*s,-.04f,-.175f),.026f,.011f,nickel,0,6);
                    Fastener(new Vector3(.116f*s,-.04f,-.184f),.014f,.008f,lime,0,6);
                    Line(slate,.013f,.014f,0,
                        new(s*.09f,-.261f,-.228f),new(s*.125f,-.237f,-.249f),
                        new(s*.125f,-.032f,-.249f),new(s*.086f,-.014f,-.224f));
                }
                // An opaque enamel lens shades the liquid and its free surface in
                // a single pass with no transparent sorting or scene copies.
                Lathe(drum,Quaternion.identity,navy,24,1,.8f,(-.125f,.101f),(-.117f,.107f),(.117f,.107f),(.125f,.101f));
                Lathe(drum,Quaternion.identity,navy,20,0,.3f,
                    (-.181f,0),(-.181f,.086f),(-.176f,.103f),(-.159f,.112f),(-.125f,.112f),
                    (-.117f,.106f),(-.117f,0));
                Rim(-.167f,.116f,.019f,ivory);
                Rim(-.145f,.12f,.021f,navy);
                Rim(-.127f,.114f,.009f,nickel);
                Rim(.115f,.115f,.017f,navy);
                Rim(.132f,.117f,.024f,ivory);
                Lathe(drum,Quaternion.identity,slate,20,0,.34f,
                    (.151f,.111f),(.163f,.111f),(.174f,.089f),(.176f,.071f),(.176f,0));
                Rim(.169f,.083f,.014f,navy);
                Lathe(drum,Quaternion.identity,lime,12,0,.29f,(.178f,.067f),(.196f,.067f),(.2f,.061f),(.2f,0));
                Lathe(drum,Quaternion.identity,navy,12,0,.39f,(.2f,.036f),(.206f,.033f),(.206f,0));
                // Threshold lamp, powder-coated side coupling and a ribbed hose.
                Fastener(drum+new Vector3(0,-.141f,-.104f),.042f,.017f,navy,0,12);
                Fastener(drum+new Vector3(0,-.141f,-.117f),.032f,.011f,nickel,0,12);
                Fastener(drum+new Vector3(0,-.141f,-.125f),.023f,.012f,lime,3,12);
                var outlet=drum+new Vector3(.096f,-.14f,0);
                Lathe(outlet,Quaternion.Euler(0,0,-90),slate,10,0,.4f,
                    (0,.043f),(.029f,.043f),(.034f,.035f),(.05f,.035f),(.05f,0));
                Lathe(outlet,Quaternion.Euler(0,0,-90),lime,10,0,.44f,
                    (.023f,.044f),(.04f,.044f),(.041f,.029f));
                Line(navy,.022f,.022f,0,
                    new(.131f,-.271f,-.258f),new(.159f,-.269f,-.258f),new(.183f,-.252f,-.25f),
                    new(.195f,-.211f,-.214f),new(.186f,-.198f,-.164f),
                    new(.167f,-.209f,-.111f),new(.135f,-.219f,-.058f));
                // Side lock with a two-tone off-centre pull tab.
                Fastener(drum+new Vector3(-.102f,.063f,-.036f),.036f,.035f,navy);
                Fastener(drum+new Vector3(-.102f,.063f,-.065f),.025f,.01f,ivory,2,6);
                Fastener(drum+new Vector3(-.102f,.063f,-.074f),.012f,.008f,navy,0,6);

                var mesh=new Mesh{name="Tide reservoir"};
                mesh.SetVertices(vertices);
                mesh.SetNormals(normals);
                mesh.SetUVs(0,finish);
                mesh.SetColors(colors);
                mesh.SetTriangles(triangles,0);
                mesh.UploadMeshData(true);
                return mesh;
            }
        }
    }
}
