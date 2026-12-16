using System;
using UnityEngine;
[Serializable] public sealed class Preferences {
    const string Key="JD.v1";
    public string nick="";
    public int kit,look,palette,quality=1,res=1;
    public bool invert,gyro,wide,english;
    public int mouse=10,stick=10,tilt=10,fx=8,music=6,menu=7;
    public string[] bindings={"space","leftShift","e","q","tab","r","1","2"};
    public static Preferences Load() {
        try {return JsonUtility.FromJson<Preferences>(PlayerPrefs.GetString(Key,"{}"))??new Preferences();}
        catch(Exception) {return new Preferences();}
    }
    public void Store() {PlayerPrefs.SetString(Key,JsonUtility.ToJson(this));PlayerPrefs.Save();}
    public void Apply(Controls controls,Chirps bank,bool screen=false) {
        controls.tilt=gyro;controls.tiltScale=tilt*.1f;
        controls.bindings=bindings;controls.mouse=mouse*.0093f;controls.stick=stick*16.6f;controls.invert=invert;
        bank.sfx=fx/10f;bank.menu=menu/10f;
        if(!screen) return;
        QualitySettings.SetQualityLevel(quality,true);
        QualitySettings.vSyncCount=0;
        int w=new[]{1280,1600,1920,2560}[res];
        Screen.SetResolution(w,w*9/16,wide?FullScreenMode.FullScreenWindow:FullScreenMode.Windowed);
    }
}
