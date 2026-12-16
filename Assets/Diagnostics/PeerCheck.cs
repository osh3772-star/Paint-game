using UnityEngine;
using System;
using System.Collections;
using System.IO;
using System.Threading.Tasks;
public class PeerCheck : MonoBehaviour {
    public static readonly bool Active=RunCheck.Arg("-jdPeer")!=null;
    public static int Index=>int.Parse(RunCheck.Arg("-jdPeer","0"));
    public static int Count=>int.Parse(RunCheck.Arg("-jdCount","2"));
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
            var link=new Link{kit=RunCheck.Arg("-jdMix")=="1"?Index%8:0,nick="QA"+Index,delay=int.Parse(RunCheck.Arg("-jdDelay","0")),loss=int.Parse(RunCheck.Arg("-jdLoss","0"))};
            if(Index==0) {
                await link.Open(true,null,!Cloud);
                if(link.error==null) File.WriteAllText(FileName,Cloud?link.code:"127.0.0.1");
            } else {
                for(int i=0;i<300 && !File.Exists(FileName);i++) await Task.Delay(150);
                await link.Open(false,File.ReadAllText(FileName),!Cloud);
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
