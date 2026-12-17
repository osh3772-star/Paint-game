using System.Collections;
using UnityEngine;

public partial class Drift {
    [System.Serializable] class DockList { public Dock.Panel[] entries; }
    // Render real runtime instances with no gameplay HUD. The review driver uses an isolated save.
    public IEnumerator DockGallery(FrameGrab grab,string prefix) {
        enabled=false;
        foreach(var canvas in FindObjectsByType<Canvas>(FindObjectsSortMode.None)) canvas.enabled=false;
        Application.targetFrameRate=-1;
        var catalog=JsonUtility.FromJson<DockList>(Resources.Load<TextAsset>("Studio/Incoming/DockIndex").text);
        var at=Vector3.up*160;
        cam.clearFlags=CameraClearFlags.SolidColor;
        cam.backgroundColor=new Color32(25,42,60,255);
        cam.fieldOfView=29;cam.nearClipPlane=.02f;
        Shader.SetGlobalFloat("_Night",0);
        foreach(var e in catalog.entries) {
            var t=IslandArt.Use(e.id,transform,at,new Color32(255,103,48,255));
            var lod=t.GetComponent<LODGroup>();
            var levels=lod.GetLODs();
            var mechanism=t.GetComponent<HarborMotion>();
            if(mechanism) { mechanism.enabled=false;mechanism.Sample(.4f); }
            void Rotate(string name,float x,float y=0,float z=0) {
                var pivot=t.Find(name);
                if(pivot) pivot.localRotation=Quaternion.Euler(x,y,z);
            }
            Rotate("Lid",-105);Rotate("Turret",0,-36);
            Rotate("ArmL",-31);Rotate("ArmR",-29);Rotate("Bell",-16);
            Rotate("WingL",0,0,22);Rotate("WingR",0,0,-22);Rotate("Dish",0,22);
            Rotate("Barrel_Lid",0,0,-74);
            var bounds=levels[0].renderers[0].bounds;
            foreach(var renderer in levels[0].renderers) bounds.Encapsulate(renderer.bounds);
            float radius=Mathf.Max(.25f,bounds.extents.magnitude);
            for(int i=0;i<2;i++) {
                lod.ForceLOD(i);
                var aim=new Vector3(i==0?.64f:-.83f,e.id=="ARN_Spawn_A"||e.id=="OBJ_Exit_A"?1.12f:.42f,1).normalized;
                cam.farClipPlane=radius*6;
                cam.transform.SetPositionAndRotation(bounds.center+aim*(radius*4.48f),Quaternion.LookRotation(-aim));
                if(i>0) foreach(var r in levels[i].renderers) r.sharedMaterial=Dock.Finish(e.id,new Color32(50,172,255,255));
                grab.Grab(prefix+"-"+e.id+"-"+i+".png");
                yield return new WaitUntil(()=>!grab.saving);
            }
            Destroy(t.gameObject);
        }
        Debug.Log("RESULT GALLERY "+catalog.entries.Length);
        Application.Quit();
    }
}
