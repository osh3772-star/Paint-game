using System;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;

public static class Workshop {
    const string Main = "Assets/Scenes/Harbor.unity";
    public static void Install() {
        var r = UnityEditor.PackageManager.Client.AddAndRemove(new [] {
            "com.unity.netcode.gameobjects@2.14.0","com.unity.services.multiplayer@2.5.1"
        },new[]{"com.unity.visualscripting","com.unity.collab-proxy"});
        EditorApplication.update += () => {
            if (!r.IsCompleted) return;
            if (r.Error != null) Debug.LogError(r.Error.message);
            EditorApplication.Exit(r.Error == null ? 0 : 1);
        };
    }
    [MenuItem("Drift/Prepare scenes")]
    public static void Setup() {
        PlayerSettings.companyName="JellyDrift";
        PlayerSettings.productName="JellyDrift";
        PlayerSettings.bundleVersion="1.0.0";
        PlayerSettings.runInBackground=true;
        PlayerSettings.fullScreenMode=FullScreenMode.Windowed;
        PlayerSettings.defaultScreenWidth=1280;
        PlayerSettings.defaultScreenHeight=720;
        PlayerSettings.SetApplicationIdentifier(UnityEditor.Build.NamedBuildTarget.Standalone,"dev.jellydrift.harbor");
        var scene=EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects);
        var cam=Camera.main;
        cam.GetUniversalAdditionalCameraData().renderPostProcessing=true;
        cam.transform.SetPositionAndRotation(new Vector3(0,3,-6),Quaternion.Euler(18,0,0));
        var volume=new GameObject("Daylight").AddComponent<Volume>();
        volume.isGlobal=true;
        volume.sharedProfile=AssetDatabase.LoadAssetAtPath<VolumeProfile>("Assets/Settings/SampleSceneProfile.asset");
        var stage=GameObject.CreatePrimitive(PrimitiveType.Cube);
        stage.name="Platform";stage.transform.localScale=new Vector3(14,1,14);
        stage.transform.position=Vector3.down*.5f;
        new GameObject("Harbor").AddComponent<Drift>();
        QualitySettings.SetQualityLevel(QualitySettings.names.Length-1);
        if (!GraphicsSettings.currentRenderPipeline || !volume.sharedProfile || !cam.GetUniversalAdditionalCameraData().renderPostProcessing)
            throw new Exception("Missing URP defaults");
        EditorSceneManager.SaveScene(scene,Main);
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Main,true)};
        AssetDatabase.SaveAssets();
        Debug.Log($"DRIFT {GraphicsSettings.currentRenderPipeline.name} tier {QualitySettings.GetQualityLevel()} post FX {volume.sharedProfile.name}");
    }
    const string Trial="Assets/Scenes/StormLab.unity";
    [MenuItem("Drift/Prepare stress scene")]
    public static void TrialScene() {
        PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64,false);
        PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64,new[]{GraphicsDeviceType.Direct3D11});
        var sample="Assets/Resources/Bead.mat";
        if(!AssetDatabase.LoadAssetAtPath<Material>(sample)) {
            var pigment=new Material(Resources.Load<Shader>("Coat")){enableInstancing=true};
            AssetDatabase.CreateAsset(pigment,sample);
        }
        var s=EditorSceneManager.OpenScene(Main);
        GameObject.Find("Harbor").AddComponent<StormLab>();
        if(!EditorSceneManager.SaveScene(s,Trial,true)) throw new Exception("Writing benchmark scene failed");
        EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Main,true),new EditorBuildSettingsScene(Trial,true)};
        AssetDatabase.SaveAssets();
        Debug.Log("DRIFT created "+Trial);
    }
    public static void Icon()=>Badge.Make();
    public static void Gadgets()=>Badge.Gadgets();
    public static void Models() {
        foreach(var guid in AssetDatabase.FindAssets("t:Model",new[]{"Assets/Resources/Studio"})) {
            var path=AssetDatabase.GUIDToAssetPath(guid);
            var obj=AssetDatabase.LoadAssetAtPath<GameObject>(path);
            Debug.Log($"DRIFT {obj.name} scale {obj.transform.localScale} angles {obj.transform.eulerAngles}");
            foreach(var m in obj.GetComponentsInChildren<MeshRenderer>()) {
                var mesh=m.GetComponent<MeshFilter>().sharedMesh;
                Debug.Log($"DRIFT {m.name} pivot {m.transform.position} bounds {m.bounds.center} {m.bounds.size} mats {string.Join(",",System.Array.ConvertAll(m.sharedMaterials,v=>v?v.name:"?"))} colors {mesh.colors.Length}");
            }
        }
    }
    public static void ArtIntake()=>ArtDelivery.TestIntake();
    public static void Probe() {
        EditorSceneManager.OpenScene(Main);
        EditorApplication.EnterPlaymode();
    }
    public static void Skin()=>SkinImport.Build();
    public static void Crew()=>RigReview.Crew();
    public static void Hold()=>RigReview.Hold();
    [MenuItem("Drift/Build Windows")]
    public static void Build() {
        SkinImport.Build();
        var r=BuildPipeline.BuildPlayer(new BuildPlayerOptions{
            scenes=new[]{Main,Trial},locationPathName=(System.Environment.GetEnvironmentVariable("JD_OUT")??"Builds/Windows")+"/JellyDrift.exe",
            target=BuildTarget.StandaloneWindows64,options=BuildOptions.CompressWithLz4});
        if(r.summary.result!=BuildResult.Succeeded) throw new Exception(r.summary.result.ToString());
        Debug.Log("DRIFT OK "+r.summary.totalSize);
    }
}

