using UnityEngine;
using System.Collections.Generic;
public static class Coat {
    static readonly Dictionary<Color32,Material> swatches=new();
    public static Material Get(Color tint) {
        Color32 c=tint;
        if(!swatches.TryGetValue(c,out var m) || !m) {
            m=new Material(Resources.Load<Shader>("Coat"));
            m.SetColor("_BaseColor",tint);
            swatches[c]=m;
        }
        return m;
    }
}
