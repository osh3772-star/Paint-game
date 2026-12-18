using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Object=UnityEngine.Object;

// One neutral armature per player. Tops reference its bones directly, accessories use bind-space sockets.
public sealed class CastRig {
    static readonly Dictionary<(string,Color32,int),Material> paint=new();
    static readonly Dictionary<(string,string),Mesh> fitted=new();
    readonly Dictionary<string,Joint> bones=new();
    public readonly Transform root;

    internal static GameObject Asset(string id) {
        var go=Resources.Load<GameObject>("Cast/"+id);
        if(!go)throw new InvalidOperationException("Missing cast asset "+id);
        return go;
    }
    static void Finish(Renderer r,Material mat) {
        r.sharedMaterial=mat;
        r.shadowCastingMode=ShadowCastingMode.Off;
        r.lightProbeUsage=LightProbeUsage.Off;
        r.reflectionProbeUsage=ReflectionProbeUsage.Off;
        if(r is SkinnedMeshRenderer skin) {
            skin.quality=SkinQuality.Bone4;
            var bounds=skin.localBounds;bounds.Expand(.86f);skin.localBounds=bounds;
        }
    }
    public static Transform Load(string id,Transform parent,Color tint,int tone=0) {
        var obj=Object.Instantiate(Asset(id),parent,false).transform;
        var mat=Surface(id,tint,tone);
        foreach(var r in obj.GetComponentsInChildren<Renderer>()) Finish(r,mat);
        return obj;
    }
    public static Material Paint(string id,Color tint)=>Surface(id,tint,0);
    static Material Surface(string id,Color tint,int tone) {
        var key=(id,(Color32)tint,tone);
        if(!paint.TryGetValue(key,out var mat)||!mat) {
            mat=new Material(Resources.Load<Shader>("CastPaint")){name=id+" dye"};
            mat.mainTexture=Resources.Load<Texture2D>("Cast/"+(id=="second-pistol"?"dual-pistols":id));
            mat.SetColor("_Team",tint);
            mat.SetVector("_SkinGain",Complexion.Gain(id,tone));
            var skin=Asset(id).GetComponentInChildren<SkinnedMeshRenderer>();
            var mesh=skin?skin.sharedMesh:Asset(id).GetComponentInChildren<MeshFilter>().sharedMesh;
            mat.SetFloat("_Pigment",mesh.HasVertexAttribute(VertexAttribute.Color)?1:0);
            paint[key]=mat;
        }
        return mat;
    }

    public sealed class Joint {
        public readonly Transform bone;
        public readonly Vector3 rest;
        readonly Quaternion bind,axis,inverse;
        readonly Transform model;
        public Joint(Transform t,Transform model) {
            bone=t;this.model=model;rest=model.InverseTransformPoint(t.position);
            bind=t.localRotation;axis=Quaternion.Inverse(model.rotation)*t.rotation;inverse=Quaternion.Inverse(axis);
        }
        public void Turn(float x,float y,float z)=>bone.localRotation=bind*inverse*Quaternion.Euler(x,y,z)*axis;
        public void Orient(Quaternion fromRest)=>bone.rotation=model.rotation*fromRest*axis;
        public Vector3 Point=>model.InverseTransformPoint(bone.position);
        public void Position(Vector3 point)=>bone.position=model.TransformPoint(point);
        public Transform Mount() {
            var t=new GameObject(bone.name+"Mount").transform;
            t.SetParent(bone,false);t.localRotation=inverse;
            var size=bone.lossyScale;
            t.localScale=new Vector3(1/size.x,1/size.y,1/size.z);
            return t;
        }
    }
    public CastRig(string id,Transform parent,Color tint,int tone=0) {
        root=Load(id,parent,tint,tone);
        foreach(var t in root.GetComponentsInChildren<Transform>())bones[t.name]=new Joint(t,root);
    }
    public Joint this[string name]=>bones[name];

    public void Dress(string id,Color tint) {
        var template=Asset(id).GetComponentInChildren<SkinnedMeshRenderer>();
        var cloth=new GameObject(id).AddComponent<SkinnedMeshRenderer>();
        cloth.transform.SetParent(root,false);
        cloth.transform.SetLocalPositionAndRotation(template.transform.localPosition,template.transform.localRotation);
        cloth.transform.localScale=template.transform.localScale;
        var bind=template.bones;
        for(int i=0;i<bind.Length;i++)bind[i]=bones[bind[i].name].bone;
        cloth.sharedMesh=template.sharedMesh;
        cloth.bones=bind;cloth.rootBone=bones[template.rootBone.name].bone;
        cloth.localBounds=template.localBounds;
        Finish(cloth,Paint(id,tint));
    }
    public static Mesh Fitted(string id,string cut) {
        var key=(id,cut);
        if(!fitted.TryGetValue(key,out var mesh)||!mesh) {
            var part=Asset(id).transform.Find("Cut_"+cut);
            if(!part)throw new InvalidOperationException("Missing fit "+id+"/"+cut);
            fitted[key]=mesh=part.GetComponent<MeshFilter>().sharedMesh;
        }
        return mesh;
    }
    public static Transform Wear(string id,string cut,Transform socket,Color tint) {
        var go=new GameObject(id);
        go.transform.SetParent(socket,false);
        go.AddComponent<MeshFilter>().sharedMesh=Fitted(id,cut);
        Finish(go.AddComponent<MeshRenderer>(),Paint(id,tint));
        return go.transform;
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

