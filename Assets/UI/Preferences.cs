using System;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
[Serializable] public sealed class Preferences {
    const string Key="JD.v1";
    public string nick="";
    public int kit,look=Outfit.First,palette,quality,res;
    public int scale=2,refresh=1;
    public bool invert,gyro,wide,english;
    public int mouse=10,stick=10,tilt=10,fx=8,music=6,menu=7;
    public string[] bindings={"space","leftShift","e","q","tab","r","1","2"};
    public static readonly int[] widths={1280,1600,1920,2560};
    public static readonly int[] percents={70,85,100};
    public static readonly int[] caps={30,60,90,120};
    public static bool Light=>QualitySettings.GetQualityLevel()==0;
    public static Preferences Load() {
        try {
            var data=new Preferences();
            JsonUtility.FromJsonOverwrite(PlayerPrefs.GetString(Key,"{}"),data);
            data.Validate();
            return data;
        } catch(Exception) {return new Preferences();}
    }
    // Limits stay in UTF-16 units for save/room compatibility. Never retain an orphan surrogate.
    internal static string FieldPrefix(string text,int limit) {
        text??="";
        int n=Mathf.Min(text.Length,limit);
        if(n>0 && n<text.Length && char.IsSurrogatePair(text,n-1)) n--;
        string value=n==text.Length?text:text[..n];
        for(int i=0;i<value.Length;i++) {
            if(!char.IsSurrogate(value[i])) continue;
            if(char.IsSurrogatePair(value,i)) {i++;continue;}
            value=value.Remove(i--,1);
        }
        return value;
    }
    public void Validate() {
        res=Mathf.Clamp(res,0,widths.Length-1);quality=Mathf.Clamp(quality,0,1);
        refresh=Mathf.Clamp(refresh,0,caps.Length-1);scale=Mathf.Clamp(scale,0,percents.Length-1);
        look=Outfit.Read(look).Code;palette=Mathf.Clamp(palette,0,4);
        fx=Mathf.Clamp(fx,0,10);menu=Mathf.Clamp(menu,0,10);music=Mathf.Clamp(music,0,10);
        stick=Mathf.Clamp(stick,1,25);mouse=Mathf.Clamp(mouse,1,25);tilt=Mathf.Clamp(tilt,1,25);
        if(bindings==null || bindings.Length!=8 || Array.Exists(bindings,string.IsNullOrWhiteSpace)) bindings=new Preferences().bindings;
        nick=FieldPrefix(nick,12);
    }
    public void Store() {PlayerPrefs.SetString(Key,JsonUtility.ToJson(this));PlayerPrefs.Save();}
    public void Video(Camera cam,bool resize) {
        if(SystemInfo.graphicsDeviceType==GraphicsDeviceType.Null) return;
        if(QualitySettings.GetQualityLevel()!=quality) QualitySettings.SetQualityLevel(quality,true);
        QualitySettings.vSyncCount=0;
        Application.targetFrameRate=caps[refresh];
        if(!Application.isEditor && GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset pipeline)
            pipeline.renderScale=percents[scale]/100f;
        cam.allowHDR=!Light;
        cam.GetUniversalAdditionalCameraData().renderPostProcessing=!Light;
        Shader.SetGlobalFloat("_Economy",Light?1:0);
        int w=widths[res];
        if(resize) Screen.SetResolution(w,w*9/16,wide?FullScreenMode.FullScreenWindow:FullScreenMode.Windowed);
    }
    public void Apply(Controls controls,Chirps bank,Camera camera,bool screen=false) {
        controls.tilt=gyro;controls.tiltScale=tilt*.1f;
        controls.bindings=bindings;controls.mouse=mouse*.0093f;controls.stick=stick*16.6f;controls.invert=invert;
        bank.sfx=fx/10f;bank.menu=menu/10f;
        if(screen) Video(camera,true);
    }
}
