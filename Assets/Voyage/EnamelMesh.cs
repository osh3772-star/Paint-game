using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

// One vertex-coloured mesh per rigid part. Static scenery is batched at construction.
internal sealed class EnamelMesh {
    readonly List<Vector3> points=new();
    readonly List<Color32> colors=new();
    readonly List<int> indices=new();
    List<Vector3> markings;
    public enum Motif { Fish=1,Arrows,Louvre,Stripes,Glass,Foam,Lamp,Facade,Rock,Leaf,Ribs,Cloth,Bird,Mural,Quay,Greenhouse }
    // UV3.z carries the print or material class for this one panel. Vertices
    // on ordinary faces remain zero. No extra child renderers for sign art.
    public void Panel(Vector3 a,Vector3 b,Vector3 c,Vector3 d,int color,Motif type,float columns=1,float rows=1,float seed=0,float from=0) {
        markings??=new List<Vector3>();
        while(markings.Count<points.Count)markings.Add(default);
        Face(a,b,c,d,color);
        float kind=(int)type+seed;
        markings.Add(new Vector3(from,0,kind));markings.Add(new Vector3(from+columns,0,kind));
        markings.Add(new Vector3(from+columns,rows,kind));markings.Add(new Vector3(from,rows,kind));
    }
    public void As(Motif type,System.Action draw,float seed=0,float x=0,float y=0) {
        markings??=new List<Vector3>();
        while(markings.Count<points.Count) markings.Add(default);
        draw();
        while(markings.Count<points.Count) markings.Add(new Vector3(x,y,(int)type+seed));
    }
    void Skin(int n,int rows,System.Func<int,int,Vector3> at,int color) {
        int k=points.Count;var tint=Dye(color);
        for(int j=0;j<=rows;j++) for(int i=0;i<n;i++) {points.Add(at(i,j));colors.Add(tint);}
        for(int j=0;j<rows;j++) for(int i=0;i<n;i++) {
            int a=k+j*n+i,b=k+j*n+(i+1)%n,c=b+n,d=a+n;
            indices.Add(a);indices.Add(b);indices.Add(c);indices.Add(a);indices.Add(c);indices.Add(d);
        }
    }
    static float Lump(float x,float y,float z)=>Mathf.PerlinNoise(x+31.7f+z*.61f,y+17.3f-z*.47f)*2-1;
    public void Bush(Vector3 p,Vector3 radii,int color,float seed,int n=9,int rows=5) {
        As(Motif.Leaf,()=>Skin(n,rows,(i,j)=>{
            float t=Mathf.Lerp(-.32f,1.5708f,j/(float)rows);
            var way=Radial(i,n)*Mathf.Cos(t)+Vector3.up*Mathf.Sin(t);
            return p+Vector3.Scale(radii,way)*(1+.20f*Lump(way.x*1.9f+seed*40,way.z*1.9f,way.y*2.3f));
        },color),seed);
    }
    public void Stack(Vector3 foot,float radius,float height,int color,float seed,float taper=.30f,float crown=.24f,int n=22,int rows=12,float grass=0,bool beach=true) {
        As(Motif.Rock,()=>Skin(n,rows,(i,j)=>{
            float t=j/(float)rows,side=Mathf.Clamp01(t/.72f),top=Mathf.Clamp01((t-.72f)/.28f);
            var way=Radial(i,n);
            float bend=Lump(way.x*1.2f+seed*50,way.z*1.2f,0)*.34f+Lump(way.x*2.9f+seed*70,way.z*2.9f,side*1.7f)*.15f;
            float r=radius*(1+bend)*(1-taper*Mathf.Pow(side,.8f)+.035f*Mathf.Sin(side*17+seed*30))*Mathf.Cos(top*1.5708f*.985f);
            float y=height*((1-crown)*side+crown*Mathf.Sin(top*1.5708f))*(1+.09f*Lump(way.x*1.5f+seed*20,way.z*1.5f,3)*side*(1-top));
            return foot+way*r+Vector3.up*y;
        },color),0,grass,beach?0:1);
    }
    public void Tower(Vector3 foot,float w,float d,float h,float yaw,int color,int trim,float seed,float bay=1.75f,float level=1.6f) {
        var q=Quaternion.Euler(0,yaw,0);var up=Vector3.up;
        const float hall=1.35f;
        int rows=Mathf.Max(1,Mathf.RoundToInt((h-hall)/level));
        Vector3 turn=new(0,yaw,0);
        Brick(foot+up*(hall*.5f),new(w+.16f,hall,d+.16f),0x2c4257,turn);
        Brick(foot+up*(hall+.05f),new(w+.34f,.18f,d+.34f),trim,turn);
        for(int s=0;s<4;s++) {
            var n=q*Radial(s,4);var side=Vector3.Cross(up,n);
            float span=s%2==0?w:d,deep=s%2==0?d:w;
            var o=foot+n*(deep*.5f)-side*(span*.5f)+up*hall;
            int columns=Mathf.Max(1,Mathf.RoundToInt(span/bay));
            Panel(o,o+side*span,o+side*span+up*(h-hall),o+up*(h-hall),color,Motif.Facade,columns,rows,seed,s*31);
        }
        Brick(foot+up*(h+.16f),new(w+.44f,.36f,d+.44f),trim,turn);
        Brick(foot+up*(h+.42f),new(w-.3f,.2f,d-.3f),0x51636f,turn);
    }
    public void Dome(Vector3 foot,float radius,float height,int color,float seed,int n=16) {
        float rows=Mathf.Round(height/1.7f);
        for(int i=0;i<n;i++) {
            var a=Radial(i,n)*radius;var b=Radial(i+1,n)*radius;var up=Vector3.up;
            Panel(foot+a,foot+b,foot+b+up*height,foot+a+up*height,color,Motif.Greenhouse,1,rows,seed,i);
            for(int j=0;j<4;j++) {
                float l=j*Mathf.PI/8,m=(j+1)*Mathf.PI/8;
                Vector3 At(Vector3 v,float t)=>foot+up*(height+radius*.86f*Mathf.Sin(t))+v*Mathf.Cos(t);
                Panel(At(a,l),At(b,l),At(b,m),At(a,m),color,Motif.Greenhouse,1,1,seed,i);
            }
        }
    }
    public void Banner(Vector3 corner,Vector3 across,float drop,int row,float shift=0) {
        int k=points.Count;const int nx=3,ny=7;var tint=Dye(0xffffff);
        float unit=across.magnitude/drop;
        markings??=new List<Vector3>();while(markings.Count<k) markings.Add(default);
        for(int side=0;side<2;side++) for(int j=0;j<=ny;j++) for(int i=0;i<=nx;i++) {
            float u=i/(float)nx,v=j/(float)ny;
            points.Add(corner+across*u+Vector3.down*(drop*v));colors.Add(tint);
            markings.Add(new Vector3(shift+(side==0?u:1-u)*unit,v,(int)Motif.Cloth+row*.125f));
        }
        for(int side=0;side<2;side++) for(int j=0;j<ny;j++) for(int i=0;i<nx;i++) {
            int a=k+side*(nx+1)*(ny+1)+j*(nx+1)+i,b=a+1,c=b+nx+1,d=a+nx+1;
            if(side==1) (b,d)=(d,b);
            indices.Add(a);indices.Add(b);indices.Add(c);indices.Add(a);indices.Add(c);indices.Add(d);
        }
    }
    public void Bird(Vector3 at,float size,float pace) {
        var way=Vector3.Cross(new Vector3(at.x,0,at.z),Vector3.up).normalized;var side=Vector3.Cross(Vector3.up,way);
        markings??=new List<Vector3>();while(markings.Count<points.Count) markings.Add(default);
        void Quad(Vector3 a,Vector3 b,Vector3 c,Vector3 d,float inner,float outer,int near,int far) {
            for(int layer=0;layer<2;layer++) {
                int k=points.Count;
                foreach(var v in new[]{a,b,c,d}) points.Add(at+(side*v.x+Vector3.up*v.y+way*v.z)*size);
                colors.Add(Dye(near));colors.Add(Dye(far));colors.Add(Dye(far));colors.Add(Dye(near));
                foreach(float w in new[]{inner,outer,outer,inner}) markings.Add(new Vector3(w,pace,(int)Motif.Bird));
                foreach(int t in layer==0?new[]{0,1,2,0,2,3}:new[]{0,2,1,0,3,2}) indices.Add(k+t);
            }
        }
        const int white=0xfafcfa,grey=0xa9bccb,tip=0x3a4653;
        for(int k=-1;k<=1;k+=2) {
            Quad(new(.04f*k,.03f,.15f),new(.52f*k,.05f,.21f),new(.55f*k,.05f,-.01f),new(.04f*k,.03f,-.16f),0,.42f,white,grey);
            Quad(new(.52f*k,.05f,.21f),new(1.08f*k,.02f,-.04f),new(1.12f*k,.02f,-.13f),new(.55f*k,.05f,-.01f),.42f,.9f,grey,grey);
            Quad(new(1.08f*k,.02f,-.04f),new(1.32f*k,0,-.24f),new(1.32f*k,0,-.26f),new(1.12f*k,.02f,-.13f),.9f,1.1f,tip,tip);
            for(int v=-1;v<=1;v+=2) {
                Quad(new(0,.085f*v,.10f),new(0,.02f,.46f),new(.02f*k,.02f,.44f),new(.085f*k,0,.10f),0,0,white,white);
                Quad(new(0,.085f*v,.10f),new(0,.01f,-.36f),new(.03f*k,.01f,-.36f),new(.085f*k,0,.10f),0,0,white,white);
            }
            Quad(new(0,.015f,-.30f),new(0,.01f,-.60f),new(.13f*k,.01f,-.57f),new(.02f*k,.015f,-.30f),0,0,white,grey);
        }
        Quad(new(-.02f,.02f,.44f),new(-.006f,0,.56f),new(.006f,0,.56f),new(.02f,.02f,.44f),0,0,0xffa53a,0xffa53a);
    }
    public void Plaque(Vector3 p,Vector3 u,Vector3 v,int color,Motif type,float columns=1,float rows=1) {
        Panel(p-u-v,p+u-v,p+u+v,p-u+v,color,type,columns,rows);
    }
    readonly Dictionary<int,Color32> palette=new();
    public static Color ColorOf(int rgb)=>new Color32((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,255);
    Color32 Dye(int color) {
        if(!palette.TryGetValue(color,out var c)) palette[color]=c=ColorOf(color).linear;
        return c;
    }
    public void Face(Vector3 a,Vector3 b,Vector3 c,Vector3 d,int color) {
        int j=points.Count;
        points.Add(a);points.Add(b);points.Add(c);points.Add(d);
        var tint=Dye(color);colors.Add(tint);colors.Add(tint);colors.Add(tint);colors.Add(tint);
        indices.Add(j);indices.Add(j+1);indices.Add(j+2);
        indices.Add(j);indices.Add(j+2);indices.Add(j+3);
    }
    public void Tri(Vector3 a,Vector3 b,Vector3 c,int color) {
        int j=points.Count;
        points.Add(a);points.Add(b);points.Add(c);
        var tint=Dye(color);colors.Add(tint);colors.Add(tint);colors.Add(tint);
        indices.Add(j);indices.Add(j+1);indices.Add(j+2);
    }
    public void Brick(Vector3 p,Vector3 size,int c,Vector3 euler=default) {
        var q=Quaternion.Euler(euler);
        var a=q*Vector3.right*(size.x*.5f);var b=q*Vector3.up*(size.y*.5f);var d=q*Vector3.forward*(size.z*.5f);
        void Plane(Vector3 n,Vector3 u,Vector3 v) {
            Face(p+n-u-v,p+n+u-v,p+n+u+v,p+n-u+v,c);
            Face(p-n+u-v,p-n-u-v,p-n-u+v,p-n+u+v,c);
        }
        Plane(d,a,b);Plane(a,b,d);Plane(b,d,a);
    }
    public void Barrel(Vector3 a,Vector3 b,float r,float top,int color,int n=10,bool caps=true) {
        var q=Quaternion.FromToRotation(Vector3.up,(b-a).normalized);
        Vector3 low=q*Vector3.forward,prev=low;
        bool round=n>6 && r>0 && top>0;
        if(round) Skin(n,1,(i,j)=>(j==0?a:b)+q*Radial(i,n)*(j==0?r:top),color);
        for(int i=1;i<=n;i++) {
            var next=i==n?low:q*Radial(i,n);
            if(r==0) Tri(a,b+next*top,b+prev*top,color);
            else if(top==0) Tri(a+prev*r,a+next*r,b,color);
            else if(!round) Face(a+prev*r,a+next*r,b+next*top,b+prev*top,color);
            if(caps && r>0) Tri(a,a+next*r,a+prev*r,color);
            if(caps && top>0) Tri(b,b+prev*top,b+next*top,color);
            prev=next;
        }
    }
    public static Vector3 Radial(int i,int n) {
        float a=i*2*Mathf.PI/n;
        return new Vector3(Mathf.Sin(a),0,Mathf.Cos(a));
    }
    public void Globe(Vector3 p,Vector3 radii,int color,int n=10,Vector3 euler=default) {
        int rows=Mathf.Max(4,n/2);var q=Quaternion.Euler(euler);
        Vector3 V(int u,int v) {
            float a=(v/(float)rows-.5f)*Mathf.PI;
            return p+q*Vector3.Scale(radii,Radial(u,n)*Mathf.Cos(a)+Vector3.up*Mathf.Sin(a));
        }
        Skin(n,rows,(i,j)=>V(i,j),color);
    }
    public void Hoop(Vector3 p,float r,float width,int color,int n=40,int gap=0,Vector3 rotate=default) {
        var q=Quaternion.Euler(rotate);
        for(int i=0;i<n;i++) {
            if(gap>1 && i%gap==0) continue;
            var a=q*Radial(i,n);var b=q*Radial(i+1,n);
            Face(p+a*r,p+b*r,p+b*(r-width),p+a*(r-width),color);
        }
    }
    public Transform Build(Transform parent,string name,Vector3 at=default,Color? multiply=null,bool coast=false,float reach=0) {
        var root=new GameObject(name).transform;
        root.SetParent(parent,false);root.localPosition=at;
        if(points.Count==0) return root;
        var mesh=new Mesh {name=name};
        if(points.Count>65000) mesh.indexFormat=IndexFormat.UInt32;
        mesh.SetVertices(points);mesh.SetTriangles(indices,0);
        if(markings!=null) {
            while(markings.Count<points.Count)markings.Add(default);
            mesh.SetUVs(2,markings);
        }
        mesh.SetColors(colors);mesh.RecalculateNormals();mesh.RecalculateBounds();
        if(reach>0) mesh.bounds=new Bounds(Vector3.zero,Vector3.one*(2*reach));
        mesh.UploadMeshData(true);
        root.gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;
        root.gameObject.AddComponent<OwnedMesh>().value=mesh;
        var renderer=root.gameObject.AddComponent<MeshRenderer>();
        renderer.sharedMaterial=coast?IslandArt.HarborFinish:Coat.Get(multiply??Color.white);
        renderer.shadowCastingMode=ShadowCastingMode.Off;
        renderer.receiveShadows=false;
        renderer.lightProbeUsage=LightProbeUsage.Off;
        renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;
        return root;
    }
}

