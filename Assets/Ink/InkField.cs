using System;
using System.Collections.Generic;
using UnityEngine;

// Surface coordinates are quantized before either simulation or transport.
// Zero is unpainted, 1 and 2 are teams, 255 marks inaccessible floor.
public sealed partial class InkField : IDisposable {
    public const int Size=1024, Density=12;
    public struct Dab {
        public byte face, team;
        public ushort u,v,r;
        public Dab(int id,int t,int x,int y,int radius) {
            face=(byte)id;team=(byte)t;u=(ushort)x;v=(ushort)y;r=(ushort)radius;
        }
    }
    public class Face {
        public int id,x,y,w,h;
        public Vector3 origin,axisX,axisY,normal;
        public BoxCollider box;
        public bool scores;
        public Vector2 Local(Vector3 point) {
            Vector3 p=point-origin;
            return new Vector2(Vector3.Dot(axisX,p),Vector3.Dot(axisY,p))*Density;
        }
        public Vector3 Point(float u,float v)=>origin+(axisX*u+axisY*v)/Density;
    }
    public readonly List<Face> faces=new();
    readonly List<Mesh> meshes=new();
    public readonly int[] count=new int[3];
    public readonly byte[] cells=new byte[Size*Size];
    readonly Texture2D atlas;
    readonly Material material;
    Texture2D contact;
    public Color a,b;
    int left=2,row=2,rowHeight;
    bool dirty;
    public Action<Dab> onDab;
    public float Percent(int t)=>count[0]>0?100f*count[t]/count[0]:0;
    public InkField(Color one,Color two) {
        a=one;b=two;
        atlas=new Texture2D(Size,Size,TextureFormat.RG16,false,true){wrapMode=TextureWrapMode.Clamp};
        material=new Material(Resources.Load<Shader>("Glaze"));
        material.SetTexture("_Field",atlas);
        Colors(a,b);
        Clear();
    }
    public void Colors(Color one,Color two) {
        a=one;b=two;
        material.SetColor("_A",a);material.SetColor("_B",b);
    }
    public void Dispose() {
        static void Release(UnityEngine.Object item) {
            if(Application.isPlaying) UnityEngine.Object.Destroy(item);
            else UnityEngine.Object.DestroyImmediate(item);
        }
        foreach(var m in meshes) Release(m);
        Release(material);Release(atlas);if(contact) Release(contact);
    }
    public void Clear() {
        for(int i=0;i<cells.Length;i++) if(cells[i]!=255) cells[i]=0;
        count[1]=count[2]=0;
        if(SystemInfo.graphicsDeviceType!=UnityEngine.Rendering.GraphicsDeviceType.Null) {
            var pixels=atlas.GetRawTextureData<ushort>();
            for(int i=0;i<pixels.Length;i++) pixels[i]=0;
        }
        dirty=true;
    }
    public void Flush() {
        if(!dirty) return;
        atlas.Apply(false,false);
        dirty=false;
    }
    public void Add(BoxCollider box,bool walls=true) {
        var tr=box.transform;
        var size=box.size;
        var verts=new List<Vector3>();
        var uv=new List<Vector2>();
        var tint=new List<Color>();
        var idx=new List<int>();
        void Quad(Vector3 n, Vector3 right, Vector3 up,float width,float height,float depth,bool enabled) {
            int w=Mathf.RoundToInt(width*Density),h=Mathf.RoundToInt(height*Density);
            Vector3 o=box.center+(n*depth-right*width-up*height)*.5f;
            if(enabled) {
                if(left+w+2>=Size) {row+=rowHeight+4;rowHeight=0;left=2;}
                if(row+h+2>=Size || faces.Count>=255) throw new InvalidOperationException("Ink atlas overflow");
                faces.Add(new Face{id=faces.Count,origin=tr.TransformPoint(o),axisX=tr.TransformDirection(right),
                    axisY=tr.TransformDirection(up),normal=tr.TransformDirection(n),box=box,
                    x=left,y=row,w=w,h=h,scores=n==Vector3.up});
            }
            int k=verts.Count;
            void Vertex(float u,float v) {
                verts.Add(o+right*(width*u)+up*(height*v));
                uv.Add(enabled?new Vector2(left+u*w,row+v*h)/Size:Vector2.zero);
                tint.Add(n==Vector3.up?new Color(.6f,.68f,.72f):new Color(.31f,.39f,.49f));
            }
            Vertex(0,0);Vertex(1,0);Vertex(1,1);Vertex(0,1);
            idx.AddRange(new[]{k,k+1,k+2,k,k+2,k+3});
            if(enabled) {left+=w+4;rowHeight=Math.Max(h,rowHeight);}
        }
        // Increasing heights keep the shelf packer compact.
        Quad(Vector3.forward,Vector3.right,Vector3.up,size.x,size.y,size.z,walls);
        Quad(Vector3.back,Vector3.left,Vector3.up,size.x,size.y,size.z,walls);
        Quad(Vector3.right,Vector3.back,Vector3.up,size.z,size.y,size.x,walls);
        Quad(Vector3.left,Vector3.forward,Vector3.up,size.z,size.y,size.x,walls);
        Quad(Vector3.up,Vector3.right,Vector3.back,size.x,size.z,size.y,true);
        Quad(Vector3.down,Vector3.right,Vector3.forward,size.x,size.z,size.y,false);
        var m=new Mesh{name="Glaze UV"};
        m.SetVertices(verts);m.SetUVs(0,uv);m.SetUVs(1,uv);m.SetColors(tint);m.SetTriangles(idx,0);m.RecalculateNormals();
        meshes.Add(m);
        box.gameObject.AddComponent<MeshFilter>().sharedMesh=m;
        box.gameObject.AddComponent<MeshRenderer>().sharedMaterial=material;
    }
    // Static court shadow. Only the art shader samples it, never the paint classifier.
    void BakeContact(List<Bounds> blockers) {
        const int density=9,w=36*density,h=54*density;
        var texels=new byte[w*h];
        foreach(var box in blockers) {
            var min=box.min;var max=box.max;
            int x0=Mathf.Max(0,(int)((min.x+17)*density)),x1=Mathf.Min(w,(int)((max.x+20)*density));
            int y0=Mathf.Max(0,(int)((min.z+25)*density)),y1=Mathf.Min(h,(int)((max.z+28)*density));
            for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++) {
                float u=(x+.5f)/density-18,v=(y+.5f)/density-27;
                float dx=Mathf.Max(0,Mathf.Max(min.x-u,u-max.x)),dy=Mathf.Max(0,Mathf.Max(min.z-v,v-max.z));
                float ao=Mathf.Clamp01(1-Mathf.Sqrt(dx*dx+dy*dy)*1.6f);
                float projected=Mathf.Max(Mathf.Max(min.x-u+.9f,u-max.x-.9f),Mathf.Max(min.z-v-.46f,v-max.z+.46f));
                float shadow=Mathf.Clamp01(.5f-projected*4.5f);
                texels[y*w+x]=(byte)Mathf.Max(texels[y*w+x],Mathf.RoundToInt(147*ao*ao+108*shadow));
            }
        }
        contact=new Texture2D(w,h,TextureFormat.R8,false,true){wrapMode=TextureWrapMode.Clamp};
        contact.SetPixelData(texels,0);contact.Apply(false,true);material.SetTexture("_Contact",contact);
    }
    public void Seal(List<Bounds> occluded) {
        if(SystemInfo.graphicsDeviceType!=UnityEngine.Rendering.GraphicsDeviceType.Null) BakeContact(occluded);
        count[0]=0;
        foreach(var f in faces) {
            if(!f.scores) continue;
            count[0]+=f.w*f.h;
            if(f.id!=0) continue;
            foreach(var bnd in occluded) {
                Vector2 a=f.Local(bnd.min),b=f.Local(bnd.max);
                for(int y=Math.Max(0,Mathf.RoundToInt(b.y));y<Math.Min(f.h,Mathf.RoundToInt(a.y));y++)
                for(int x=Math.Max(0,Mathf.RoundToInt(a.x));x<Math.Min(f.w,Mathf.RoundToInt(b.x));x++) {
                    int i=(y+f.y)*Size+x+f.x;
                    if(cells[i]!=255) {cells[i]=255;count[0]--;}
                }
            }
        }
    }
    public Face Find(RaycastHit hit) {
        var c=hit.collider;
        foreach(var f in faces) if(f.box==c && Vector3.Dot(f.normal,hit.normal)>.96f) return f;
        return null;
    }
    public int Read(Face f,Vector3 point) {
        if(f==null) return 0;
        Vector2 q=f.Local(point);
        int x=(int)q.x,y=(int)q.y;
        if(x<0||y<0||x>=f.w||y>=f.h) return 0;
        byte t=cells[(y+f.y)*Size+x+f.x];
        return t>2?0:t;
    }
    public int Read(RaycastHit hit)=>Read(Find(hit),hit.point);
    public int Splat(RaycastHit hit,int team,float radius)=>Splat(Find(hit),hit.point,team,radius);
    public int Splat(Face f,Vector3 point,int team,float radius) {
        if(f==null) return 0;
        var q=f.Local(point);
        var d=new Dab(f.id,team,Mathf.Clamp(Mathf.RoundToInt(q.x),0,f.w-1),
            Mathf.Clamp(Mathf.RoundToInt(q.y),0,f.h-1),Mathf.Max(1,Mathf.RoundToInt(radius*Density)));
        int score=Apply(d,out bool changed);
        if(changed) onDab?.Invoke(d);
        return score;
    }
    public int Apply(Dab d,out bool changed) {
        changed=false;
        if(d.face>=faces.Count || d.team<1 || d.team>2) return 0;
        var f=faces[d.face];
        int r=d.r,score=0,x0=Math.Max(0,d.u-r),y0=Math.Max(0,d.v-r);
        int x1=Math.Min(f.w-1,d.u+r),y1=Math.Min(f.h-1,d.v+r);
        var raw=atlas.GetRawTextureData<ushort>();
        ushort pigment=(ushort)(d.team==1?255:65280);
        for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++) {
            int dx=x-d.u,dy=y-d.v,i=(y+f.y)*Size+x+f.x;
            int dist=dx*dx+dy*dy;
            if(dist>r*r || dist*128>r*r*(98+((x*23+y*71+x*y*11)&31))) continue;
            byte before=cells[i];
            if(before==d.team || before==255) continue;
            if(f.scores) {
                if(before>0) count[before]--;
                count[d.team]++;score++;
            }
            cells[i]=d.team;
            raw[i]=pigment;
            changed=dirty=true;
        }
        return score;
    }
}
