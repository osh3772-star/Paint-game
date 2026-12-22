using System;
using System.Linq;
using NUnit.Framework;
using UnityEngine;

public sealed class CastTests {
    [TestCase("Inkling",32)]
    [TestCase("InklingVariant",32)]
    [TestCase("Octoling",32)]
    [TestCase("Popo",32)]
    [TestCase("Smallfry",5)]
    public void ImportedSkeleton(string key,int count) {
        var model=Resources.Load<GameObject>("Cast/"+key);
        var skin=model.GetComponentInChildren<SkinnedMeshRenderer>();
        Assert.IsNotNull(skin);
        Assert.IsNotNull(Resources.Load<Texture2D>("Cast/"+key));
        Assert.IsTrue(skin.sharedMesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0));
        Assert.IsTrue(skin.sharedMesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord1));
        Assert.IsTrue(skin.bones.All(b=>b));
        Assert.AreEqual(skin.bones.Length,skin.sharedMesh.bindposes.Length);
        var names=model.GetComponentsInChildren<Transform>().Select(b=>b.name).ToArray();
        string[] expected=count==5?new[]{"Body","Fin_L","Fin_R","Tail","Crest"}:
            new[]{"Root","Hips","Spine","Chest","Neck","Head","CollarR","ArmR","ForeR","HandR","CollarL","ArmL","ForeL","HandL","ThighL","ShinL","FootL","ToeL","ThighR","ShinR","FootR","ToeR",
                "DeltoidR","ElbowR","TwistR","WristR","KneeR","DeltoidL","ElbowL","TwistL","WristL","KneeL"};
        CollectionAssert.IsSubsetOf(expected,names);
        Assert.AreEqual(count,skin.bones.Length);
        CollectionAssert.AreEquivalent(expected,skin.bones.Select(b=>b.name));
        var obj=UnityEngine.Object.Instantiate(model);
        try {
            var r=obj.GetComponentInChildren<SkinnedMeshRenderer>();
            Debug.Log("CAST "+key+" bounds="+r.bounds+" bones="+r.bones.Length);
            Assert.That(r.bounds.size.y,Is.InRange(count==5?.36f:1.22f,count==5?.66f:1.92f));
        } finally {UnityEngine.Object.DestroyImmediate(obj);}
    }
    [Test] public void EveryWearableCombinationUsesOneCutAndOneSharedSkeleton() {
        var outfit=Type.GetType("Outfit, Assembly-CSharp",true);
        var wardrobe=Type.GetType("Wardrobe, Assembly-CSharp",true);
        var read=outfit.GetMethod("Read");var make=wardrobe.GetMethod("Make");
        var root=make.ReturnType.GetField("root");
        var fit=wardrobe.GetMethod("Fit");var hair=wardrobe.GetMethod("Hair");var top=wardrobe.GetMethod("Top");
        var stage=new GameObject("Wardrobe stage");
        string[] styles={"hair-bob","hair-long","hair-spiky","hair-twintail"};
        string[] originals={"locks-gold","locks-ivory","locks-violet"};
        var tint=new Color32(252,117,62,255);
        try {
            // One full period of the look code covers the 3 bodies, 5 hairstyles, 5 tops,
            // 3 hats, 3 headphones and 3 glasses. The higher bits select weapons and buddy.
            for(int i=0;i<2025;i++) {
                object look=read.Invoke(null,new object[]{128+i});
                var args=new[]{look};
                string cut=i/3%5==0?originals[i%3]:styles[i/3%5-1];
                string shape=(i/75%3) switch {1=>"Hat",2=>"Helm",_=>""};
                if(i/225%3>0)shape+="Phones";
                if(shape.Length==0)shape="Bare";
                Assert.AreEqual(cut,hair.Invoke(null,args),i.ToString());
                Assert.AreEqual(shape,fit.Invoke(null,args),i.ToString());
                var rig=make.Invoke(null,new object[]{stage.transform,(Color)tint,look});
                var model=(Transform)root.GetValue(rig);
                var skins=model.GetComponentsInChildren<SkinnedMeshRenderer>(true);
                Assert.AreEqual(2,skins.Length);
                Assert.AreSame(skins[0].rootBone,skins[1].rootBone);
                CollectionAssert.AreEquivalent(skins[0].bones,skins[1].bones);
                Assert.IsTrue(skins.Any(s=>s.name==(string)top.Invoke(null,args)));
                var head=skins[0].bones.Single(b=>b.name=="Head").Find("HeadMount");
                int count=1+(i/75%3==0?0:1)+(i/225%3==0?0:1)+(i/675%3==0?0:1);
                Assert.AreEqual(count,head.childCount);
                Assert.AreEqual(count,model.GetComponentsInChildren<MeshFilter>(true).Length);
                var mesh=head.Find(cut).GetComponent<MeshFilter>().sharedMesh;
                Assert.AreSame(Resources.Load<GameObject>("Cast/"+cut).transform.Find("Cut_"+shape).GetComponent<MeshFilter>().sharedMesh,mesh);
                UnityEngine.Object.DestroyImmediate(model.gameObject);
            }
        } finally {UnityEngine.Object.DestroyImmediate(stage);}
    }
    [Test] public void PopoAlwaysWearsHerOwnCrestAndHoodie() {
        var outfit=Type.GetType("Outfit, Assembly-CSharp",true);var wardrobe=Type.GetType("Wardrobe, Assembly-CSharp",true);
        var read=outfit.GetMethod("Read");var make=wardrobe.GetMethod("Make");
        const int crew=194400*9;
        var stage=new GameObject("Popo stage");
        try {
            for(int i=0;i<2025;i+=3) {
                object look=read.Invoke(null,new object[]{128+crew+i});var args=new[]{look};
                Assert.AreEqual(3,outfit.GetField("body").GetValue(look));
                Assert.AreEqual(128+crew+i,outfit.GetProperty("Code").GetValue(look));
                Assert.AreEqual("locks-popo",wardrobe.GetMethod("Hair").Invoke(null,args));
                Assert.AreEqual("outfit-popo",wardrobe.GetMethod("Top").Invoke(null,args));
                Assert.AreEqual(i/75%3==0?"Bare":"Hat",wardrobe.GetMethod("Fit").Invoke(null,args));
                var rig=make.Invoke(null,new object[]{stage.transform,Color.red,look});
                var model=(Transform)make.ReturnType.GetField("root").GetValue(rig);
                var skins=model.GetComponentsInChildren<SkinnedMeshRenderer>(true);
                Assert.AreEqual(2,skins.Length);
                CollectionAssert.AreEquivalent(skins[0].bones,skins[1].bones);
                Assert.AreEqual(1+(i/75%3==0?0:1)+(i/225%3==0?0:1)+(i/675%3==0?0:1),model.GetComponentsInChildren<MeshFilter>(true).Length);
                UnityEngine.Object.DestroyImmediate(model.gameObject);
            }
        } finally {UnityEngine.Object.DestroyImmediate(stage);}
    }
    [Test] public void SwimFormHasItsOwnMantleFinsAndArms() {
        var model=Resources.Load<GameObject>("Cast/Ripple");
        var skin=model.GetComponentInChildren<SkinnedMeshRenderer>();
        Assert.IsNotNull(Resources.Load<Texture2D>("Cast/Ripple"));
        Assert.AreEqual(1,model.GetComponentsInChildren<Renderer>(true).Length);
        CollectionAssert.AreEquivalent(new[]{"Root","Mantle","FinR","FinL","Jet0","Tip0","Jet1","Tip1","Jet2","Tip2","Jet3","Tip3"},
            skin.bones.Select(b=>b.name));
        Assert.AreEqual(1644,skin.sharedMesh.GetIndexCount(0)/3);
    }
    [Test] public void LoadoutHasNoLegacyPlayer() {
        foreach(string id in new[]{"CHR_Pico_A","CHR_Pico_Flow","CHR_Ripple_A","CHR_Vela_A","CHR_Inkling","CHR_Octoling","CHR_InklingVariant","CHR_Smallfry"})
            Assert.IsNull(Resources.Load<GameObject>("Studio/"+id));
        foreach(string id in new[]{"hair-bob","hair-long","hair-twintail","hair-spiky","outfit-hoodie","outfit-sport","outfit-sailor","outfit-jacket","headphones-pink","headphones-dj","glasses-star","glasses-round","helmet-horn","cap-snapback","InkGun",
                "shooter","roller","charger","bucket","gatling","bow","dual-pistols","brush","umbrella-shield","sword",
                "bomb","bounce-bomb","sticky-bomb","mine","smoke-canister"}) {
            Assert.IsNotNull(Resources.Load<GameObject>("Cast/"+id),id);
            Assert.IsNotNull(Resources.Load<Texture2D>("Cast/"+id),id);
        }
    }
    [Test] public void BothPistolsUseTheSuppliedTexture() {
        var paint=Type.GetType("CastRig, Assembly-CSharp",true).GetMethod("Paint");
        Assert.IsNotNull(Resources.Load<GameObject>("Cast/second-pistol"));
        var mat=(Material)paint.Invoke(null,new object[]{"second-pistol",Color.clear});
        Assert.IsNotNull(mat.mainTexture);
        Assert.AreSame(Resources.Load<Texture2D>("Cast/dual-pistols"),mat.mainTexture);
    }
    [Test] public void TonePreservesOlderOutfitsAndSurvivesPreferenceValidation() {
        var type=Type.GetType("Outfit, Assembly-CSharp",true);
        var read=type.GetMethod("Read");var cycle=type.GetMethod("Cycle");var code=type.GetProperty("Code");
        var tone=type.GetField("tone");var sub=type.GetField("sub");
        var prefs=Type.GetType("Preferences, Assembly-CSharp",true);
        var field=prefs.GetField("look");var validate=prefs.GetMethod("Validate");
        const int per=194400;
        foreach(int n in Enumerable.Range(0,128)) {
            var preset=read.Invoke(null,new object[]{n});
            Assert.AreEqual(0,tone.GetValue(preset));
            Assert.That((int)code.GetValue(preset),Is.InRange(128,128+per-1));
        }
        foreach(int original in new[]{128,129,130,3897,32528,194527}) {
            for(int t=0;t<9;t++) {
                int expected=original+t*per;
                var view=read.Invoke(null,new object[]{expected});
                Assert.AreEqual(t,tone.GetValue(view));
                Assert.AreEqual((original-128)/32400,sub.GetValue(view));
                Assert.AreEqual(expected,code.GetValue(view));
                Assert.AreEqual(original+per*((t+1)%9),cycle.Invoke(view,new object[]{11,1}));
                Assert.AreEqual(original+per*((t+8)%9),cycle.Invoke(view,new object[]{11,-1}));
                for(int slot=0;slot<11;slot++) {
                    var changed=cycle.Invoke(view,new object[]{slot,1});
                    Assert.AreEqual(t,tone.GetValue(read.Invoke(null,new[]{changed})));
                }
                var settings=Activator.CreateInstance(prefs);
                field.SetValue(settings,expected);
                var loaded=JsonUtility.FromJson(JsonUtility.ToJson(settings),prefs);
                validate.Invoke(loaded,null);Assert.AreEqual(expected,field.GetValue(loaded));
            }
        }
        foreach(int invalid in new[]{-1,128+18*per,int.MaxValue})
            Assert.AreEqual(128,code.GetValue(read.Invoke(null,new object[]{invalid})));
    }
    [Test] public void IndependentSlotsAndPersistence() {
        var type=Type.GetType("Outfit, Assembly-CSharp",true);
        var read=type.GetMethod("Read");var cycle=type.GetMethod("Cycle");var code=type.GetProperty("Code");
        int[] steps={1,3,15,75,225,675,2025,4050,8100,16200,32400},sizes={3,5,5,3,3,3,2,2,2,2,6};
        for(int i=0;i<194400;i++) {
            var outfit=read.Invoke(null,new object[]{128+i});
            if((int)code.GetValue(outfit)!=128+i) Assert.Fail("Round trip "+i);
            for(int s=0;s<11;s++) {
                int delta=(i/steps[s])%sizes[s]==sizes[s]-1?1-sizes[s]:1;
                // The fourth character sits in a block of its own after every older look.
                if(s==0 && i%3==2)delta=194400*9-2;
                if((int)cycle.Invoke(outfit,new object[]{s,1})!=128+i+steps[s]*delta)Assert.Fail("Slot "+s+" at "+i);
            }
        }
        var prefs=Type.GetType("Preferences, Assembly-CSharp",true);
        var value=Activator.CreateInstance(prefs);
        var field=prefs.GetField("look");field.SetValue(value,194527);
        var saved=JsonUtility.FromJson(JsonUtility.ToJson(value),prefs);
        prefs.GetMethod("Validate").Invoke(saved,null);
        Assert.AreEqual(194527,field.GetValue(saved));
    }
}
