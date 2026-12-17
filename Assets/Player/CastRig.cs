using UnityEngine;
using System.Collections.Generic;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// Pose each joint about the model axes, retaining the FBX bone orientation.
public sealed class CastRig {
    static readonly Dictionary<(string,Color32,bool,int),Material> paint=new();
    public static Transform Load(string id,Transform parent,Color tint,bool trim=false,int cloth=0) {
        var root=Object.Instantiate(Resources.Load<GameObject>("Cast/"+id),parent,false).transform;
        var mat=Paint(id,tint,trim,cloth);
        foreach(var r in root.GetComponentsInChildren<Renderer>()) {
            r.sharedMaterial=mat;r.shadowCastingMode=ShadowCastingMode.Off;
            r.lightProbeUsage=LightProbeUsage.Off;r.reflectionProbeUsage=ReflectionProbeUsage.Off;
            if(r is SkinnedMeshRenderer skin) {
                skin.quality=SkinQuality.Bone4;
                var bounds=skin.localBounds;bounds.Expand(.84f);skin.localBounds=bounds;
            }
        }
        return root;
    }
    public static Material Paint(string id,Color tint,bool trim=false,int cloth=0) {
        var key=(id,(Color32)tint,trim,cloth);
        if(!paint.TryGetValue(key,out var mat) || !mat) {
            mat=new Material(Resources.Load<Shader>("CastPaint"));
            mat.mainTexture=Resources.Load<Texture2D>("Cast/"+(id=="second-pistol"?"dual-pistols":id));
            mat.SetColor("_Team",tint);mat.SetFloat("_Trim",trim?1:0);
            Color lining=cloth switch {
                1=>new Color32(6,99,82,255),2=>new Color32(14,32,82,255),
                3=>new Color32(236,231,255,255),4=>new Color32(179,43,89,255),
                _=>Color.clear};
            mat.SetColor("_Lining",lining);
            paint[key]=mat;
        }
        return mat;
    }
    public readonly Transform root;
    readonly Dictionary<string,Joint> bones=new();
    public sealed class Joint {
        public readonly Transform bone;
        readonly Quaternion bind,axis,inverse;
        public Joint(Transform t,Transform model) {
            bone=t;bind=t.localRotation;axis=Quaternion.Inverse(model.rotation)*t.rotation;inverse=Quaternion.Inverse(axis);
        }
        public void Turn(float x,float y,float z) {
            bone.localRotation=bind*inverse*Quaternion.Euler(x,y,z)*axis;
        }
        public Transform Mount() {
            var t=new GameObject(bone.name+"Mount").transform;
            t.SetParent(bone,false);t.localRotation=inverse;
            t.localScale=new Vector3(1/bone.lossyScale.x,1/bone.lossyScale.y,1/bone.lossyScale.z);
            return t;
        }
    }
    public CastRig(string id,Transform parent,Color tint,bool trim=false,int cloth=0) {
        root=Load(id,parent,tint,trim,cloth);
        foreach(var t in root.GetComponentsInChildren<Transform>())bones[t.name]=new Joint(t,root);
    }
    public Joint this[string name]=>bones[name];
    public static Transform Part(string name,Transform socket,Vector3 pos,Vector3 size,Vector3 rotation=default) {
        var t=Load(name,socket,Color.clear);
        t.localPosition=pos;t.localRotation=Quaternion.Euler(rotation);t.localScale=size;
        return t;
    }
}
public sealed class FryRig {
    public readonly Transform root;
    readonly CastRig.Joint tail,left,right,crest;
    public FryRig(Transform parent) {
        var rig=new CastRig("Smallfry",parent,Color.clear);
        root=rig.root;tail=rig["Tail"];left=rig["Fin_L"];right=rig["Fin_R"];crest=rig["Crest"];
    }
    public void Swim(float clock,float motion) {
        float flap=Mathf.Sin(clock*12+motion);
        tail.Turn(flap*14,flap*28,0);left.Turn(0,flap*16,flap*21);right.Turn(0,-flap*16,-flap*21);
        crest.Turn(flap*12,0,0);
    }
}
