using NUnit.Framework;
using UnityEngine;
using UnityEditor;

public class Checks {
    [Test] public void HasEntryScene() {
        Assert.IsTrue(EditorBuildSettings.scenes[0].enabled);
        Assert.IsTrue(EditorBuildSettings.scenes[0].path.EndsWith("Harbor.unity"));
        Assert.IsNotNull(Resources.Load<TextAsset>("Rules"));
    }
}
