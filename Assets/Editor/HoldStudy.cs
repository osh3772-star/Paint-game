using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEngine;
using Object=UnityEngine.Object;

public static partial class RigReview {
    const BindingFlags Any=BindingFlags.NonPublic|BindingFlags.Public|BindingFlags.Instance|BindingFlags.Static;
    const float Low=.30f,Tall=.02f;
    const int Rows=50,Spokes=36;

    // The clothed trunk at rest as a radius per height and direction, and the arm vertices that must stay outside.
    sealed class Trunk {
        readonly float[,] radius=new float[Rows,Spokes];
        readonly float[] axis=new float[Rows];
        readonly Transform chest,spine;
        readonly Matrix4x4 chestRest,spineRest;
        readonly float split;
        public readonly List<string> joints=new();
        struct Sample {public Vector3 at;public BoneWeight w;public int skin,side;}
        readonly List<Sample> samples=new();
        readonly SkinnedMeshRenderer[] skins;
        readonly Matrix4x4[][] binds;
        public Trunk(Transform root) {
            skins=root.GetComponentsInChildren<SkinnedMeshRenderer>().Where(s=>!s.name.StartsWith("locks") && !s.name.Contains("harness") && !s.name.Contains("tank")).ToArray();
            binds=skins.Select(s=>s.sharedMesh.bindposes).ToArray();
            var wear=skins.First(s=>s.name.StartsWith("outfit"));
            int k=Array.IndexOf(skins,wear);
            Matrix4x4 Model(SkinnedMeshRenderer s)=>root.worldToLocalMatrix*s.transform.localToWorldMatrix;
            var toModel=Model(wear);
            int Bone(string n)=>Array.FindIndex(wear.bones,b=>b.name==n);
            int c=Bone("Chest"),sp=Bone("Spine");
            chest=wear.bones[c];spine=wear.bones[sp];
            chestRest=toModel*binds[k][c].inverse;spineRest=toModel*binds[k][sp].inverse;
            split=chestRest.MultiplyPoint3x4(Vector3.zero).y;
            float Share(SkinnedMeshRenderer s,BoneWeight w,Func<string,bool> pick)=>
                (pick(s.bones[w.boneIndex0].name)?w.weight0:0)+(pick(s.bones[w.boneIndex1].name)?w.weight1:0)+
                (pick(s.bones[w.boneIndex2].name)?w.weight2:0)+(pick(s.bones[w.boneIndex3].name)?w.weight3:0);
            bool Core(string n)=>n is "Chest" or "Spine" or "Hips";
            var body=new List<Vector3>();
            {
                var v=wear.sharedMesh.vertices;var w=wear.sharedMesh.boneWeights;
                for(int i=0;i<v.Length;i++) if(Share(wear,w[i],Core)>.95f) body.Add(toModel.MultiplyPoint3x4(v[i]));
            }
            var lo=new float[Rows];var hi=new float[Rows];
            for(int r=0;r<Rows;r++){lo[r]=9;hi[r]=-9;}
            foreach(var q in body) {int r=Row(q.y);if(r<0)continue;lo[r]=Mathf.Min(lo[r],q.z);hi[r]=Mathf.Max(hi[r],q.z);}
            for(int r=0;r<Rows;r++) axis[r]=hi[r]>lo[r]?(lo[r]+hi[r])*.5f:0;
            foreach(var q in body) {int r=Row(q.y);if(r<0)continue;int a=Spoke(q,r);radius[r,a]=Mathf.Max(radius[r,a],new Vector2(q.x,q.z-axis[r]).magnitude);}
            for(int pass=0;pass<3;pass++) for(int r=0;r<Rows;r++) for(int a=0;a<Spokes;a++) if(radius[r,a]==0) {
                float p=radius[r,(a+1)%Spokes],q=radius[r,(a+Spokes-1)%Spokes];
                if(p>0 && q>0) radius[r,a]=(p+q)*.5f;
            }
            for(int s=0;s<skins.Length;s++) {
                var mesh=skins[s].sharedMesh;var v=mesh.vertices;var w=mesh.boneWeights;var m=Model(skins[s]);
                int step=Mathf.Max(1,v.Length/9000);
                for(int side=0;side<2;side++) {
                    string tail=side==0?"R":"L";
                    bool Limb(string n)=>n.EndsWith(tail) && (n.StartsWith("Arm") || n.StartsWith("Fore") || n.StartsWith("Hand") || n.StartsWith("Elbow") || n.StartsWith("Twist") || n.StartsWith("Wrist"));
                    for(int i=0;i<v.Length;i+=step) {
                        if(Share(skins[s],w[i],Limb)<.95f) continue;
                        if(Deep(m.MultiplyPoint3x4(v[i]))>-.004f) continue;
                        samples.Add(new Sample{at=v[i],w=w[i],skin=s,side=side});
                    }
                }
                if(s==k || skins[s].name.StartsWith("Popo")) foreach(string pair in new[]{"Elbow>Fore","Wrist>Hand","Knee>Shin","Shin>Foot","Deltoid>Arm"}) foreach(string tail in new[]{"R","L"}) {
                    string A=pair.Split('>')[0]+tail,B=pair.Split('>')[1]+tail;bool soft=!pair.StartsWith("Shin");
                    int b=Array.FindIndex(skins[s].bones,x=>x.name==B);
                    if(b<0) continue;
                    var sum=Vector3.zero;float total=0;
                    for(int i=0;i<v.Length;i++) {
                        float x=Share(skins[s],w[i],n=>n==A),y=Share(skins[s],w[i],n=>n==B),u=soft?x:Mathf.Min(x,y);
                        if(u>.25f) {sum+=m.MultiplyPoint3x4(v[i])*u;total+=u;}
                    }
                    if(total<3) continue;
                    var joint=(m*binds[s][b].inverse).MultiplyPoint3x4(Vector3.zero);
                    joints.Add($"{skins[s].name} {B}: joint {joint:F3} flesh {sum/total:F3} apart {(joint-sum/total)*100:F1} cm");
                }
            }
        }
        static int Row(float y) {int r=Mathf.FloorToInt((y-Low)/Tall);return r<0 || r>=Rows?-1:r;}
        int Spoke(Vector3 q,int r)=>(int)Mathf.Repeat(Mathf.Atan2(q.x,q.z-axis[r])/(2*Mathf.PI)*Spokes+.5f,Spokes)%Spokes;
        float Deep(Vector3 q) {
            int r=Row(q.y);
            if(r<0) return -1;
            float edge=radius[r,Spoke(q,r)];
            return edge<=0?-1:edge-new Vector2(q.x,q.z-axis[r]).magnitude;
        }
        Matrix4x4 chestBack,spineBack;
        public void Freeze() {
            chestBack=chestRest*chest.worldToLocalMatrix;spineBack=spineRest*spine.worldToLocalMatrix;
        }
        public float Depth(Vector3 world) {
            var q=chestBack.MultiplyPoint3x4(world);
            if(q.y<split) q=spineBack.MultiplyPoint3x4(world);
            return Deep(q);
        }
        public void Measure(out Vector2 sink,out Vector2 worst) {
            Freeze();
            var pose=new Matrix4x4[skins.Length][];
            for(int s=0;s<skins.Length;s++) {
                var b=skins[s].bones;pose[s]=new Matrix4x4[b.Length];
                for(int i=0;i<b.Length;i++) pose[s][i]=b[i].localToWorldMatrix*binds[s][i];
            }
            sink=worst=Vector2.zero;var n=new Vector2();
            foreach(var x in samples) {
                var m=pose[x.skin];
                var at=m[x.w.boneIndex0].MultiplyPoint3x4(x.at)*x.w.weight0;
                if(x.w.weight1>0) at+=m[x.w.boneIndex1].MultiplyPoint3x4(x.at)*x.w.weight1;
                if(x.w.weight2>0) at+=m[x.w.boneIndex2].MultiplyPoint3x4(x.at)*x.w.weight2;
                if(x.w.weight3>0) at+=m[x.w.boneIndex3].MultiplyPoint3x4(x.at)*x.w.weight3;
                float d=Mathf.Max(0,Depth(at)-.006f)*100;
                sink[x.side]+=d*d;n[x.side]++;worst[x.side]=Mathf.Max(worst[x.side],d);
            }
            sink.x/=Mathf.Max(1,n.x);sink.y/=Mathf.Max(1,n.y);
        }
    }

