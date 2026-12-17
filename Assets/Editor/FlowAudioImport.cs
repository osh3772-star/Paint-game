using UnityEditor;
using UnityEngine;

sealed class FlowAudioImport : AssetPostprocessor {
    void OnPreprocessAudio() {
        if(!assetPath.StartsWith("Assets/Resources/Music/Flow/")) return;
        var importer=(AudioImporter)assetImporter;
        importer.forceToMono=false;
        var settings=importer.defaultSampleSettings;
        settings.loadType=AudioClipLoadType.Streaming;
        settings.preloadAudioData=false;
        settings.compressionFormat=AudioCompressionFormat.Vorbis;
        settings.quality=.72f;
        settings.sampleRateSetting=AudioSampleRateSetting.PreserveSampleRate;
        importer.defaultSampleSettings=settings;
    }
}
