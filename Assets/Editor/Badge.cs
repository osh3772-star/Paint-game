using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;

public static class Badge {
    [MenuItem("Drift/Render gadget pictures")]
    public static void Gadgets() {
        RigReview.Gadgets();
        AssetDatabase.Refresh();
        Debug.Log("DRIFT gadget pictures");
    }
    [MenuItem("Drift/Render icon")]
    public static void Make() {
        if(!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        string scene=EditorSceneManager.GetActiveScene().path;
        const string path="Assets/Art/Pico.png";
        File.WriteAllBytes(path,RigReview.Icon());
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        var importer=(TextureImporter)AssetImporter.GetAtPath(path);
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.alphaIsTransparency=true;
        importer.SaveAndReimport();
        var image=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        PlayerSettings.SetIcons(NamedBuildTarget.Unknown,new[]{image},IconKind.Any);
        AssetDatabase.SaveAssets();
        if(scene!="") EditorSceneManager.OpenScene(scene);
        Debug.Log("DRIFT icon "+image.width+"x"+image.height);
    }
}
// The application icon, and the pictures of the island gadgets taken from the very models Pico wears.
public static partial class RigReview {
    internal static void Gadgets() {
        const int big=1024;
        Open("QA/Icon",big);
        string[] names={"KIT_Sonar_A","KIT_Shield_A","KIT_Pulse_A"};
        for(int n=0;n<3;n++) {
            var tool=IslandArt.Fixture(names[n],stage.transform,Vector3.zero,new Color(.24f,.88f,.84f));
            var parts=tool.GetComponentsInChildren<Renderer>();var box=parts[0].bounds;
            foreach(var r in parts) box.Encapsulate(r.bounds);
            Color[] On(Color back) {cam.backgroundColor=back;Shot("gear"+n,box.center,152,16,box.size.magnitude*.94f);return pixels.GetPixels();}
            var dark=On(Color.black);var light=On(Color.white);
            var small=new Texture2D(big/2,big/2,TextureFormat.RGBA32,false);
            for(int y=0;y<big/2;y++) for(int x=0;x<big/2;x++) {
                var sum=Vector4.zero;
                for(int k=0;k<4;k++) {
                    int i=(2*y+k/2)*big+2*x+k%2;
                    float cover=1-Mathf.Clamp01((light[i].r-dark[i].r+light[i].g-dark[i].g+light[i].b-dark[i].b)/3);
                    sum+=new Vector4(dark[i].r,dark[i].g,dark[i].b,cover);
                }
                small.SetPixel(x,y,sum.w>.01f?new Color(sum.x/sum.w,sum.y/sum.w,sum.z/sum.w,sum.w/4):Color.clear);
            }
            small.Apply();File.WriteAllBytes("Assets/Resources/Covers/Gear"+n+".png",small.EncodeToPNG());
            Object.DestroyImmediate(tool.gameObject);
        }
    }
    internal static byte[] Icon() {
        const int big=1024,side=512;
        Open("QA/Icon",big);
        var p=Make(new Outfit(3,0,0,0,0,0,0,0),0,true);
        for(int i=0;i<50;i++) p.Show(1/60f);
        // On black and on white: the difference is the coverage.
        Color[] On(Color back) {
            cam.backgroundColor=back;Shot("icon",new Vector3(-.005f,1.185f,0),166,4,1.17f);
            return pixels.GetPixels();
        }
        var dark=On(Color.black);var light=On(Color.white);
        var full=new Color[big*big];
        Vector3[] drops={new(-.55f,.42f,.20f),new(-.36f,.60f,.13f),new(.62f,.30f,.17f),new(.50f,.52f,.10f),new(-.70f,-.05f,.15f),new(.70f,-.12f,.19f),new(.30f,.70f,.08f)};
        for(int y=0;y<big;y++) for(int x=0;x<big;x++) {
            int i=y*big+x;
            float u=(x+.5f)/big*2-1,v=(y+.5f)/big*2-1,r=Mathf.Sqrt(u*u+v*v);
            float Disc(float size)=>Mathf.Clamp01((size-r)*big*.5f+.5f);
            float ink=0;
            foreach(var d in drops) ink+=d.z*d.z/((u-d.x)*(u-d.x)+(v-d.y)*(v-d.y)+.001f);
            var pool=Color.Lerp(new Color(.07f,.20f,.86f),new Color(.16f,.52f,1),v*.5f+.5f);
            pool=Color.Lerp(pool,new Color(.10f,.80f,1),.62f*Mathf.Clamp01((ink-1)*9+.5f));
            var c=Color.Lerp(Drift.Navy,Color.white,Disc(.93f));
            c=Color.Lerp(c,pool,Disc(.865f));
            float a=Disc(.985f);
            // The head may cross the rim, the body stays inside.
            float cover=1-Mathf.Clamp01(((light[i].r-dark[i].r)+(light[i].g-dark[i].g)+(light[i].b-dark[i].b))/3);
            cover*=Disc(Mathf.Lerp(.865f,1.5f,Mathf.SmoothStep(0,1,(v+.22f)/.5f)));
            if(u<-.70f && v<-.13f) cover=0; // fingertips of the waving hand
            var body=cover>.004f?dark[i]/cover:Color.clear;
            c=Color.Lerp(c,body,cover);c.a=Mathf.Max(a,cover);
            full[i]=c;
        }
        var small=new Texture2D(side,side,TextureFormat.RGBA32,false);
        var half=new Color[side*side];
        for(int y=0;y<side;y++) for(int x=0;x<side;x++) {
            var sum=Vector4.zero;
            for(int k=0;k<4;k++) {Color c=full[(2*y+k/2)*big+2*x+k%2];sum+=new Vector4(c.r*c.a,c.g*c.a,c.b*c.a,c.a);}
            half[y*side+x]=sum.w>0?new Color(sum.x/sum.w,sum.y/sum.w,sum.z/sum.w,sum.w/4):Color.clear;
        }
        small.SetPixels(half);small.Apply();
        return small.EncodeToPNG();
    }
}
