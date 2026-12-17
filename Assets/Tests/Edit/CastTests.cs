using System;
using System.Linq;
using NUnit.Framework;
using UnityEngine;

public sealed class CastTests {
    [TestCase("Inkling",15)]
    [TestCase("InklingVariant",15)]
    [TestCase("Octoling",15)]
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
            new[]{"Root","Chest","Head","ArmR","ForeR","HandR","ArmL","ForeL","HandL","ThighL","ShinL","FootL","ThighR","ShinR","FootR"};
        CollectionAssert.IsSubsetOf(expected,names);
        var obj=UnityEngine.Object.Instantiate(model);
        try {
            var r=obj.GetComponentInChildren<SkinnedMeshRenderer>();
            Debug.Log("CAST "+key+" bounds="+r.bounds+" bones="+r.bones.Length);
            Assert.That(r.bounds.size.y,Is.InRange(count==5?.36f:1.22f,count==5?.66f:1.92f));
        } finally {UnityEngine.Object.DestroyImmediate(obj);}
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
        var mat=(Material)paint.Invoke(null,new object[]{"second-pistol",Color.clear,false,0});
        Assert.IsNotNull(mat.mainTexture);
        Assert.AreSame(Resources.Load<Texture2D>("Cast/dual-pistols"),mat.mainTexture);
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
