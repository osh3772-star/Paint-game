using UnityEngine;

// Index zero always follows the selected character. All remaining shades are
// absolute swatches, so switching characters does not silently change a custom tone.
public static class Complexion {
    static readonly Color32[] tones={
        new(255,224,202,255),new(255,201,166,255),new(245,172,129,255),new(226,144,92,255),
        new(197,112,71,255),new(157,84,55,255),new(117,61,43,255),new(79,40,34,255)
    };
    static Color32 Original(int body)=>body switch {
        1=>new(198,116,61,255),
        2=>new(159,91,58,255),
        3=>new(251,223,198,255),
        _=>new(244,146,104,255)
    };
    public static Color32 Swatch(int body,int tone)=>tone==0?Original(body):tones[tone-1];
    internal static Vector4 Gain(string id,int tone) {
        if(tone==0)return Vector4.one;
        int body=id switch {"Inkling"=>0,"InklingVariant"=>1,"Octoling"=>2,"Popo"=>3,_=>-1};
        if(body<0)return Vector4.one;
        Color from=Original(body),to=Swatch(body,tone);
        if(QualitySettings.activeColorSpace==ColorSpace.Linear) {from=from.linear;to=to.linear;}
        return new Vector4(to.r/from.r,to.g/from.g,to.b/from.b,1);
    }
}

