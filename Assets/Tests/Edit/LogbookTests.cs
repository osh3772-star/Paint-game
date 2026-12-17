using System;
using System.IO;
using System.Reflection;
using NUnit.Framework;

public class LogbookTests {
    static readonly Type Book=Type.GetType("Logbook, Assembly-CSharp",true);
    static object Invoke(object b,string method,params object[] args)=>Book.GetMethod(method,BindingFlags.Public|BindingFlags.Static|BindingFlags.Instance).Invoke(b,args);
    static int Int(object b,string key)=>(int)Book.GetField(key).GetValue(b);
    [Test] public void AwardsOnceAndCanPurchaseAllNineUpgrades() {
        var b=Activator.CreateInstance(Book);
        for(int i=0;i<6;i++) {
            Assert.AreEqual(4,Invoke(b,"Record",i,1,81,1,false));
            Assert.AreEqual(4,Invoke(b,"Record",i,3,67,3,true));
            Assert.AreEqual(0,Invoke(b,"Record",i,3,99,2,true));
        }
        Assert.AreEqual(48,Int(b,"parts"));
        Assert.AreEqual(18,Book.GetProperty("Stars").GetValue(b));
        for(int i=0;i<3;i++) {
            for(int j=0;j<3;j++) Assert.IsTrue((bool)Invoke(b,"Upgrade",i));
            Assert.IsFalse((bool)Invoke(b,"Upgrade",i));
        }
        Assert.AreEqual(3,Int(b,"parts"));
        Assert.AreEqual(67,((int[])Book.GetField("times").GetValue(b))[2]);
    }
    static void WithSavePath(Action<string> test) {
        var folder=Path.Combine(Path.GetTempPath(),"jd-recovery-"+Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(folder);
        try {test(Path.Combine(folder,"voyages.json"));}
        finally {Directory.Delete(folder,true);}
    }
    static object ReadAt(string path,string expectedStatus) {
        object[] args={path,null};
        var b=Invoke(null,"Load",args);
        Assert.AreEqual(expectedStatus,args[1]);
        return b;
    }
    [TestCase(false)]
    [TestCase(true)]
    public void SavingAfterTempRecoveryKeepsTheRecoveredGeneration(bool corruptPrimary) {
        WithSavePath(path=>{
            var b=ReadAt(path,"");
            Invoke(b,"Record",0,2,52,2,true);
            Assert.IsTrue((bool)Invoke(b,"Write",path));
            var original=File.ReadAllBytes(path);
            File.Move(path,path+".tmp");
            if(corruptPrimary) File.WriteAllText(path,"{");

            var recovered=ReadAt(path,"restored");
            Assert.AreEqual(1,Int(recovered,"cleared"));
            Invoke(recovered,"Record",1,3,65,3,true);
            Assert.IsTrue((bool)Invoke(recovered,"Write",path));
            Assert.AreEqual(2,Int(ReadAt(path,""),"cleared"));
            Assert.IsTrue(File.Exists(path+".bak"));
            CollectionAssert.AreEqual(original,File.ReadAllBytes(path+".bak"));

            // A second interruption must still leave the recovered generation.
            File.WriteAllText(path,"{");
            Assert.AreEqual(1,Int(ReadAt(path,"restored"),"cleared"));
        });
    }
    [TestCase(".tmp")]
    [TestCase(".bak")]
    public void WriteDoesNotOverwriteOrShadowNewerRecoveryData(string extension) {
        WithSavePath(path=>{
            const string future="{\"version\":77}";
            File.WriteAllText(path,"{");
            File.WriteAllText(path+extension,future);
            var b=ReadAt(path,"newer");
            Assert.IsFalse((bool)Invoke(b,"Write",path));
            Assert.AreEqual("{",File.ReadAllText(path));
            Assert.AreEqual(future,File.ReadAllText(path+extension));
        });
    }
    [Test] public void DiskRoundTripAndRecovery() {
        var folder=Path.Combine(Path.GetTempPath(),"jd-progress-"+Guid.NewGuid().ToString("N"));
        string path=Path.Combine(folder,"voyages.json");
        object Read(string expected)=>ReadAt(path,expected);
        try {
            var prog=Read("");
            Invoke(prog,"Record",0,2,52,2,true);
            Assert.IsTrue((bool)Invoke(prog,"Write",path));
            Invoke(prog,"Record",1,3,65,3,true);
            Invoke(prog,"RecordMatch",2,1,6,2,890);
            Assert.IsTrue((bool)Invoke(prog,"Write",path));
            Assert.AreEqual(2,Int(Read(""),"cleared"));
            Assert.AreEqual(1,Int(Read(""),"won"));
            File.WriteAllText(path,"{");
            var restored=Read("restored");
            Assert.AreEqual(1,Int(restored,"cleared"));
            Assert.IsTrue((bool)Invoke(restored,"Write",path));
            Assert.AreEqual(7,Int(Read(""),"parts"));
            Assert.IsTrue(File.Exists(path+".bak"));
            File.WriteAllText(path,"{\"version\":77}");
            Assert.AreEqual(0,Int(Read("newer"),"cleared"));
            Assert.IsFalse((bool)Invoke(restored,"Write",path));
            Assert.AreEqual("{\"version\":77}",File.ReadAllText(path));
        } finally {
            if(Directory.Exists(folder)) {
                foreach(string file in Directory.EnumerateFiles(folder)) File.Delete(file);
                Directory.Delete(folder);
            }
        }
    }
}
