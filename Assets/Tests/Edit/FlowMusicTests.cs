using NUnit.Framework;
using UnityEngine;
public class FlowMusicTests {
    [TestCase("Foam")]
    [TestCase("Jetty")]
    [TestCase("Practice")]
    [TestCase("SunPier")]
    [TestCase("Atrium")]
    [TestCase("Station")]
    [TestCase("Works")]
    [TestCase("Surge")]
    [TestCase("Chart")]
    [TestCase("Shoal")]
    [TestCase("Wharf")]
    [TestCase("Reef")]
    [TestCase("Signal")]
    [TestCase("Wreck")]
    [TestCase("Boss")]
    [TestCase("Victory")]
    [TestCase("Retry")]
    [TestCase("Finale")]
    public void StereoStream(string cue) {
        var clip=Resources.Load<AudioClip>("Music/Flow/"+cue);
        Assert.IsNotNull(clip);
        Assert.AreEqual(2,clip.channels);
        Assert.AreEqual(48000,clip.frequency);
        Assert.AreEqual(AudioClipLoadType.Streaming,clip.loadType);
        Assert.Greater(clip.length,cue=="Surge"?60:14);
    }
}
