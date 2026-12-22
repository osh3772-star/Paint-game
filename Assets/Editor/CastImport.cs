using UnityEditor;
using UnityEngine;
sealed class CastImport : AssetPostprocessor {
    const string Folder="Assets/Resources/Cast/";
    void OnPreprocessModel() {
        if(!assetPath.StartsWith(Folder)) return;
        var m=(ModelImporter)assetImporter;
        m.materialImportMode=ModelImporterMaterialImportMode.None;
        m.animationType=ModelImporterAnimationType.Generic;
        m.importAnimation=false;
        m.importCameras=m.importLights=m.importConstraints=false;
        m.preserveHierarchy=true;m.optimizeGameObjects=false;
        m.importTangents=ModelImporterTangents.None;
        m.importNormals=ModelImporterNormals.Import;
        m.isReadable=false;
        if(assetPath.EndsWith("/Popo.fbx"))m.importBlendShapeNormals=ModelImporterNormals.Calculate;
    }
    void OnPreprocessTexture() {
        if(!assetPath.StartsWith(Folder)) return;
        var t=(TextureImporter)assetImporter;
        string key=System.IO.Path.GetFileNameWithoutExtension(assetPath);
        bool face=key is "Inkling" or "InklingVariant" or "Octoling" || key.EndsWith("popo",System.StringComparison.OrdinalIgnoreCase);
        t.sRGBTexture=true;
        t.alphaIsTransparency=false;
        t.alphaSource=face?TextureImporterAlphaSource.FromInput:TextureImporterAlphaSource.None;
        bool gear=Gear.Is(key) || key.StartsWith("popo-");
        t.mipmapEnabled=face || gear;t.wrapMode=TextureWrapMode.Clamp;
        t.maxTextureSize=face?4096:2048;t.filterMode=face || gear?FilterMode.Trilinear:FilterMode.Bilinear;
        t.textureCompression=TextureImporterCompression.CompressedHQ;
    }
}
