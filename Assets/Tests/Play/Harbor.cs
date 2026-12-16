using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using System.Collections;
using UnityEngine.SceneManagement;
using System.Linq;
using System;
public class Harbor {
    static object Get(object target,string key)=>target.GetType().GetField(key).GetValue(target);
    static void Set(object target,string key,object val)=>target.GetType().GetField(key).SetValue(target,val);
    [UnityTest] public IEnumerator PaintAndClimb() {
        yield return SceneManager.LoadSceneAsync("Harbor");
        yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        var p=Get(game,"me");
        var field=Get(game,"field");
        var ctrl=Activator.CreateInstance(game.GetType().Assembly.GetType("Orders"));
        Set(ctrl,"shoot",true);
        Set(game,"forced",ctrl);
        yield return new WaitForSeconds(.25f);
        var count=(int[])Get(field,"count");
        Assert.Greater(count[1],0);
        Assert.IsTrue(UnityEngine.Object.FindObjectsByType<UnityEngine.UI.Text>(FindObjectsSortMode.None).Any(t=>t.text.Contains("%")));
        var splat=field.GetType().GetMethod("Splat",new[]{typeof(RaycastHit),typeof(int),typeof(float)});
        Assert.IsTrue(Physics.Raycast(new Vector3(0,1,-4),Vector3.forward,out var wall,3,1));
        Assert.AreEqual(0,splat.Invoke(field,new object[]{wall,1,2f}));
        Assert.IsTrue(Physics.Raycast(new Vector3(0,1,-3),Vector3.down,out var ground,3,1));
        int first=(int)splat.Invoke(field,new object[]{ground,2,.8f});
        Assert.Greater(first,0);
        Assert.AreEqual(0,splat.Invoke(field,new object[]{ground,2,.8f}));
        Assert.AreEqual(first,splat.Invoke(field,new object[]{ground,1,.8f}));
        p.GetType().GetMethod("Warp").Invoke(p,new object[]{new Vector3(0,.02f,-3)});
        Set(p,"tank",5f);Set(ctrl,"shoot",false);Set(ctrl,"dive",true);Set(ctrl,"move",Vector2.up);
        Set(game,"forced",ctrl);
        bool climb=false;
        float top=0;
        var tr=(Transform)Get(p,"root");
        for(float t=0;t<1.02f;t+=Time.deltaTime) {
            yield return null;
            climb|=Get(p,"form").ToString()=="Climb";
            top=Mathf.Max(top,tr.position.y);
        }
        Debug.Log($"DRIFT cells {count[1]}/{count[0]}, climb={climb}, peak={top} tank={Get(p,"tank")}");
        Assert.IsTrue(climb);Assert.Greater(top,1.7f);Assert.Greater((float)Get(p,"tank"),5);
    }
}
