using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using System.IO;

// Diagnostic-only offscreen view. Include overlay canvases even with a hidden test window.
public sealed class FrameGrab : MonoBehaviour {
    RenderTexture output;
    Camera source;
    int wait;
    public bool verifyGpu;
    public int verified,failed,different;
    uint previous;
    string path;
    public bool saving {get;private set;}
    public void Setup(Camera camera,int width,int height) {
        source=camera;
        output=new RenderTexture(width,height,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        output.name="QA";
        // A camera takes its sample count from the target, so measure what the player sees.
        output.antiAliasing=(GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset)?.msaaSampleCount??1;
        source.targetTexture=output;
        source.enabled=false;
        foreach(var c in FindObjectsByType<Canvas>(FindObjectsSortMode.None)) if(c.isRootCanvas) {
            c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=source;c.planeDistance=.16f;
        }
    }
    // Written in the same frame, for strips of consecutive frames.
    public string instant;
    public void Grab(string file,int frames=6) {wait=frames;path=file;saving=true;}
    void LateUpdate() {
        if(!source) return;
        Canvas.ForceUpdateCanvases();
        source.Render();
        if(verifyGpu) {
            // A one-pixel fence on the center lane forces completion without encoding whole frames.
            var copy=AsyncGPUReadback.Request(output,0,output.width*47/100,1,output.height*42/100,1,0,1);
            copy.WaitForCompletion();
            if(!copy.done || copy.hasError) failed++;
            else {
                uint current=copy.GetData<uint>()[0];verified++;
                if(current!=previous) different++;
                previous=current;
            }
        }
        if(instant!=null) {
            var now=AsyncGPUReadback.Request(output,0,TextureFormat.RGBA32);now.WaitForCompletion();
            using var png=ImageConversion.EncodeNativeArrayToPNG(now.GetData<Color32>(),UnityEngine.Experimental.Rendering.GraphicsFormat.R8G8B8A8_UNorm,(uint)output.width,(uint)output.height);
            File.WriteAllBytes(instant,png.ToArray());instant=null;
        }
        if(wait<=0 || --wait!=0) return;
        string dest=path;
        AsyncGPUReadback.Request(output,0,TextureFormat.RGBA32,r=>{
            if(r.hasError) Debug.LogError("Render readback failed");
            else {
                var data=new Unity.Collections.NativeArray<Color32>(r.GetData<Color32>(),Unity.Collections.Allocator.Temp);
                int w=r.width,h=r.height;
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
