using UnityEditor;
using UnityEngine;
public sealed class CoverImport:AssetPostprocessor {
    void OnPreprocessTexture() {
        if(!assetPath.StartsWith("Assets/Resources/Covers/")) return;
        var t=(TextureImporter)assetImporter;
        t.npotScale=TextureImporterNPOTScale.None;
        t.mipmapEnabled=false;
        t.textureCompression=TextureImporterCompression.CompressedHQ;
        t.wrapMode=TextureWrapMode.Clamp;
        t.maxTextureSize=2048;
        t.isReadable=false;
    }
}
