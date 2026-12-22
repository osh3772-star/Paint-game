using System;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEditor.SceneManagement;
using Object=UnityEngine.Object;

// Every joint of one body in play: Tools/Run.ps1 -Task Crew -Extra "-rigBody","3". Pictures in QA/Crew<body>.
public static partial class RigReview {
    static void Open(string folder,int size) {
        output=Path.GetFullPath(folder);Directory.CreateDirectory(output);
        EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
        config=JsonUtility.FromJson<Rules>(Resources.Load<TextAsset>("Rules").text);
        stage=new GameObject("Stage").transform;
        floor=GameObject.CreatePrimitive(PrimitiveType.Cube);
        floor.transform.position=new Vector3(0,-.5f,0);floor.transform.localScale=new Vector3(60,1,60);
        floor.GetComponent<Renderer>().enabled=false;Physics.SyncTransforms();
        cam=new GameObject("Study").AddComponent<Camera>();
        cam.orthographic=true;cam.allowHDR=false;cam.enabled=false;
        cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=new Color(.36f,.47f,.56f);
        rt=new RenderTexture(size,size,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){antiAliasing=4};
        pixels=new Texture2D(size,size,TextureFormat.RGBA32,false);cam.targetTexture=rt;
    }
    public static void Crew() {
        int body=int.Parse(RunCheck.Arg("-rigBody")??"3");
        Open("QA/Crew"+body,560);
        var plain=new Outfit(body,0,0,0,0,0,0,0);
        void Fail(Action check) {try {check();} catch(Exception e) {Debug.Log("RESULT failed: "+e.Message);}}
        void Drop(Pilot q)=>Object.DestroyImmediate(q.root.gameObject);
        {
            var p=Make(plain,0,true);
            for(int i=0;i<40;i++)p.Show(1/60f);
            for(int i=0;i<3;i++)Shot("stand-"+i,new Vector3(0,.9f,0),new[]{180,140,20}[i],3,2f);
            {
                var q=Make(plain,0);q.velocity=Vector3.forward*6.4f;
                for(int i=0;i<40;i++) {q.root.position+=q.velocity/60f;q.Show(1/60f);}
                q.grounded=false;
                for(int i=0;i<40;i++) {
                    q.vertical=7.4f-23*i/60f;q.root.position+=(q.velocity+Vector3.up*q.vertical)/60f;q.Show(1/60f);
                    if(i%5==2)Shot($"leap-{i/5}",q.Pos+new Vector3(0,.85f,0),8,14,2f);
                }
                Drop(q);
            }
            for(int i=0;i<5;i++)Shot("foot-"+i,new Vector3(i==1?-.1f:0,.17f,0),new[]{180,232,90,20,150}[i],i==4?30:8,.62f);
            Drop(p);
        }
        {
            var p=Make(plain,0);
            var face=new Vector3(0,1.17f,0);
            for(int i=0;i<40;i++)p.Show(1/60f);
            Shot("face-0",face,180,0,.8f);Shot("face-1",face,145,4,.8f);
            p.firing=true;for(int i=0;i<16;i++)p.Show(1/60f);Shot("face-2",face,180,0,.8f);
            p.firing=false;p.hp=30;p.flash=.2f;for(int i=0;i<4;i++)p.Show(1/60f);Shot("face-3",face,180,0,.8f);
            p.flash=0;p.hp=100;p.art.celebrate=true;
            for(int i=0;i<44;i++) {p.Show(1/60f);if(i%9==8)Shot("cheer-"+i/9,new Vector3(0,1f,0),180,2,2.3f);}
            Shot("face-4",face+Vector3.up*.02f,180,0,.8f);Drop(p);
        }
        for(int kit=0;kit<8;kit++) {
            var p=Make(plain,kit);
            for(int i=0;i<30;i++)p.Show(1/60f);
            Shot($"kit{kit}-0",new Vector3(0,.88f,.2f),134,4,2f);
            p.firing=true;p.pitch=6;for(int i=0;i<20;i++)p.Show(1/60f);
            Shot($"kit{kit}-1",new Vector3(0,.88f,.2f),150,4,2f);Shot($"kit{kit}-2",new Vector3(0,.88f,.2f),90,4,2f);Shot($"kit{kit}-3",new Vector3(0,.88f,.2f),330,14,2f);
            Drop(p);
        }
        foreach(int kit in new[]{0,1,2,4,5,6,7}) {
            var p=Make(plain,kit);p.firing=true;p.pitch=4;
            for(int i=0;i<30;i++)p.Show(1/60f);
            Transform At(string n)=>p.walker.GetComponentsInChildren<Transform>().First(t=>t.name==n);
            float Flex(string s)=>Vector3.Angle(At("Fore"+s).position-At("Arm"+s).position,At("Hand"+s).position-At("Fore"+s).position);
            Debug.Log($"FLEX kit={kit} right={Flex("R"):F0} left={Flex("L"):F0} reachR={(At("HandR").position-At("ArmR").position).magnitude:F3} reachL={(At("HandL").position-At("ArmL").position).magnitude:F3} upperR={At("ForeR").position-At("ArmR").position:F2} twistR={Quaternion.Angle(At("WristR").rotation,At("ForeR").rotation):F0} twistL={Quaternion.Angle(At("WristL").rotation,At("ForeL").rotation):F0} upperL={At("ForeL").position-At("ArmL").position:F2}");
            for(int i=0;i<4;i++)Shot($"arm{kit}-{i}",new Vector3(0,.80f,.08f),new[]{180,225,90,40}[i],8,.95f);
            if(kit is 0 or 2 or 5)for(int i=0;i<6;i++)Shot($"bend{kit}-{i}",At(i<3?"ForeL":"ForeR").position,new[]{180,90,130,180,270,230}[i],i%3==2?45:10,.52f);
            Drop(p);
        }
        for(int n=1;n<7;n++) {
            var p=Make(new Outfit(body,0,0,n==1?1:n==2?2:0,n==3?1:n==4?2:0,n==5?1:n==6?2:0,0,0),0,true);
            for(int i=0;i<30;i++)p.Show(1/60f);
            Shot($"wear{n}-0",new Vector3(0,1.2f,0),180,2,1.4f);Shot($"wear{n}-1",new Vector3(0,1.2f,0),75,2,1.4f);Drop(p);
        }
        {
            // One take: stand, sprint, turn back, stop, jump, land.
            var p=Make(plain,0);float speed=0,height=0;Vector3 at=Vector3.zero;int shot=0;
            for(int i=0;i<222;i++) {
                float want=i<12?0:i<60?1:i<96?-1:0;
                speed=Mathf.MoveTowards(speed,want*config.walk,(want==0?46:60)/60f);
                if(i==126)p.vertical=config.jump;
                bool up=i>=126 && (i==126 || height>0);
                if(up) {height=Mathf.Max(0,height+p.vertical/60);p.vertical-=config.gravity/60;if(height<=0)up=false;}
                if(!up) {height=0;p.vertical=-2;}
                p.grounded=!up;p.velocity=new Vector3(0,up?p.vertical:0,speed);
                at+=Vector3.forward*speed/60;p.root.position=at+Vector3.up*height;p.Show(1/60f);
                if(i>=12 && i%3==0)Shot($"take-{shot++:D2}",at+new Vector3(0,1.15f,0),82,2,2.6f);
            }
            Drop(p);
        }
        for(int mode=0;mode<6;mode++) {int m=mode;Fail(()=>Walk(m,60,true,body));}
        for(int mode=0;mode<4;mode++)foreach(int hz in new[]{30,120}) {int m=mode,h=hz;Fail(()=>Walk(m,h,false,body));}
        Fail(()=>Slopes(body));
        Debug.Log("RESULT crew review done");
    }
}
