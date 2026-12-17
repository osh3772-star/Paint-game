using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// One shared, two-texture material per design and team. Both detail levels use the same rig.
internal static class Dock {
    const string Path="Studio/Incoming/";
    [Serializable] internal class Panel {
        public string id;
        public int pixels,margin;
    }
    [Serializable] class Catalogue { public Panel[] entries; }
    static readonly Dictionary<string,Panel> panels=new();
    static readonly Dictionary<(string,Color32),Material> finishes=new();
    static bool loaded;
    public static Material Finish(string id,Color tint) {
        if(!loaded) {
            var text=Resources.Load<TextAsset>(Path+"DockIndex");
            if(text) foreach(var p in JsonUtility.FromJson<Catalogue>(text.text).entries) panels.Add(p.id,p);
            loaded=true;
        }
        if(!panels.TryGetValue(id,out var panel)) return null;
        var key=(id,(Color32)tint);
        if(finishes.TryGetValue(key,out var result) && result) return result;
        var paint=Resources.Load<Texture2D>(Path+id+"_Paint");
        var surface=Resources.Load<Texture2D>(Path+id+"_Surface");
        if(!paint || !surface) throw new InvalidOperationException("Missing panel for "+id);
        result=new Material(Resources.Load<Shader>("Dock")){name=id+" Finish",enableInstancing=true};
        result.SetTexture("_Paint",paint);
        result.SetTexture("_Surface",surface);
        result.SetColor("_Team",tint);
        result.SetVector("_Layout",new Vector4(panel.pixels,panel.margin,panel.pixels-2*panel.margin,0)/paint.width);
        finishes[key]=result;
        return result;
    }
    public static void Release() {
        foreach(var m in finishes.Values) if(m) {
            if(Application.isPlaying) Object.Destroy(m);else Object.DestroyImmediate(m);
        }
        finishes.Clear();panels.Clear();loaded=false;
    }
    public static Transform Place(GameObject model,Transform parent,Material paint) {
        var t=Object.Instantiate(model,parent,false).transform;
        t.name=model.name;
        foreach(var r in t.GetComponentsInChildren<MeshRenderer>(true)) {
            r.sharedMaterial=paint;
            r.shadowCastingMode=ShadowCastingMode.Off;
            r.receiveShadows=false;
            r.lightProbeUsage=LightProbeUsage.Off;
            r.reflectionProbeUsage=ReflectionProbeUsage.Off;
            r.motionVectorGenerationMode=MotionVectorGenerationMode.Camera;
        }
        return t;
    }
    public static void Bind(Transform root,string name,string anchor) {
        var item=root.Find(name);var target=root.Find(anchor);
        if(item && target) {
            // Preserve model-space offsets even on the half-scale helper.
            item.SetParent(target,true);
        }
    }
    public static void Rig(string id,Transform t) {
        switch(id) {
        case "PRP_Barrel_A":Bind(t,"Barrel_Handle","Barrel_Lid");break;
        case "PRP_Float_A":
            foreach(string n in new[]{"Float_Beacon","Float_ReflX","Float_ReflY","Signal"}) Bind(t,n,"Float_Mast");
            break;
        case "ENM_Puffer_A":Bind(t,"Muzzle","Turret");break;
        case "KIT_Sonar_A":Bind(t,"Signal","Dish");break;
        case "SEA_Crane_A":Bind(t,"Dock","Turn");break;
        case "ARN_Tram_A":
            foreach(var side in new[]{"F","B"}) {
                for(int i=0;i<2;i++) {
                    string axle="Axle_"+side+i;
                    foreach(var wheel in new[]{"_L","_R"}) {
                        Bind(t,"Wheel_"+side+i+wheel,axle);
                        Bind(t,"Suspension_"+side+i+wheel,"Bogie_"+side);
                    }
                    Bind(t,axle,"Bogie_"+side);
                }
            }
            break;
        }
        if(id is "SEA_Beacon_A" or "SEA_Ferry_A" or "SEA_Crane_A" or "PRP_Float_A" or
            "PRP_Net_A" or "PRP_Barrel_A" or "MOD_Pipe_A" or "ARN_Flag_A" or "ARN_Zone_A" or "ARN_Mast_A" or "ARN_Speaker_A" or
            "ARN_Tram_A" or "ARN_Garden_A" or "ARN_Hangar_A") t.gameObject.AddComponent<HarborMotion>().Setup(id);
    }
}
