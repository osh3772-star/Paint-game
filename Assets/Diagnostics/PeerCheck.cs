using UnityEngine;
using System;
using System.Collections;
using System.IO;
using System.Threading.Tasks;
public class PeerCheck : MonoBehaviour {
    public static readonly bool Active=RunCheck.Arg("-jdPeer")!=null;
    public static readonly int Index=int.Parse(RunCheck.Arg("-jdPeer","0"));
    public static readonly int Count=int.Parse(RunCheck.Arg("-jdCount","2"));
    public static readonly int Late=int.Parse(RunCheck.Arg("-jdLate","0"));
    public static readonly int Drop=int.Parse(RunCheck.Arg("-jdDrop","-1"));
    public static readonly int Break=int.Parse(RunCheck.Arg("-jdBreak","-1"));
    public static readonly int HostLeave=int.Parse(RunCheck.Arg("-jdHostLeave","0"));
    public static readonly int Version=int.Parse(RunCheck.Arg("-jdOld","-1"));
    public static readonly bool Mixed=RunCheck.Arg("-jdMix")=="1";
    public static string FileName=>RunCheck.Arg("-jdMeet",Path.GetFullPath(Path.Combine(Application.dataPath,"../../../QA",RunCheck.Arg("-jdTag","test")+".join")));
    public static bool Cloud=>RunCheck.Arg("-jdCloud")=="1";
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Launch() {
        if(Active) new GameObject("Peers").AddComponent<PeerCheck>();
    }
    public static void Exit(int status) {
#if UNITY_EDITOR
        UnityEditor.EditorApplication.Exit(status);
#else
        Application.Quit(status);
#endif
    }
    async Task Begin(Drift g) {
        try {
            var link=new Link{map=int.Parse(RunCheck.Arg("-jdMap","0")),rule=int.Parse(RunCheck.Arg("-jdRule","0")),withBots=RunCheck.Arg("-jdBots")=="1",kit=RunCheck.Arg("-jdMix")=="1"?Index%8:0,nick="QA"+Index,delay=int.Parse(RunCheck.Arg("-jdDelay","0")),loss=int.Parse(RunCheck.Arg("-jdLoss","0"))};
            if(Cloud) await Link.Login();
            if(Index==0) {
                await link.Open(true,null,!Cloud,RunCheck.Arg("-jdPassword"));
                if(link.error==null) File.WriteAllText(FileName,Cloud?link.code:"127.0.0.1");
            } else {
                for(int i=0;i<300 && !File.Exists(FileName);i++) await Task.Delay(150);
                if(Index>=Count-Late) {
                    for(int i=0;i<400 && !File.Exists(FileName+".live");i++) await Task.Delay(150);
                    await Task.Delay(3700+(Count-Index)*1300);
                }
                await link.Open(false,File.ReadAllText(FileName),!Cloud,RunCheck.Arg("-jdPassword"));
            }
            if(link.error!=null) throw new Exception(link.error);
            Debug.Log("DRIFT Link started: "+link.host);
            g.Probe(link);
        } catch(Exception ex) {Debug.LogError(ex);Exit(2);}
    }
    IEnumerator Start() {
        yield return null;
        var task=Begin(FindFirstObjectByType<Drift>());
        yield return new WaitUntil(()=>task.IsCompleted);
    }
}
