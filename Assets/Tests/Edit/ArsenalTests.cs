using NUnit.Framework;
using System;
using System.Linq;
using UnityEngine;

public class ArsenalTests {
    // The part of Rules.json that the arsenal is built from.
    [Serializable] class Trick {public string title,en,note,noteEn;}
    [Serializable] class Kit {public string en;public int sub,ult;public Trick perk,altPerk;}
    [Serializable] class Skill {public string title,en,note,noteEn;public float cells,cost,radius,time;}
    [Serializable] class Table {public float capacity;public Kit[] kits;public Skill[] subs,ults;}
    static Table Read()=>JsonUtility.FromJson<Table>(Resources.Load<TextAsset>("Rules").text);
    [Test] public void EveryWeaponHasItsOwnUltimateAndPerk() {
        var r=Read();
        Assert.AreEqual(8,r.ults.Length);Assert.AreEqual(5,r.subs.Length);
        CollectionAssert.AreEquivalent(Enumerable.Range(0,8),r.kits.Select(k=>k.ult));
        CollectionAssert.AreEquivalent(Enumerable.Range(0,5),r.kits.Select(k=>k.sub).Distinct());
        foreach(var k in r.kits) foreach(var text in new[]{k.perk.title,k.perk.en,k.perk.note,k.perk.noteEn}) Assert.IsNotEmpty(text,k.en);
        foreach(int alt in new[]{5,7}) Assert.IsNotEmpty(r.kits[alt].altPerk.title);
        Assert.AreEqual(8,r.kits.Select(k=>k.perk.title).Distinct().Count());
    }
    [Test] public void SkillsArePayableAndDescribed() {
        var r=Read();
        foreach(var s in r.subs) {
            Assert.That(s.cost,Is.InRange(10f,r.capacity*.8f),s.en);
            Assert.Greater(s.radius,1);Assert.Greater(s.time,0);Assert.IsNotEmpty(s.note);Assert.IsNotEmpty(s.noteEn);
        }
        foreach(var u in r.ults) {
            Assert.Greater(u.cells,8000,u.en);Assert.IsNotEmpty(u.title);Assert.IsNotEmpty(u.note);Assert.IsNotEmpty(u.noteEn);
        }
    }
}
