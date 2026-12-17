using UnityEngine;
using NUnit.Framework;
public class FlowFXTests {
    [TestCase("Spray")]
    [TestCase("Plop")]
    [TestCase("Dive")]
    [TestCase("Hit")]
    [TestCase("Out")]
    [TestCase("Clock")]
    [TestCase("End")]
    [TestCase("Button")]
    [TestCase("Alert")]
    [TestCase("Step")]
    [TestCase("Flow")]
    [TestCase("BossWarn")]
    [TestCase("Blast")]
    [TestCase("Pickup")]
    [TestCase("Heal")]
    [TestCase("Gadget")]
    [TestCase("Ready")]
    [TestCase("Exit")]
    [TestCase("Vault")]
    [TestCase("Upgrade")]
    public void ShortMono(string id) {
        var clip=Resources.Load<AudioClip>("FlowFX/"+id);
        Assert.IsNotNull(clip,id);
        Assert.AreEqual(1,clip.channels);
        Assert.That(clip.length,Is.InRange(.07f,1.2f));
    }
}
