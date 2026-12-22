using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Vector3;
using static EnamelMesh;
[assembly:System.Runtime.CompilerServices.InternalsVisibleTo("Assembly-CSharp-Editor")]

internal static partial class IslandArt {
    const int dark=0x192842,steel=0x357784,ivory=0xfff7df,ice=0xb0e4ef,red=0xff463b,
        sun=0xffc445,neon=0xd1ff48,teal=0x36edc9,blue=0x3851ac,black=0x0d1531;
    static readonly Dictionary<string,GameObject> installed=new();
    public static void Release() {installed.Clear();Dock.Release();ReleaseHarbor();}
    static GameObject Asset(string id) {
        if(!installed.TryGetValue(id,out var value)) installed.Add(id,value=Resources.Load<GameObject>("Studio/Incoming/"+id));
        return value;
    }
    public static bool Installed(string id)=>Asset(id);
    public static Transform Use(string id,Transform parent,Vector3 at,Color tint,float yaw=0) {
        var model=Asset(id);
        if(!model) return null;
        var finish=Dock.Finish(id,tint);
        var t=finish?Dock.Place(model,parent,finish):Pico.Model("Incoming/"+id,parent,tint);
        t.localPosition=at;t.localRotation=Quaternion.Euler(0,yaw,0);
        var small=Asset(id+"_LOD1");
        if(small) {
            var near=t.GetComponentsInChildren<MeshRenderer>(true);
            var low=finish?Dock.Place(small,t,finish):Pico.Model("Incoming/"+id+"_LOD1",t,tint);
            var distant=low.GetComponentsInChildren<MeshRenderer>(true);
            foreach(var child in distant) {
                if(child.transform==low) continue;
                var joint=t.Find(child.name);
                if(!joint) continue;
                child.transform.SetParent(joint,false);
                child.transform.localPosition=Vector3.zero;child.transform.localRotation=Quaternion.identity;
                child.name+="_LOD1";
            }
            var lod=t.gameObject.AddComponent<LODGroup>();
            float threshold=id switch {
                "ARN_Tram_A"=>.39f, "BOS_Carillon_A"=>.24f,
                _ when id.StartsWith("SEA_")||id.StartsWith("ARN_")=>.27f,
                _ when id.StartsWith("ENM_")=>.16f,
                _=>.115f
            };
            lod.SetLODs(new[]{new LOD(threshold,near),new LOD(.005f,distant)});
            lod.RecalculateBounds();
            // Socket transforms of the simplified copy must never drive gameplay.
            if(low.childCount==0 || low.GetComponentInChildren<MeshRenderer>(true)==null) {
                low.gameObject.SetActive(false);
                if(Application.isPlaying) Object.Destroy(low.gameObject);
            }
        }
        if(finish) Dock.Rig(id,t);
        return t;
    }
    static Transform Holder(string name,Transform parent,Vector3 at=default) {
        var t=new GameObject(name).transform;t.SetParent(parent,false);t.localPosition=at;return t;
    }
    public static Transform Ring(Transform parent,Vector3 point,float radius,int color,int interval=0,float thickness=.1f) {
        var m=new EnamelMesh();
        m.Hoop(up*.034f,radius,thickness,color,48,interval);
        return m.Build(parent,"Signal",point);
    }
    static void Eye(EnamelMesh m,float x,float y,float z,float scale,bool boss=false) {
        var p=new Vector3(x,y,z);
        m.Globe(p,new Vector3(.43f,.24f,.12f)*scale,black,12);
        m.Globe(p+forward*(.09f*scale),new Vector3(.26f,.091f,.08f)*scale,boss?neon:red,10);
        m.Globe(p+new Vector3(.06f,.03f,.16f)*scale,new Vector3(.047f,.05f,.027f)*scale,ivory,8);
    }
    static void Gun(EnamelMesh m,Vector3 a,float radius,float extent,int c) {
        Vector3 b=a+forward*extent;
        m.Barrel(a,b,radius*1.2f,radius,steel);
        m.Barrel(b-forward*.08f,b+forward*.06f,radius*1.23f,radius*1.26f,c);
        m.Barrel(b+forward*.06f,b+forward*.072f,radius*.77f,radius*.77f,black);
        m.Barrel(b+forward*.072f,b+forward*.079f,radius*.43f,radius*.43f,red);
    }
    public static Transform Machine(Passage.Unit type,Transform parent,Color tint) {
        string id=type==Passage.Unit.Carillon?"BOS_Carillon_A":"ENM_"+type+"_A";
        var given=Use(id,parent,zero,tint);
        if(given) return given;
        var root=Holder(id,parent);var m=new EnamelMesh();
        switch(type) {
            case Passage.Unit.Skater:
                m.Globe(up*.52f,new(.59f,.42f,.52f),steel,12);
                m.Globe(up*.75f,new(.54f,.29f,.5f),ivory,12);
                m.Barrel(up*.94f,up*1.12f,.22f,.18f,red);
                Eye(m,0,.71f,.439f,1);
                for(int s=-1;s<=1;s+=2) {
                    var rim=new EnamelMesh();
                    var v=right*s;
                    rim.Barrel(v*-.13f,v*.13f,.33f,.33f,black,12);
                    rim.Barrel(v*.13f,v*.159f,.24f,.23f,sun,10);
                    rim.Brick(v*.165f,new(.054f,.32f,.082f),dark);
                    rim.Build(root,s<0?"WheelL":"WheelR",new(.47f*s,.34f,-.09f));
                    m.Barrel(new(.41f*s,.44f,.12f),new(.65f*s,.45f,.61f),.08f,.149f,red);
                    m.Barrel(new(.65f*s,.45f,.61f),new(.47f*s,.49f,.81f),.156f,0,sun);
                }
                Gun(m,new(0,.38f,.39f),.13f,.22f,red);
                Holder("Muzzle",root,new(0,.39f,.73f));
                break;
            case Passage.Unit.Puffer:
                m.Barrel(up*.03f,up*.18f,.69f,.67f,dark,12);
                m.Barrel(up*.18f,up*.43f,.54f,.45f,steel,12);
                m.Barrel(up*.35f,up*.44f,.47f,.47f,sun);
                for(int i=0;i<4;i++) {
                    var v=Radial(i,4);
                    m.Barrel(v*.36f+up*.28f,v*.75f+up*.12f,.14f,.15f,steel,6);
                }
                var turret=new EnamelMesh();
                turret.Globe(up*.52f,new(.64f,.61f,.62f),sun,12);
                for(int i=0;i<9;i++) {
                    var v=new Vector3(Mathf.Cos(i*.785f),Mathf.Sin(i*.785f),0);
                    if(v.y<-.45f || i==8) continue;
                    turret.Barrel(up*.5f+v*.51f,up*.5f+v*.85f,.165f,0,red,7);
                }
                Eye(turret,0,.71f,.51f,1.13f);
                Gun(turret,new(0,.34f,.41f),.18f,.37f,ivory);
                turret.Build(root,"Turret",up*.43f);
                Holder("Muzzle",root,new(0,.77f,.87f));
                break;
            case Passage.Unit.Ray:
                m.Globe(up*.36f,new(.46f,.36f,.62f),blue,12);
                m.Globe(up*.43f,new(.39f,.33f,.54f),ice,10);
                Eye(m,0,.38f,.5f,.88f);
                m.Barrel(up*.4f+back*.2f,up*.58f+back*1.03f,.15f,.036f,dark,8);
                for(int s=-1;s<=1;s+=2) {
                    var fin=new EnamelMesh();
                    var edge=new Vector3(s*.85f,.09f,-.18f);
                    fin.Barrel(zero,edge,.36f,.1f,steel,6);
                    fin.Barrel(edge,edge+new Vector3(.14f*s,.21f,-.12f),.12f,0,teal,6);
                    fin.Build(root,s<0?"WingL":"WingR",new(.32f*s,.43f,0));
                }
                m.Globe(up*.11f,new(.23f,.14f,.34f),teal,10);
                Holder("Muzzle",root,new(0,.1f,.31f));
                break;
            default:
                m.Barrel(up*.2f,up*1.15f,1.66f,1.35f,dark,16);
                m.Barrel(up*.39f,up*.62f,1.71f,1.69f,red,16);
                m.Globe(up*1.99f,new(1.51f,1.33f,1.29f),steel,16);
                m.Barrel(up*2.04f,up*2.98f,1.68f,1.45f,sun,14);
                m.Barrel(up*2.92f,up*3.11f,1.56f,1.57f,ivory,14);
                for(int j=0;j<8;j++) {
                    var v=Radial(j,8);
                    m.Barrel(up*3+v*1.22f,up*3.89f+v*1.39f,.26f,.1f,sun,7);
                    m.Globe(up*3.85f+v*1.4f,one*.15f,red,6);
                }
                Eye(m,0,2.56f,1.46f,2.67f,true);
                for(int s=-1;s<=1;s+=2) {
                    var arm=new EnamelMesh();
                    arm.Globe(zero,one*.62f,red,10);
                    arm.Barrel(down*.42f,down*1.35f+forward*.41f,.31f,.45f,dark,8);
                    arm.Globe(down*1.46f+forward*.43f,new(.56f,.53f,.58f),sun,12);
                    Gun(arm,new(0,-1.45f,.66f),.33f,.41f,red);
                    arm.Build(root,s<0?"ArmL":"ArmR",new(s*1.8f,2.3f,0));
                }
                var bell=new EnamelMesh();
                bell.Barrel(down*.15f,down*.94f,.3f,.61f,sun,14);
                bell.Barrel(down*.9f,down*1.03f,.62f,.68f,ivory,14);
                bell.Globe(down*1.07f,one*.23f,red,10);
                bell.Build(root,"Bell",new(0,1.96f,1.36f));
                Holder("Muzzle",root,new(0,1.05f,1.88f));Holder("Core",root,new(0,1.74f,1.87f));
                break;
        }
        m.Build(root,"Body");
        return root;
    }
    public static Transform Fixture(string id,Transform parent,Vector3 position,Color tint) {
        var given=Use(id,parent,position,tint);
        if(given) return given;
        var root=Holder(id,parent,position);var m=new EnamelMesh();
        if(id=="COL_Star_A") {
            for(int j=0;j<10;j++) {
                Vector3 Spoke(int k) {
                    float a=k*Mathf.PI/5,r=k%2==0?.37f:.18f;
                    return new(Mathf.Sin(a)*r,Mathf.Cos(a)*r,0);
                }
                var a=Spoke(j);var b=Spoke(j+1);
                m.Tri(forward*.15f,b,a,j%2==0?sun:0xffeb83);
                m.Tri(back*.15f,a,b,j%2==0?0xffec70:sun);
            }
            m.Globe(forward*.127f,new(.082f,.082f,.045f),ivory,8);
        } else if(id=="OBJ_Relay_A") {
            m.Barrel(up*.02f,up*.2f,.59f,.58f,dark,12);
            m.Barrel(up*.2f,up*.47f,.46f,.3f,ice,12);
            m.Barrel(up*.44f,up*1.58f,.23f,.19f,steel);
            m.Barrel(up*1.15f,up*1.42f,.26f,.26f,ivory);
            var rot=new EnamelMesh();
            rot.Globe(zero,new(.38f,.53f,.38f),neon,8);
            for(int s=-1;s<=1;s+=2) rot.Brick(right*s*.46f,new(.17f,.48f,.18f),ivory,new(0,0,-27*s));
            rot.Build(root,"Rotor",up*1.93f);
            Holder("Signal",root,up*2.3f);
        } else if(id=="OBJ_Coffer_A") {
            m.Brick(up*.28f,new(1.15f,.53f,.79f),dark);
            m.Brick(up*.3f,new(1.19f,.2f,.81f),sun);
            m.Brick(new(0,.47f,-.412f),new(.23f,.26f,.06f),ivory);
            var lid=new EnamelMesh();
            lid.Brick(new(0,.15f,-.4f),new(1.15f,.27f,.79f),sun);
            for(int s=-1;s<=1;s+=2) lid.Brick(new(.38f*s,.17f,-.4f),new(.13f,.32f,.82f),dark);
            lid.Build(root,"Lid",new(0,.54f,.4f));
            Holder("Dock",root,up*.62f);
        } else if(id=="OBJ_Cell_A") {
            m.Barrel(up*.06f,up*.77f,.31f,.31f,ivory,10);
            m.Barrel(up*.27f,up*.56f,.331f,.331f,teal,10);
            m.Globe(up*.77f,new(.19f,.17f,.19f),teal,8);
            for(int j=0;j<4;j++) {
                m.Brick(Radial(j,4)*.325f+up*.42f,new(.2f,.062f,.052f),dark,new(0,90*j,0));
                m.Brick(Radial(j,4)*.325f+up*.42f,new(.062f,.2f,.052f),dark,new(0,90*j,0));
            }
        } else if(id=="OBJ_Exit_A") {
            m.Hoop(up*.026f,1.47f,.34f,dark,36,12);
            var rot=new EnamelMesh();
            rot.Hoop(up*.052f,1.38f,.16f,ice,36,6);
            rot.Build(root,"Rotor");
            Holder("Signal",root,up*.16f);
        } else {
            m.Barrel(back*.21f,forward*.08f,.16f,.28f,dark);
            m.Barrel(forward*.08f,forward*.19f,.31f,.23f,id=="KIT_Pulse_A"?red:id=="KIT_Shield_A"?ice:teal);
            m.Globe(forward*.196f,new(.12f,.12f,.072f),neon,8);
        }
        m.Build(root,"Body");return root;
    }
}
