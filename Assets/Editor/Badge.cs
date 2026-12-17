using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;

// Render the same original Pico model as the Windows application icon.
public static class Badge {
    [MenuItem("Drift/Render icon")]
    public static void Make() {
        const int side=512;
        const string path="Assets/Art/Pico.png";
        var scene=EditorSceneManager.NewPreviewScene();
        var stage=new GameObject("Badge stage");
        UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(stage,scene);
        var parent=stage.transform;
        var pilot=Pico.Model("CHR_Pico_A",parent,new Color32(255,92,24,255));
        foreach(Transform child in pilot) child.gameObject.SetActive(child.name=="Bell" || child.name=="Crest0");
        pilot.rotation=Quaternion.Euler(0,162,0);
        var lens=new GameObject("Lens").AddComponent<Camera>();
        lens.transform.SetParent(parent,false);
        lens.scene=scene;lens.orthographic=true;lens.orthographicSize=.56f;
        lens.transform.SetPositionAndRotation(new Vector3(0,1.423f,-2.4f),Quaternion.identity);
        lens.clearFlags=CameraClearFlags.SolidColor;
        lens.backgroundColor=Color.clear;lens.allowHDR=false;lens.nearClipPlane=.02f;
        for(int i=0;i<2;i++) {
            var plate=GameObject.CreatePrimitive(PrimitiveType.Sphere);
            plate.transform.SetParent(parent,false);
            plate.transform.position=new Vector3(0,1.42f,.75f-i*.13f);
            plate.transform.localScale=new Vector3(1.09f-i*.088f,1.09f-i*.088f,.06f);
            plate.GetComponent<Renderer>().sharedMaterial=Coat.Get(i==0?Drift.Navy:Drift.Lime);
        }
        var rt=new RenderTexture(side,side,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
        var prev=RenderTexture.active;
        var texture=new Texture2D(side,side,TextureFormat.RGBA32,false);
        try {
            lens.targetTexture=rt;lens.Render();
            RenderTexture.active=rt;texture.ReadPixels(new Rect(0,0,side,side),0,0);texture.Apply();
            Directory.CreateDirectory("Assets/Art");
            File.WriteAllBytes(path,texture.EncodeToPNG());
        } finally {
            RenderTexture.active=prev;lens.targetTexture=null;
            Object.DestroyImmediate(texture);Object.DestroyImmediate(rt);
            EditorSceneManager.ClosePreviewScene(scene);
        }
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        var importer=(TextureImporter)AssetImporter.GetAtPath(path);
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.alphaIsTransparency=true;
        importer.SaveAndReimport();
        var image=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        PlayerSettings.SetIcons(NamedBuildTarget.Unknown,new[]{image},IconKind.Any);
        AssetDatabase.SaveAssets();
        Debug.Log("DRIFT icon "+image.width+"x"+image.height);
    }
}
