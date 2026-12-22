using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEditor.SceneManagement;
using Object=UnityEngine.Object;

// Run with -batchmode -executeMethod RigReview.Run -quit. This builds a private test scene only.
public static partial class RigReview {
    static Camera cam;
    static RenderTexture rt;
    static Texture2D pixels;
    static Transform stage;
    static Rules config;
    static string output;
    static GameObject floor;
    static Pilot Make(Outfit o,int kit,bool hide=false,int seat=0) {
        var p=new Pilot(seat,1,stage,new Color32(232,68,49,255),config,o.Code);
        p.kit=kit;p.pitch=0;
        ((CrewPilot)p.art).hideWeapon=hide;
        p.grounded=true;
        return p;
    }
    static void Shot(string label,Vector3 center,float yaw,float pitch=3,float span=2.1f) {
        cam.orthographicSize=span*.5f;
        var view=Quaternion.Euler(pitch,yaw,0);
        cam.transform.SetPositionAndRotation(center-view*new Vector3(0,0,4.4f),view);
        // Unity can retain the previous rendered skin for a second Camera.Render in one editor frame.
        // Snapshot each live weighted mesh to inspect the precise pose under test.
        var rigs=stage.GetComponentsInChildren<SkinnedMeshRenderer>();
        foreach(var r in rigs) {
            var copy=new GameObject("Sample");copy.transform.SetParent(r.transform,false);
            var f=copy.AddComponent<MeshFilter>();
            f.sharedMesh=new Mesh();r.BakeMesh(f.sharedMesh,true);
            var draw=copy.AddComponent<MeshRenderer>();
            draw.sharedMaterial=r.sharedMaterial;r.enabled=false;
            var block=new MaterialPropertyBlock();r.GetPropertyBlock(block);draw.SetPropertyBlock(block);
        }
        cam.Render();
        foreach(var r in rigs) {
            var f=r.transform.Find("Sample").GetComponent<MeshFilter>();
            Object.DestroyImmediate(f.sharedMesh);Object.DestroyImmediate(f.gameObject);r.enabled=true;
        }
        var prev=RenderTexture.active;
        RenderTexture.active=rt;
        pixels.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);pixels.Apply();
        RenderTexture.active=prev;
        File.WriteAllBytes(Path.Combine(output,label+".png"),pixels.EncodeToPNG());
    }
    static void Expressions() {
        string[] names={"BlinkL","BlinkR","BrowL","BrowR","Smile","Jaw","Resolve","Worry",
                        "GripL","GripR","SpreadL","SpreadR","PeaceL","PeaceR"};
        for(int body=0;body<3;body++) {
            var p=Make(new Outfit(body,0,0,0,0,0,0,0),0,true);
            var r=p.root.GetComponentsInChildren<SkinnedMeshRenderer>().First(s=>s.sharedMesh.blendShapeCount>=names.Length);
            var m=r.sharedMesh;
            var skinWeights=m.boneWeights;
            foreach(string side in new[]{"R","L"})
            foreach(string role in new[]{"Deltoid","Elbow","Twist","Wrist","Knee"}) {
                var index=Array.FindIndex(r.bones,t=>t.name==role+side);
                if(index<0 || !skinWeights.Any(w=>w.boneIndex0==index && w.weight0>.35f))
                    throw new InvalidOperationException($"Missing deform weights {body} {role}{side}");
            }
            Debug.Log($"JOINTS avatar={body} deformers=10 weighted=true");
            int Index(string key)=>Enumerable.Range(0,m.blendShapeCount).First(i=>m.GetBlendShapeName(i).EndsWith(key,StringComparison.Ordinal));
            foreach(var name in names)Index(name);
            p.art.celebrate=true;
            for(int j=0;j<14;j++)p.Show(1/30f);
            foreach(var key in new[]{"Smile","Jaw","BlinkL","BlinkR"})
                if(r.GetBlendShapeWeight(Index(key))<65)throw new Exception($"Missing cheer {body} {key}");
            Shot($"cheer-{body}",new Vector3(0,1.03f,0),180,1,2.18f);
            Object.DestroyImmediate(p.root.gameObject);
        }
        Debug.Log("TIDE facial and hand controls verified");
    }
    static void SkinView() {
        for(int body=0;body<3;body++)for(int tone=0;tone<Outfit.ToneCount;tone++) {
            var p=Make(new Outfit(body,0,0,0,0,0,0,0,0,tone),0,true);
            p.Show(1/60f);
            Shot($"skin{body}-{tone}",new Vector3(0,.824f,0),180,0,1.89f);
            Object.DestroyImmediate(p.root.gameObject);
        }
    }
    static void OutfitView() {
        var looks=new Outfit[]{
            new(0,0,0,0,0,0,0,0),new(1,0,0,0,0,0,0,0),new(2,0,0,0,0,0,0,0),
            new(0,1,1,1,0,1,0,0),new(2,2,2,0,1,0,0,0),new(1,3,3,2,0,2,0,0),
            new(0,4,4,0,2,0,0,0),new(1,4,2,1,1,1,0,0),new(2,3,1,2,2,2,0,0)};
        for(int n=0;n<looks.Length;n++) {
            var p=Make(looks[n],0,true);
            for(int i=0;i<19;i++)p.Show(1/60f);
            var main=p.root.GetComponentsInChildren<SkinnedMeshRenderer>();
            Debug.Log($"WEAR {n} skins={main.Length} bounds={main[0].bounds} garment={main[1].bounds} filters={p.root.GetComponentsInChildren<MeshFilter>().Length}");
            for(int j=0;j<3;j++) Shot($"wear{n}-{j}",new Vector3(0,.865f,0),new[]{180,119,9}[j]);
            Object.DestroyImmediate(p.root.gameObject);
        }
        for(int n=0;n<11;n++) {
            int slot=n<8?n:n==8?0:n==9?5:7;
            var p=Make(new Outfit(n%3,n%5,n%5,0,0,0,0,n>7?7:0),slot);
            for(int i=0;i<20;i++)p.Show(1/60f);
            Shot($"kit{n:D2}-0",new Vector3(0,.84f,.11f),134);
            p.firing=true;p.pitch=6;
            for(int i=0;i<17;i++)p.Show(1/60f);
            Transform hand=p.walker.GetComponentsInChildren<Transform>().First(t=>t.name=="Grip");
            Transform support=p.walker.GetComponentsInChildren<Transform>().First(t=>t.name=="HandLMount");
            Debug.Log($"AIM {n} palm={hand.position:F3} off={support.position:F3} local={hand.InverseTransformPoint(support.position):F3} muzzle={((CrewPilot)p.art).Muzzle:F3} tilt={hand.eulerAngles.x:F2} scale={hand.lossyScale:F2}");
            Shot($"kit{n:D2}-2",new Vector3(0,.88f,.26f),145,1,2.15f);
            Shot($"kit{n:D2}-1",new Vector3(0,.86f,.34f),95,2,2.18f);
            Object.DestroyImmediate(p.root.gameObject);
        }
    }
    static void Walk(int mode,int rate=60,bool shots=true,int body=-1) {
        bool firing=mode==2 || mode==3;
        var p=Make(new Outfit(body<0?mode%3:body,(mode+2)%5,mode%5,0,0,0,0,0),mode%8,false);
        var motion=((CrewPilot)p.art).Motion;
        p.firing=firing;
        Vector3[] travel={Vector3.forward*1.63f,Vector3.forward*config.walk,Vector3.right*config.strafe,
            Vector3.back*config.strafe,Vector3.forward*4f,Vector3.zero};
        var speed=travel[mode];
        float dt=1f/rate;
        Vector3[] prev=new Vector3[2];bool[] locked=new bool[2];
        int samples=0,clips=0,unsupported=0;
        float slide=0,low=99,high=-99,worstY=0;
        var skins=p.root.GetComponentsInChildren<SkinnedMeshRenderer>();
        var mesh=new Mesh();
        int n=0;
        for(int j=0;j<rate*2;j++) {
            bool leap=mode==4 && j>=rate*.5f && j<rate*1.2f;
            float elapsed=j*dt-.5f;
            p.grounded=!leap;
            p.vertical=leap?8.05f-elapsed*23:-2;
            p.velocity=speed;
            p.root.position=speed*(j*dt)+Vector3.up*(leap?8.05f*elapsed-11.5f*elapsed*elapsed:0);
            p.Show(dt);
            if(leap && elapsed>.21f && motion.Flight<.95f)throw new InvalidOperationException($"Lost air pose at {elapsed}");
            if(j<rate*.48f)continue;
            if(!motion.Planted(0) && !motion.Planted(1))unsupported++;
            for(int side=0;side<2;side++) {
                Vector3 point=p.walker.TransformPoint(motion.Ankle(side));
                bool down=motion.Planted(side);
                if(down && locked[side]) {
                    samples++;
                    var drift=point-prev[side];drift.y=0;
                    slide=Mathf.Max(slide,drift.magnitude);
                    worstY=Mathf.Max(worstY,Mathf.Abs(point.y-.112f));
                }
                prev[side]=point;locked[side]=down;
            }
            {
                skins[0].BakeMesh(mesh,true);
                float minY=float.PositiveInfinity;
                var pose=skins[0].transform.localToWorldMatrix;
                foreach(var v in mesh.vertices)minY=Mathf.Min(minY,pose.MultiplyPoint3x4(v).y);
                if(minY<-.01f)clips++;
                low=Mathf.Min(low,minY);high=Mathf.Max(high,minY);
            }
            if(shots && j>=30 && (j-30)%(mode==0?4:mode==4?4:2)==0 && n<14) {
                Shot($"step{(body<0?"":body+"_")}{mode}-{n++:D2}",p.Pos+new Vector3(0,.837f,.117f),mode==2?177:mode==5?185:82,2,2.012f);
            }
        }
        if(mode==0 && unsupported!=0 || mode==1 && unsupported==0)
            throw new InvalidOperationException($"Unexpected airborne samples {unsupported} for gait {mode} at {rate} Hz");
        Debug.Log($"STEP {mode} free={unsupported} {rate}hz plant={samples} drift={slide:F5} yError={worstY:F5} bottom={low:F4}/{high:F4} clipped={clips}");
        if(mode<4 && (samples<1 || slide>.001f || worstY>.004f || clips!=0))
            throw new InvalidOperationException($"Bad contact for {mode} at {rate}");
        Object.DestroyImmediate(mesh);Object.DestroyImmediate(p.root.gameObject);
    }
    static void Transitions() {
        var p=Make(new Outfit(0,4,1,2,1,1,1,0),6);
        float dt=1/60f;
        var pilot=(CrewPilot)p.art;
        var air=pilot.Motion;
        foreach(var form in new[]{Form.Walk,Form.Skim,Form.Flow,Form.Climb,Form.Slowed,Form.Walk}) {
            p.form=form;
            p.velocity=Vector3.forward*3;
            for(int j=0;j<18;j++)p.Show(dt);
            var gear=p.walker.GetComponentsInChildren<Transform>(true).Where(t=>t.name=="Grip");
            if(gear.Count()!=2 || gear.Any(t=>t.gameObject.activeInHierarchy==p.Diving))
                throw new InvalidOperationException($"Weapon visibility on {form}");
            if(form==Form.Flow) {
                p.velocity=Vector3.zero;p.Show(dt);
                if(p.walker.gameObject.activeSelf || p.drop.gameObject.activeSelf)
                    throw new InvalidOperationException("Stationary submerged remote rig is visible");
                p.localView=true;p.Show(dt);
                if(!p.drop.gameObject.activeSelf)throw new InvalidOperationException("Owner cannot see submerged squid");
                Shot("form-HiddenOwner",new Vector3(0,.05f,0),0,54,1.33f);
                p.localView=false;
                p.velocity=Vector3.forward*5;p.Show(dt);
            }
            if(p.walker.gameObject.activeSelf==p.Diving || p.drop.gameObject.activeSelf!=p.Diving)
                throw new InvalidOperationException("Form overlap "+form);
            if(p.Diving) {
                var submerged=p.root.GetComponentsInChildren<Renderer>();
                if(submerged.Length!=1 || !(submerged[0] is SkinnedMeshRenderer jet) || jet.bones.Length!=12)
                    throw new InvalidOperationException("Invalid swim rig "+form);
                Shot("form-"+form,new Vector3(0,form==Form.Climb?.38f:.16f,0),27,form==Form.Climb?8:41,1.48f);
                Shot("side-"+form,new Vector3(0,form==Form.Climb?.38f:.16f,0),91,6,1.48f);
                continue;
            }
            if(!p.Diving && (Quaternion.Angle(p.walker.localRotation,Quaternion.identity)>.01f ||
                Mathf.Abs(p.walker.localScale.y-1)>.001f))throw new InvalidOperationException("Emerging pose");
            var skin=p.walker.GetComponentsInChildren<SkinnedMeshRenderer>().First(s=>s.name.EndsWith("Skin"));
            var head=skin.bones.Single(t=>t.name=="Head");
            var headMount=head.Find("HeadMount");
            var idx=Array.IndexOf(skin.bones,head);
            var weighted=skin.sharedMesh.boneWeights;
            // Anchor the socket test at the crown. Jaw and cheek vertices also have
            // full Head weight but move relative to the skull while smiling.
            var vertices=skin.sharedMesh.vertices;
            int vertex=Enumerable.Range(0,weighted.Length)
                .Where(i=>weighted[i].boneIndex0==idx && weighted[i].weight0>.999f)
                .OrderByDescending(i=>vertices[i].y).First();
            var target=head.TransformPoint(skin.sharedMesh.bindposes[idx].MultiplyPoint3x4(skin.sharedMesh.vertices[vertex]));
            var mesh=new Mesh();
            // Bake in rig space, since the render transform also includes the swim scale.
            skin.BakeMesh(mesh,true);
            var world=skin.transform.TransformPoint(mesh.vertices[vertex]);
            float gap=(head.position-headMount.position).magnitude, error=(world-target).magnitude;
            Debug.Log($"BIND {form} socket={gap:F6} skin={error:F6}");
            if(gap>.0001f || error>.0001f)throw new InvalidOperationException("Detached headgear "+form);
            Object.DestroyImmediate(mesh);
            Shot("form-"+form,new Vector3(0,.89f,0),109,4,2.14f);
        }
        p.art.celebrate=true;p.Show(dt);
        Shot("pose-victory",new Vector3(0,1.06f,0),162,0,2.34f);
        p.art.celebrate=false;p.art.defeat=true;p.Show(dt);
        Shot("pose-loss",new Vector3(0,.86f,0),138,0,2.1f);
        p.art.defeat=false;
        int feet=0;
        for(int i=0;i<180;i++) {
            p.yaw=i*2;
            p.Show(dt);
            if(air.Planted(0) || air.Planted(1))feet++;
        }
        if(feet<90)throw new InvalidOperationException("No support during turn");
        p.body.enabled=false;p.flight=.4f;
        for(int i=0;i<16;i++)p.Show(dt);
        if(air.Flight<.98f)throw new InvalidOperationException("Transfer pose");
        p.flight=0;p.Warp(Vector3.forward*8);
        p.Show(dt);
        if(air.Planted(0) || air.Planted(1))throw new InvalidOperationException("Teleport carried a planted foot");
        Debug.Log($"VERIFY states=6 pivotSupport={feet} teleport=true");
        Object.DestroyImmediate(p.root.gameObject);
    }
    static void Slopes(int body=0) {
        // Same rise/run as the two central ramps in Court.BaseLayout.
        foreach(int sign in new[]{-1,1}) {
            var r=Quaternion.Euler(-sign*Mathf.Atan(.5f)*Mathf.Rad2Deg,0,0);
            var normal=r*Vector3.up;
            floor.transform.SetPositionAndRotation(normal*-.5f,r);
            Physics.SyncTransforms();
            foreach(int hz in new[]{30,60,120}) {
                var p=Make(new Outfit(body,1,4,0,0,0,0,0),0);
                var motion=((CrewPilot)p.art).Motion;
                var skin=p.walker.GetComponentsInChildren<SkinnedMeshRenderer>().First(s=>s.name.EndsWith("Skin"));
                var m=new Mesh();
                float low=1,high=-1,drift=0;
                int count=0;
                var previous=new Vector3[2];var support=new bool[2];
                for(int i=0;i<2*hz;i++) {
                    float z=config.walk*i/hz;
                    p.velocity=Vector3.forward*config.walk;
                    p.root.position=new Vector3(0,.035f+sign*z*.5f,z);
                    p.Show(1f/hz);
                    if(i<hz*.4f)continue;
                    skin.BakeMesh(m,true);
                    var mat=skin.transform.localToWorldMatrix;
                    float min=float.PositiveInfinity;
                    foreach(var v in m.vertices)min=Mathf.Min(min,Vector3.Dot(normal,mat.MultiplyPoint3x4(v)));
                    low=Mathf.Min(low,min);
                    for(int s=0;s<2;s++) {
                        bool down=motion.Planted(s);
                        var point=p.walker.TransformPoint(motion.Ankle(s));
                        if(down) {
                            high=Mathf.Max(high,min);
                            if(support[s]) {
                                count++;
                                drift=Mathf.Max(drift,(point-previous[s]).magnitude);
                            }
                        }
                        previous[s]=point;support[s]=down;
                    }
                }
                Object.DestroyImmediate(m);Object.DestroyImmediate(p.root.gameObject);
                if(count==0 || drift>.002f || low<-.005f || high>.005f)
                    throw new InvalidOperationException($"Ramp footing {sign}/{hz} drift={drift} bottom={low}/{high}");
                Debug.Log($"SLOPE dir={sign} hz={hz} contact={count} drift={drift:F5} min={low:F4} max={high:F4}");
            }
        }
        floor.transform.SetPositionAndRotation(Vector3.down*.5f,Quaternion.identity);
        Physics.SyncTransforms();
    }
    public static void Run() {
        if(!Application.isBatchMode)throw new InvalidOperationException("Use a separate batch editor");
        output=Path.GetFullPath(RunCheck.Arg("-rigOut","QA/RigReview"));
        Directory.CreateDirectory(output);
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        config=JsonUtility.FromJson<Rules>(Resources.Load<TextAsset>("Rules").text);
        stage=new GameObject("Stage").transform;
        floor=GameObject.CreatePrimitive(PrimitiveType.Cube);
        floor.transform.SetPositionAndRotation(new Vector3(0,-.5f,0),Quaternion.identity);
        floor.transform.localScale=new Vector3(60,1,60);
        floor.GetComponent<Renderer>().enabled=false;
        Physics.SyncTransforms();
        cam=new GameObject("Study").AddComponent<Camera>();
        cam.orthographic=true;cam.allowHDR=false;cam.enabled=false;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=new Color(.14f,.208f,.29f);
        rt=new RenderTexture(520,520,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        pixels=new Texture2D(520,520,TextureFormat.RGBA32,false);
        try {
            cam.targetTexture=rt;
            Expressions();
            SkinView();
            Slopes();
            if(RunCheck.Arg("-rigFast")=="1")return;
            OutfitView();
            Transitions();
            for(int mode=0;mode<6;mode++)Walk(mode);
            for(int mode=0;mode<4;mode++)foreach(int hz in new[]{30,120})Walk(mode,hz,false);
        } finally {
            cam.targetTexture=null;
            Object.DestroyImmediate(rt);Object.DestroyImmediate(pixels);
        }
    }
}
