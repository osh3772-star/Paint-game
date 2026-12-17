using NUnit.Framework;
using System;
using System.Linq;
using UnityEngine;

public class InkTests {
    static Type Field=>Type.GetType("InkField, Assembly-CSharp",true);
    [Test] public void OverwriteKeepsCountsAndReplicationExact() {
        var root=new GameObject("Independent replicas");
        object Make(){
            var plane=new GameObject("Ink test floor").AddComponent<BoxCollider>();
            plane.transform.SetParent(root.transform);
            plane.size=new Vector3(24,1,32);
            var obj=Activator.CreateInstance(Field,Color.red,Color.blue);
            Field.GetMethod("Add").Invoke(obj,new object[]{plane,false});
            Field.GetMethod("Seal").Invoke(obj,new object[]{new System.Collections.Generic.List<Bounds>{
                new Bounds(Vector3.zero,new Vector3(2,1,2))}});
            return obj;
        }
        var first=Make();var second=Make();
        try {
            var op=Field.GetMethod("Apply");
            var type=Field.GetNestedType("Dab");
            var rand=new System.Random(321760);
            for(int i=0;i<240;i++) {
                object stamp=Activator.CreateInstance(type,0,rand.Next(1,3),rand.Next(288),rand.Next(384),rand.Next(2,27));
                var args=new object[]{stamp,false};
                int a=(int)op.Invoke(first,args);
                int b=(int)op.Invoke(second,args);
                Assert.AreEqual(a,b);
                Assert.AreEqual(0,op.Invoke(first,args));
            }
            var bytes=(byte[])Field.GetField("cells").GetValue(first);
            var other=(byte[])Field.GetField("cells").GetValue(second);
            var counts=(int[])Field.GetField("count").GetValue(first);
            Assert.IsTrue(bytes.SequenceEqual(other));
            Assert.AreEqual(24*32*144-4*144,counts[0]);
            for(int i=1;i<=2;i++) Assert.AreEqual(bytes.Count(v=>v==i),counts[i]);
            Assert.AreEqual(4*144,bytes.Count(v=>v==255));
            byte[] packet=(byte[])Field.GetMethod("Pack").Invoke(second,null);
            uint hash=(uint)Field.GetMethod("Checksum").Invoke(second,null);
            Field.GetMethod("Clear").Invoke(first,null);
            Assert.IsFalse((bool)Field.GetMethod("Restore").Invoke(first,new object[]{packet,hash^1u}));
            Assert.AreEqual(0,counts[1]+counts[2]);
            Assert.IsFalse((bool)Field.GetMethod("Restore").Invoke(first,new object[]{new byte[]{3,1},hash}));
            Assert.IsTrue((bool)Field.GetMethod("Restore").Invoke(first,new object[]{packet,hash}));
            CollectionAssert.AreEqual(bytes,other);
            for(int j=1;j<=2;j++) Assert.AreEqual(bytes.Count(v=>v==j),counts[j]);
            Debug.Log($"DRIFT packet={packet.Length} hash={hash:X8}");
            Field.GetMethod("Clear").Invoke(first,null);
            Assert.AreEqual(0,counts[1]+counts[2]);
            Assert.AreEqual(4*144,bytes.Count(v=>v==255));
        } finally {
            ((IDisposable)first).Dispose();((IDisposable)second).Dispose();
            UnityEngine.Object.DestroyImmediate(root);
        }
    }
}
