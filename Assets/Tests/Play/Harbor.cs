using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using System.Collections;
using UnityEngine.SceneManagement;
using System.Linq;
public class Harbor {
    [UnityTest] public IEnumerator PaintAndScore() {
        yield return SceneManager.LoadSceneAsync("Harbor");
        yield return null;
        var game=GameObject.Find("Harbor").GetComponent("Drift");
        Assert.IsNotNull(game);
        Assert.IsNotNull(Camera.main);
        var fire=game.GetType().GetMethod("Fire");
        int painted=(int)fire.Invoke(game,new object[]{1});
        Assert.Greater(painted,0);
        yield return new WaitForSeconds(.2f);
        var label=Object.FindObjectsByType<UnityEngine.UI.Text>(FindObjectsSortMode.None).First(t=>t.text.Contains("%"));
        Assert.IsFalse(label.text.StartsWith("0.00%"));
        Debug.Log("DRIFT Painted "+painted+" cells · "+label.text);
        Assert.AreEqual(0,(int)fire.Invoke(game,new object[]{1}));
        yield return new WaitForSeconds(.2f);
        Assert.AreEqual(painted,(int)fire.Invoke(game,new object[]{2}));
        yield return null;
        var field=game.GetType().GetField("field").GetValue(game);
        var count=(int[])field.GetType().GetField("count").GetValue(field);
        Assert.AreEqual(0,count[1]);
        Assert.AreEqual(painted,count[2]);
    }
}
