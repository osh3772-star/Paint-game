using UnityEngine;
using UnityEngine.Rendering;
using System.IO;

// Diagnostic-only offscreen view. Include overlay canvases even with a hidden test window.
public sealed class FrameGrab : MonoBehaviour {
    RenderTexture output;
    Camera source;
    int wait;
    string path;
    public bool saving {get;private set;}
    public void Setup(Camera camera,int width,int height) {
        source=camera;
        output=new RenderTexture(width,height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        output.name="QA";
        source.targetTexture=output;
        foreach(var c in FindObjectsByType<Canvas>(FindObjectsSortMode.None)) if(c.isRootCanvas) {
            c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=source;c.planeDistance=.25f;
        }
    }
    public void Grab(string file) {wait=6;path=file;saving=true;}
    void Update() {
        if(wait<=0 || --wait!=0) return;
        string dest=path;
        AsyncGPUReadback.Request(output,0,TextureFormat.RGBA32,r=>{
            if(r.hasError) Debug.LogError("Render readback failed");
            else {
                var data=new Unity.Collections.NativeArray<Color32>(r.GetData<Color32>(),Unity.Collections.Allocator.Temp);
                int w=r.width,h=r.height;
                // RenderTexture on desktop D3D has a top-left memory origin.
                if(SystemInfo.graphicsUVStartsAtTop) {
                    for(int y=0;y<h/2;y++) for(int x=0;x<w;x++) {
                        int i=y*w+x,j=(h-1-y)*w+x;
                        var t=data[i];data[i]=data[j];data[j]=t;
                    }
                }
                using var bytes=ImageConversion.EncodeNativeArrayToPNG(data,UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_UNorm,(uint)w,(uint)h);
                File.WriteAllBytes(dest,bytes.ToArray());data.Dispose();
            }
            saving=false;
        });
    }
    void OnDestroy() {
        if(source) source.targetTexture=null;
        if(output) {output.Release();Destroy(output);}
    }
}
