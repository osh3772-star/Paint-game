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

    static readonly int swingID=Shader.PropertyToID("_Swing");
    static readonly int gazeID=Shader.PropertyToID("_Gaze"),jawID=Shader.PropertyToID("_Jaw");
    static readonly string[] poses={"BlinkL","BlinkR","BrowL","BrowR","Smile","Jaw","Resolve","Worry"};
    Renderer locks;
    SkinnedMeshRenderer face;
    MaterialPropertyBlock expression;
    int[] controls;
    float focusLeft,smile,jaw,resolve,worry;
    Vector2 gaze;
    static readonly int moodID=Shader.PropertyToID("_Mood"),cheerID=Shader.PropertyToID("_Cheer");
    static readonly int feelID=Shader.PropertyToID("_Feel"),curlID=Shader.PropertyToID("_Curl"),perkID=Shader.PropertyToID("_Perk");
    // Face, crest and hoodie of the later crew are dyed, drawn and swayed by the _CREW variant of CastPaint.
    static bool Drawn(string id)=>id.EndsWith("popo",StringComparison.OrdinalIgnoreCase);
    readonly bool drawn;
    internal bool Popo=>drawn;
    float grin,scared,lively;
    static float Gate(float t,float a,float b) => Mathf.SmoothStep(0,1,Mathf.InverseLerp(a,b,t));
    static float Blink(float t,float start) => Gate(t,start,start+.069f)*(1-Gate(t,start+.097f,start+.215f));
    void Key(int slot,float value) {
        if(drawn)return;
        int index=controls[slot];
        if(index>=0)face.SetBlendShapeWeight(index,100*Mathf.Clamp01(value));
    }
    internal void Expression(Pilot p,float dt,bool cheer,bool lost,int avatar,FieldMotion motion,bool fitting) {
        if(!face)return;
        float time=motion.Beat, beat=motion.Gesture;
        focusLeft=p.firing || p.rounds>0 || p.charge>.03f?.36f:Mathf.Max(0,focusLeft-dt);
        float focus=focusLeft>0 && !fitting && !cheer && !lost?1:0;
        float response=1-Mathf.Exp(-dt*15);
        float hurt=Gate(p.flash,0,.175f);
        worry=Mathf.Lerp(worry,lost?1:hurt,response);
        resolve=Mathf.Lerp(resolve,focus*(1-worry),response);
        float calm=Mathf.Clamp01(1-resolve-worry);
        float breath=Mathf.Sin(time*2.34f);
        float idle=avatar==0?.89f:avatar==1?.78f:.81f;
        smile=Mathf.Lerp(smile,calm*(cheer?1:Mathf.Lerp(idle+.06f*breath,1,beat)),response);
        float laugh=avatar==1?.83f:avatar==0?.56f:.3f;
        float opening=cheer?.93f+.06f*breath:Mathf.Lerp(avatar==1?.39f:avatar==0?.13f:.048f,laugh,beat);
        jaw=Mathf.Lerp(jaw,Mathf.Max(hurt*.42f,opening*calm+.19f*motion.Flight),response);
        float phase=Mathf.Repeat(time*(1+avatar*.057f),8.39f);
        float blink=Mathf.Max(Blink(phase,3.05f),Blink(phase,6.59f));
        if(avatar==1)blink=Mathf.Max(blink,Blink(phase,6.91f));
        float lids=Mathf.Max(blink,Mathf.Max(hurt,cheer?Gate(motion.CheerTime,.16f,.29f)*(1-Gate(motion.CheerTime,.71f,.88f)): .105f*resolve+.047f*smile));
        float wink=motion.Wink;
        float left=Mathf.Max(lids,avatar==0?wink:0);
        float right=Mathf.Max(lids,avatar==2?wink:0);
        float lift=calm*(.17f+.085f*breath+motion.Flight*.42f);
        Key(0,left);Key(1,right);
        Key(2,lift+.56f*beat*(avatar==0?.18f:1));
        Key(3,lift+.54f*beat*(avatar==2?.15f:1));
        Key(4,smile);Key(5,jaw);Key(6,resolve);Key(7,worry);
        // A glance starts ahead of the head. Let the eyes settle back as
        // the neck catches up. Keep the gaze on the weapon line under fire.
        var target=new Vector2(motion.Eyes*9+motion.Turn*5,
            1.4f*breath-2.4f+3.8f*motion.Flight-2.5f*motion.Landing+1.8f*beat);
        gaze=Vector2.Lerp(gaze,Vector2.ClampMagnitude(target,10)*calm,1-Mathf.Exp(-28*dt));
        scared=hurt;lively=cheer?1:beat;
        if(drawn) {
            grin=Mathf.Lerp(grin,cheer?1:.35f*beat,response);
            // Happy eyes stay shut in an arc for most of a cheer.
            float joy=cheer?Gate(motion.CheerTime,.16f,.29f)*(1-Gate(Mathf.Repeat(motion.CheerTime,2.7f),2.1f,2.25f)):0;
            left=Mathf.Max(left,joy);right=Mathf.Max(right,joy);
            expression.SetVector(gazeID,new Vector4(gaze.x*.0011f,gaze.y*.0010f,left,right));
            expression.SetVector(moodID,new Vector4(smile,resolve,worry,lift*1.5f+.5f*beat));
            expression.SetFloat(cheerID,grin);
        } else
        expression.SetVector(gazeID,new Vector4(gaze.x,gaze.y,left,right));
        expression.SetFloat(jawID,jaw);
        face.SetPropertyBlock(expression);
    }
    MaterialPropertyBlock flow;
    Vector3 previous,velocity,offset;
    float yaw;
    bool started;
    // Substepped spring, so that the lag looks the same at 30 and at 240 frames a second.
    sealed class Sway {
        public Vector3 at,speed;
        readonly float pull,drag,limit;
        public Sway(float pull,float drag,float limit) {this.pull=pull;this.drag=drag;this.limit=limit;}
        public void Step(Vector3 target,float dt) {
            int steps=Mathf.CeilToInt(dt*120);float h=dt/steps;
            for(int i=0;i<steps;i++) {
                speed+=((target-at)*pull-speed*drag)*h;
                at=Vector3.ClampMagnitude(at+speed*h,limit);
            }
        }
        public void Rest() {at=speed=Vector3.zero;}
    }
    readonly Sway petals=new(250,15,.12f),feelers=new(190,7.4f,.17f),curl=new(130,6.2f,.15f),reach=new(210,11,.12f),cords=new(170,8,.11f);
    Vector3 headPath,chestPath,headSpeed,chestSpeed;
    Renderer hoodie;
    MaterialPropertyBlock cloth;
    void Settle() {
        petals.Rest();feelers.Rest();curl.Rest();reach.Rest();cords.Rest();
        headSpeed=chestSpeed=Vector3.zero;
    }
    // Each part follows how its own bone moves: travel pulls it back, a change of speed throws it.
    void Follow(Pilot p,float dt) {
        var top=bones["Head"].bone;var chest=bones["Chest"].bone;
        Vector3 head=top.position+root.up*.3f,body=chest.position;
        var dh=head-headPath;var dc=body-chestPath;
        float turn=Mathf.DeltaAngle(yaw,p.yaw);
        headPath=head;chestPath=body;yaw=p.yaw;
        if(!started || dh.sqrMagnitude>1 || dt>.12f) {Settle();started=true;return;}
        var vh=Vector3.ClampMagnitude(dh/dt,14);var vc=Vector3.ClampMagnitude(dc/dt,14);
        float mix=1-Mathf.Exp(-34*dt);
        var throwHead=(vh-headSpeed)*mix/dt;headSpeed+=(vh-headSpeed)*mix;
        var throwChest=(vc-chestSpeed)*mix/dt;chestSpeed+=(vc-chestSpeed)*mix;
        throwHead=Vector3.ClampMagnitude(throwHead,60);throwChest=Vector3.ClampMagnitude(throwChest,60);
        var spin=root.right*Mathf.Clamp(turn/dt,-620,620);
        // Along their own length the feelers hardly give, or they would sink into the crest.
        var pull=Vector3.Scale(headSpeed,new Vector3(1,.42f,1));var toss=Vector3.Scale(throwHead,new Vector3(1,.42f,1));
        petals.Step(-headSpeed*.0085f-throwHead*.0011f+spin*.00012f+Vector3.up*(.006f*Mathf.Max(0,-headSpeed.y)),dt);
        feelers.Step(-pull*.0115f-toss*.0020f+spin*.00022f,dt);
        curl.Step(-pull*.0100f-toss*.0018f+spin*.00018f,dt);
        cords.Step(-chestSpeed*.0070f-throwChest*.0012f+spin*.00010f,dt);
        // Feelers shoot up on a cheer, pull in on a hit and hang a little when low on health.
        float mood=.030f*lively-.085f*scared-.028f*Mathf.Clamp01((45-p.hp)/45f);
        reach.Step(new Vector3(mood,0,0),dt);
        flow.SetVector(swingID,new Vector4(petals.at.x,petals.at.y,petals.at.z,p.id*1.46f));
        flow.SetVector(feelID,feelers.at);flow.SetVector(curlID,curl.at);flow.SetFloat(perkID,reach.at.x);
        locks.SetPropertyBlock(flow);
        if(hoodie) {
            cloth??=new MaterialPropertyBlock();
            cloth.SetVector(swingID,cords.at);hoodie.SetPropertyBlock(cloth);
        }
    }
    internal void BindHair(Transform t) {
        locks=t.GetComponent<Renderer>();
        flow=new MaterialPropertyBlock();
    }
    public void FollowHair(Pilot p,float dt) {
        if(!locks || dt<=0)return;
        if(drawn) {Follow(p,dt);return;}
        var marker=locks.transform.position-locks.transform.forward*.17f;
        var delta=marker-previous;
        float turn=Mathf.DeltaAngle(yaw,p.yaw);
        previous=marker;yaw=p.yaw;
        if(!started || delta.sqrMagnitude>1 || dt>.12f) {
            offset=velocity=Vector3.zero;started=true;
        } else {
            var travel=Vector3.ClampMagnitude(delta/dt,9);
            var target=-travel*.012f+Vector3.up*(.015f*travel.magnitude);
            target+=root.right*Mathf.Clamp(turn/dt*.00017f,-.098f,.098f);
            // Substep the damped spring so landing and head turns have a soft follow-through.
            target=Vector3.ClampMagnitude(target,.169f);
            int steps=Mathf.CeilToInt(dt*100);
            float h=dt/steps;
            for(int i=0;i<steps;i++) {
                velocity+=((target-offset)*303-velocity*20)*h;
                offset=Vector3.ClampMagnitude(offset+velocity*h,.183f);
            }
        }
        flow.SetVector(swingID,new Vector4(offset.x,offset.y,offset.z,p.id*1.46f));
        locks.SetPropertyBlock(flow);
    }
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
            mat.SetColor("_Team",Gear.Is(id) && tint.a<=0?Gear.Sample:tint);
            mat.SetFloat("_Gear",Gear.Is(id)?1:0);
            mat.SetFloat("_Hair",id.StartsWith("locks-")||id.StartsWith("hair-")?1:0);
            mat.SetFloat("_Fabric",id.StartsWith("shirt-")||id.StartsWith("outfit-")?1:0);
            mat.SetVector("_SkinGain",Complexion.Gain(id,tone));
            if(Drawn(id))mat.EnableKeyword("_CREW");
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
        internal Quaternion Rotation=>Quaternion.Inverse(model.rotation)*bone.rotation*inverse;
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
        if(id is "Inkling" or "InklingVariant" or "Octoling") {
            face=root.GetComponentInChildren<SkinnedMeshRenderer>();
            controls=new int[poses.Length];
            var mesh=face.sharedMesh;
            for(int j=0;j<poses.Length;j++) {
                controls[j]=-1;
                for(int n=0;n<mesh.blendShapeCount;n++) {
                    if(!mesh.GetBlendShapeName(n).EndsWith(poses[j],StringComparison.Ordinal))continue;
                    controls[j]=n;break;
                }
                if(controls[j]<0)Debug.LogWarning("Missing facial control "+poses[j]+" on "+id);
            }
            expression=new MaterialPropertyBlock();
        }
        if(drawn=Drawn(id)) {
            face=root.GetComponentInChildren<SkinnedMeshRenderer>();
            expression=new MaterialPropertyBlock();
        }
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
        if(Drawn(id))hoodie=cloth;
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
    public FryRig(Transform parent,Color dye=default) {
        var rig=new CastRig("Smallfry",parent,dye);
        root=rig.root;tail=rig["Tail"];left=rig["Fin_L"];right=rig["Fin_R"];crest=rig["Crest"];
    }
    public void Swim(float clock,float motion) {
        float flap=Mathf.Sin(clock*12+motion);
        tail.Turn(flap*14,flap*28,0);left.Turn(0,flap*16,flap*21);right.Turn(0,-flap*16,-flap*21);
        crest.Turn(flap*12,0,0);
    }
}

