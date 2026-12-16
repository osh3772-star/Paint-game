using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using System.Collections;
using UnityEngine.SceneManagement;
public class Harbor {
    [UnityTest] public IEnumerator EnterHarbor() {
        yield return SceneManager.LoadSceneAsync("Harbor");
        yield return null;
        Assert.IsNotNull(GameObject.Find("Harbor").GetComponent("Drift"));
        Assert.IsNotNull(Camera.main);
    }
}
