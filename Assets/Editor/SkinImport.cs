using System;
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

// Generated UI art lives in Assets/Art/UI. UISkin.json names the sprites the game draws and their nine-slice borders.
public sealed class SkinImport:AssetPostprocessor {
    const string Root="Assets/Art/UI/",Map=Root+"UISkin.json",Asset="Assets/Resources/UISkin.asset";
    [Serializable] sealed class Entry {public string key,file,note;public int[] border,outset;public float scale;public bool team;}
    static Vector4 Four(int[] v)=>v!=null && v.Length==4?new Vector4(v[0],v[1],v[2],v[3]):Vector4.zero;
    [Serializable] sealed class Data {public Entry[] entries;}

    void OnPreprocessTexture() {
        if(!assetPath.StartsWith(Root)) return;
        var t=(TextureImporter)assetImporter;
        t.textureType=TextureImporterType.Sprite;
        t.spriteImportMode=SpriteImportMode.Single;
        t.mipmapEnabled=false;
        t.alphaIsTransparency=true;
        t.npotScale=TextureImporterNPOTScale.None;
        t.wrapMode=TextureWrapMode.Clamp;
        t.filterMode=FilterMode.Bilinear;
        t.textureCompression=TextureImporterCompression.CompressedHQ;
        t.maxTextureSize=2048;
        t.isReadable=false;
        var s=new TextureImporterSettings();
        t.ReadTextureSettings(s);
        s.spriteMeshType=SpriteMeshType.FullRect;
        s.spriteAlignment=(int)SpriteAlignment.Center;
        t.SetTextureSettings(s);
    }
    static void OnPostprocessAllAssets(string[] imported,string[] deleted,string[] moved,string[] from) {
        if(Application.isBatchMode || pending) return;
        foreach(var p in imported) if(p==Map) {pending=true;EditorApplication.delayCall+=()=>{pending=false;Build();};return;}
    }
    static bool pending;

    [MenuItem("Drift/UI/Build skin")]
    public static void Build() {
        var data=JsonUtility.FromJson<Data>(File.ReadAllText(Map));
        var list=new List<UISkin.Entry>();
        var borders=new Dictionary<string,Vector4>();
        var keys=new HashSet<string>();
        int problems=0;
        foreach(var e in data.entries) {
            string path=Root+e.file;
            var border=Four(e.border);
            if(!keys.Add(e.key)) {Debug.LogError("UISkin: duplicate key "+e.key);problems++;continue;}
            if(borders.TryGetValue(path,out var shared) && shared!=border) {Debug.LogError($"UISkin: {e.key} gives {path} a second border");problems++;continue;}
            borders[path]=border;
            if(AssetImporter.GetAtPath(path) is not TextureImporter importer) {Debug.LogError("UISkin: missing "+path);problems++;continue;}
            if(importer.spriteBorder!=border) {importer.spriteBorder=border;importer.SaveAndReimport();}
            var sprite=AssetDatabase.LoadAssetAtPath<Sprite>(path);
            if(!sprite) {Debug.LogError("UISkin: not a sprite "+path);problems++;continue;}
            var size=sprite.rect.size;
            if(border.x+border.z>=size.x || border.y+border.w>=size.y) {Debug.LogError($"UISkin: {e.key} border {border} does not fit {size}");problems++;}
            var outset=Four(e.outset);
            if(outset.x+outset.z>=size.x || outset.y+outset.w>=size.y) {Debug.LogError($"UISkin: {e.key} outset {outset} does not fit {size}");problems++;}
            list.Add(new UISkin.Entry{key=e.key,sprite=sprite,scale=e.scale,team=e.team,outset=outset});
        }
        var skin=AssetDatabase.LoadAssetAtPath<UISkin>(Asset);
        if(!skin) {skin=ScriptableObject.CreateInstance<UISkin>();AssetDatabase.CreateAsset(skin,Asset);}
        skin.entries=list.ToArray();
        EditorUtility.SetDirty(skin);
        AssetDatabase.SaveAssets();
        Debug.Log($"UISKIN {(problems==0?"OK":"PROBLEMS "+problems)} {list.Count}/{data.entries.Length}");
        if(Application.isBatchMode && problems>0) throw new InvalidDataException("UISkin.json has "+problems+" problems");
    }
}
