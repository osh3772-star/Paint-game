using UnityEditor;
using UnityEngine;
using System.IO;

sealed class DockImport : AssetPostprocessor {
    const string PathPrefix="Assets/Resources/Studio/Incoming/";
    bool IsPacked => assetPath.StartsWith(PathPrefix) && File.Exists(PathPrefix+Path.GetFileNameWithoutExtension(assetPath).Replace("_LOD1","")+"_Paint.png");
    void OnPreprocessModel() {
        if(!IsPacked) return;
        var mi=(ModelImporter)assetImporter;
        mi.animationType=ModelImporterAnimationType.None;
        mi.importAnimation=false;
        mi.importCameras=false;mi.importLights=false;mi.importConstraints=false;
        mi.materialImportMode=ModelImporterMaterialImportMode.None;
        mi.addCollider=false;mi.generateSecondaryUV=false;
        mi.importNormals=ModelImporterNormals.Import;
        mi.importTangents=ModelImporterTangents.CalculateMikk;
        mi.preserveHierarchy=true;
        mi.isReadable=false;
    }
    void OnPreprocessTexture() {
        if(!assetPath.StartsWith(PathPrefix)) return;
        var tx=(TextureImporter)assetImporter;
        tx.textureType=TextureImporterType.Default;
        tx.sRGBTexture=assetPath.EndsWith("_Paint.png");
        tx.alphaSource=TextureImporterAlphaSource.FromInput;
        tx.alphaIsTransparency=false;tx.mipmapEnabled=true;
        tx.wrapMode=TextureWrapMode.Clamp;
        tx.filterMode=FilterMode.Trilinear;
        tx.anisoLevel=1;
        tx.maxTextureSize=1024;
        tx.isReadable=false;
        tx.textureCompression=TextureImporterCompression.Compressed;
    }
}
