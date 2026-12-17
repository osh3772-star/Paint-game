using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

// One vertex-coloured mesh per rigid part. Static scenery is batched at construction.
internal sealed class EnamelMesh {
    readonly List<Vector3> points=new();
    readonly List<Color32> colors=new();
    readonly List<int> indices=new();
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
        for(int i=1;i<=n;i++) {
            var next=i==n?low:q*Radial(i,n);
            if(r==0) Tri(a,b+next*top,b+prev*top,color);
            else if(top==0) Tri(a+prev*r,a+next*r,b,color);
            else Face(a+prev*r,a+next*r,b+next*top,b+prev*top,color);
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
        for(int j=0;j<rows;j++) for(int i=0;i<n;i++) {
            var a=V(i,j);var b=V(i+1,j);var c=V(i+1,j+1);var d=V(i,j+1);
            if(j==0) Tri(a,c,d,color);
            else if(j==rows-1) Tri(a,b,d,color);
            else Face(a,b,c,d,color);
        }
    }
    public void Hoop(Vector3 p,float r,float width,int color,int n=40,int gap=0,Vector3 rotate=default) {
        var q=Quaternion.Euler(rotate);
        for(int i=0;i<n;i++) {
            if(gap>1 && i%gap==0) continue;
            var a=q*Radial(i,n);var b=q*Radial(i+1,n);
            Face(p+a*r,p+b*r,p+b*(r-width),p+a*(r-width),color);
        }
    }
    public Transform Build(Transform parent,string name,Vector3 at=default,Color? multiply=null) {
        var root=new GameObject(name).transform;
        root.SetParent(parent,false);root.localPosition=at;
        if(points.Count==0) return root;
        var mesh=new Mesh {name=name};
        if(points.Count>65000) mesh.indexFormat=IndexFormat.UInt32;
        mesh.SetVertices(points);mesh.SetTriangles(indices,0);
        mesh.SetColors(colors);mesh.RecalculateNormals();mesh.RecalculateBounds();
        mesh.UploadMeshData(true);
        root.gameObject.AddComponent<MeshFilter>().sharedMesh=mesh;
        root.gameObject.AddComponent<OwnedMesh>().value=mesh;
        var renderer=root.gameObject.AddComponent<MeshRenderer>();
        renderer.sharedMaterial=Coat.Get(multiply??Color.white);
        renderer.shadowCastingMode=ShadowCastingMode.Off;
        renderer.receiveShadows=false;
        renderer.lightProbeUsage=LightProbeUsage.Off;
        renderer.reflectionProbeUsage=ReflectionProbeUsage.Off;
        return root;
    }
}

