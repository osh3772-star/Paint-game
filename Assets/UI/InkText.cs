using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

// Display lettering in the sheets' style: a hard drop shadow, a thick outline, a slant and a light-to-dark
// fill, all built into the text mesh so one Text draws the whole stack.
[RequireComponent(typeof(Text))]
public sealed class InkText : BaseMeshEffect {
    public float outline=3;            // layout units
    public Vector2 shadow=new(0,-4);   // layout units, y up
    public float slant=.18f;           // x shift per unit of height
    public float shade=.22f;           // how much darker the bottom of each glyph is
    public Color edge=Color.black;
    static readonly List<UIVertex> source=new(),stack=new();
    static readonly Vector2[] ring={new(1,0),new(.71f,.71f),new(0,1),new(-.71f,.71f),new(-1,0),new(-.71f,-.71f),new(0,-1),new(.71f,-.71f)};
    // Thick outlines need more directions, or the copies leave notches between them that read as stair-steps.
    static readonly Vector2[] fine=Circle(16),finer=Circle(28);
    static Vector2[] Circle(int n) {
        var a=new Vector2[n];
        for(int i=0;i<n;i++) a[i]=new Vector2(Mathf.Cos(i*Mathf.PI*2/n),Mathf.Sin(i*Mathf.PI*2/n));
        return a;
    }

    public override void ModifyMesh(VertexHelper vh) {
        if(!IsActive() || vh.currentVertCount==0) return;
        source.Clear();stack.Clear();
        vh.GetUIVertexStream(source);
        // Text meshes are in the rect's local units, which are the 1280x720 layout units.
        float top=float.MinValue,bottom=float.MaxValue;
        foreach(var v in source) {top=Mathf.Max(top,v.position.y);bottom=Mathf.Min(bottom,v.position.y);}
        float mid=(top+bottom)*.5f;
        void Add(Vector2 offset,Color32 tint,bool fill) {
            for(int i=0;i<source.Count;i++) {
                var v=source[i];
                var p=v.position;
                p.x+=(p.y-mid)*slant+offset.x;p.y+=offset.y;
                v.position=p;
                if(fill) {
                    // Each glyph quad is 4 verts in the stream as 2 triangles; shade by height within the line.
                    float t=Mathf.InverseLerp(bottom,top,source[i].position.y);
                    var c=(Color)v.color;
                    c=Color.Lerp(c*(1-shade),c,t);c.a=((Color)v.color).a;
                    v.color=c;
                } else {
                    var c=(Color)tint;c.a*=((Color)v.color).a;
                    v.color=c;
                }
                stack.Add(v);
            }
        }
        Color32 dark=edge;
        if(shadow!=Vector2.zero) {
            Add(shadow,dark,false);
            foreach(var d in outline>=6?finer:outline>=3?fine:ring) Add(shadow+d*outline,dark,false);
        }
        if(outline>=3) {
            // The thickest outlines (logo lettering) get the most directions so their corners stay round.
            foreach(var d in outline>=6?finer:fine) Add(d*outline,dark,false);
            if(outline>=5) foreach(var d in ring) Add(d*outline*.55f,dark,false);
        } else if(outline>0) foreach(var d in ring) Add(d*outline,dark,false);
        Add(Vector2.zero,default,true);
        vh.Clear();
        vh.AddUIVertexTriangleStream(stack);
    }
}