    static Color32[] Frame() {
        cam.Render();
        var prev=RenderTexture.active;RenderTexture.active=rt;
        pixels.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);RenderTexture.active=prev;
        return pixels.GetPixels32();
    }
    static List<GameObject> Still() {
        var made=new List<GameObject>();
        foreach(var r in stage.GetComponentsInChildren<SkinnedMeshRenderer>()) {
            var copy=new GameObject("Sample");copy.transform.SetParent(r.transform,false);
            var mesh=new Mesh();r.BakeMesh(mesh,true);
            copy.AddComponent<MeshFilter>().sharedMesh=mesh;
            var draw=copy.AddComponent<MeshRenderer>();draw.sharedMaterial=r.sharedMaterial;r.enabled=false;
            var block=new MaterialPropertyBlock();r.GetPropertyBlock(block);draw.SetPropertyBlock(block);made.Add(copy);
        }
        return made;
    }
    static void Thaw(List<GameObject> made) {
        foreach(var g in made) {g.transform.parent.GetComponent<SkinnedMeshRenderer>().enabled=true;Object.DestroyImmediate(g.GetComponent<MeshFilter>().sharedMesh);Object.DestroyImmediate(g);}
    }
    static void PlayerLens(Pilot p,float zoom) {
        var aim=p.Aim;var from=(Vector3)typeof(Shoulder).GetMethod("Sight",Any).Invoke(null,new object[]{p,aim})+aim*Vector3.back*4.06f;
        cam.orthographic=false;cam.fieldOfView=zoom;cam.nearClipPlane=.05f;
        cam.transform.SetPositionAndRotation(from,Quaternion.LookRotation(p.root.position+new Vector3(0,.85f,0)-from));
    }
    static Transform[] Tools(Pilot p)=>p.walker.GetComponentsInChildren<Transform>(true).Where(t=>t.name=="Grip" && t.gameObject.activeInHierarchy).ToArray();
    static float Seen(Pilot p) {
        PlayerLens(p,24);
        var made=Still();
        var with=Frame();
        var tools=Tools(p);foreach(var t in tools) t.gameObject.SetActive(false);
        var without=Frame();
        foreach(var t in tools) t.gameObject.SetActive(true);
        Thaw(made);
        int n=0;
        for(int i=0;i<with.Length;i++) if(Mathf.Abs(with[i].r-without[i].r)+Mathf.Abs(with[i].g-without[i].g)+Mathf.Abs(with[i].b-without[i].b)>24) n++;
        return n/(float)with.Length*1000;
    }
    // How far the tool itself reaches into the trunk, in the same squared centimetres.
    static float Stuck(Pilot p,Trunk trunk) {
        float sum=0;int n=0;
        foreach(var t in Tools(p)) foreach(var f in t.GetComponentsInChildren<MeshFilter>()) {
            if(!f.sharedMesh || f.name=="Sample") continue;
            var v=f.sharedMesh.vertices;var m=f.transform.localToWorldMatrix;
            for(int i=0;i<v.Length;i+=Mathf.Max(1,v.Length/250)) {
                float d=Mathf.Max(0,trunk.Depth(m.MultiplyPoint3x4(v[i]))-.004f)*100;sum+=d*d;n++;
            }
        }
        return n==0?0:sum/n;
    }
    static readonly (string name,int kit,int finish,int style)[] holds={
        ("Coral",0,0,0),("Wheel",1,0,1),("Pen",2,0,2),("Pot",3,0,3),("Turbine",4,0,4),("Bow",5,0,5),("Citrus",6,0,6),("Brush",7,0,7),("Foghorn",0,4,8),("Parasol",5,1,13),("Sword",7,2,15)
    };

    public static void Hold() {
        Open("QA/Hold",260);
        var near=(Vector4[])typeof(CrewPilot).GetField("near",Any).GetValue(null);
        var tuck=typeof(CrewPilot).GetField("tuck",Any);
        string only=RunCheck.Arg("-only");bool search=RunCheck.Arg("-search")!="0";
        bool told=false;
        foreach(var h in holds) {
            if(only!=null && !only.Split(',').Contains(h.name)) continue;
            var first=near[h.style];float seen0=0,seenRest=0;
            Pilot p=null;Trunk trunk=null;
            void Fresh() {
                if(p!=null) Object.DestroyImmediate(p.root.gameObject);
                p=Make(new Outfit(3,0,0,0,0,0,0,h.finish),h.kit);
                for(int i=0;i<20;i++) p.Show(1/60f);
                trunk=new Trunk(p.walker);
            }
            void Pose(bool fire,float pitch,float charge,int frames=26) {
                p.firing=fire;p.pitch=pitch;p.charge=charge;
                for(int i=0;i<frames;i++) p.Show(1/60f);
            }
            float Flex(string s) {
                Transform At(string n)=>p.walker.GetComponentsInChildren<Transform>().First(t=>t.name==n);
                return Vector3.Angle(At("Fore"+s).position-At("Arm"+s).position,At("Hand"+s).position-At("Fore"+s).position);
            }
            string note="";
            float Cost(bool talk=false) {
                float cost=0;note="";
                float held=h.kit is 2 or 4 or 5?.6f:0;
                foreach(var (fire,pitch,weight,label) in new[]{(false,0f,.7f,"rest"),(true,4f,1.4f,"aim"),(true,-32f,.5f,"up"),(true,30f,.7f,"down")}) {
                    Pose(fire,pitch,fire?held:0);
                    trunk.Measure(out var sink,out var worst);
                    float stuck=Stuck(p,trunk);
                    cost+=weight*(sink.x+sink.y+2*stuck);
                    float flex=Flex("L");
                    if(fire && pitch==4) cost+=.35f*Mathf.Pow(Mathf.Max(0,30-flex)/30,2);
                    if(talk) note+=$" {label}(R {sink.x:F2}/{worst.x:F1} L {sink.y:F2}/{worst.y:F1} flexL {flex:F0} tool {stuck:F2})";
                    if(fire && pitch!=4) continue;
                    float seen=Seen(p),start=fire?seen0:seenRest;
                    if(start==0) {if(fire) seen0=seen;else seenRest=seen;start=seen;}
                    cost+=(fire?6:2)*Mathf.Pow(Mathf.Max(0,1.5f-seen/Mathf.Max(.01f,start)),2);
                    if(talk) note+=$" seen {seen:F1}/{start:F1}";
                }
                var off=near[h.style]-first;
                cost+=.05f*new Vector3(off.x,off.y,off.z).sqrMagnitude/.01f+.05f*off.w*off.w/400;
                return cost;
            }
            Fresh();Seen(p);Seen(p);
            {
                Pose(true,4,h.kit is 2 or 4 or 5?.6f:0);seen0=Seen(p);Pose(false,0,0);seenRest=Seen(p);
                near[h.style]=first+new Vector4(.09f,-.05f,.05f,12);
                Pose(true,4,h.kit is 2 or 4 or 5?.6f:0);seen0=Mathf.Max(seen0,Seen(p));Pose(false,0,0);seenRest=Mathf.Max(seenRest,Seen(p));near[h.style]=first;
            }
            if(!told) {told=true;foreach(var j in trunk.joints) Debug.Log("JOINT "+j);}
            float best=Cost(true);
            Debug.Log($"HOLD {h.name} before {best:F2}{note}");
            Plates(p,h.name+"-b",Pose);
            if(search) {
                foreach(float turn in new[]{0f,12f,22f}) {
                    var trial=first;trial.w=turn;var keep=near[h.style];near[h.style]=trial;
                    float c=Cost();if(c<best) best=c;else near[h.style]=keep;
                }
                var step=new Vector4(.04f,.04f,.04f,8);
                for(int round=0;round<4;round++,step*=.5f) for(int again=0;again<3;again++) {
                    bool moved=false;
                    for(int axis=0;axis<4;axis++) for(int sign=-1;sign<2;sign+=2) {
                        var keep=near[h.style];var trial=keep;trial[axis]+=sign*step[axis];
                        if(trial.w<0 || trial.w>32 || Mathf.Abs(trial.x-first.x)>.16f || Mathf.Abs(trial.y-first.y)>.16f || Mathf.Abs(trial.z-first.z)>.16f) continue;
                        near[h.style]=trial;float c=Cost();
                        if(c<best-.002f) {best=c;moved=true;} else near[h.style]=keep;
                    }
                    if(!moved) break;
                }
                best=Cost(true);
                var v=near[h.style];
                Debug.Log($"HOLD {h.name} after {best:F2}{note}");
                Debug.Log($"HOLD {h.name} style {h.style} new({v.x:F3}f,{v.y:F3}f,{v.z:F3}f,{v.w:F0})  was {first:F3}");
                Plates(p,h.name+"-a",Pose);
            }
            Object.DestroyImmediate(p.root.gameObject);
        }
        if(RunCheck.Arg("-grid")=="1") foreach(var h in holds) {
            if(h.name is not ("Coral" or "Pen" or "Turbine" or "Foghorn" or "Sword")) continue;
            var first=near[h.style];
            var p=Make(new Outfit(3,0,0,0,0,0,0,h.finish),h.kit);
            for(int i=0;i<20;i++) p.Show(1/60f);
            var trunk=new Trunk(p.walker);var locks=p.walker.GetComponentsInChildren<MeshRenderer>(true).First(r=>r.name=="locks-popo").transform;
            foreach(float size in new[]{1f,.92f}) {
                locks.localScale=Vector3.one*size;
                string table="";
                foreach(float y in new[]{-.16f,-.10f,-.04f,.02f}) {
                    table+=$"\n   y {y:F2}:";
                    foreach(float x in new[]{.02f,.08f,.14f,.20f}) {
                        near[h.style]=new Vector4(x,y,.04f,24);p.firing=true;p.pitch=4;
                        for(int i=0;i<26;i++) p.Show(1/60f);
                        trunk.Measure(out var sink,out var worst);
                        table+=$"  x{x:F2} seen {Seen(p):F1} sink {sink.x+sink.y:F2}";
                    }
                }
                Debug.Log($"GRID {h.name} crest {size:F2}{table}");
            }
            near[h.style]=first;Object.DestroyImmediate(p.root.gameObject);
        }
        Debug.Log("RESULT HOLD done");
    }
    static void Plates(Pilot p,string name,Action<bool,float,float,int> pose) {
        pose(true,4,0,26);
        cam.orthographic=true;
        int k=0;
        foreach(float yaw in new[]{90f,180f,225f,270f}) Shot($"{name}-{k++}",new Vector3(0,.80f,.08f),yaw,8,1.05f);
        PlayerLens(p,24);var made=Still();Frame();Thaw(made);
        pixels.Apply();File.WriteAllBytes(Path.Combine(output,name+"-4.png"),pixels.EncodeToPNG());
        cam.orthographic=true;pose(false,0,0,26);Shot(name+"-5",new Vector3(0,.80f,.08f),90,8,1.05f);
    }
}
