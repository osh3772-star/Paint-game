using System;
using System.Collections.Generic;
using UnityEngine;

// Surface coordinates are quantized before either simulation or transport.
// Zero is unpainted, 1 and 2 are teams, 255 marks inaccessible floor.
public sealed partial class InkField : IDisposable {
    public const int Size=1024, Density=12;
    public struct Dab {
        public byte face, team, form, wait;
        public ushort u,v,r;
        public Dab(int id,int t,int x,int y,int radius) {
            face=(byte)id;team=(byte)t;u=(ushort)x;v=(ushort)y;r=(ushort)radius;form=wait=0;
        }
        // The wire keeps its three words. Coordinates need ten bits and a radius eight, so the
        // silhouette and the time until the drops land (steps of 10 ms) travel in the rest.
        public Dab(byte id,byte t,ushort x,ushort y,ushort shape) {
            face=id;team=t;u=(ushort)(x&1023);v=(ushort)(y&1023);r=(ushort)(shape&255);
            form=(byte)(shape>>8);wait=(byte)(x>>10);
        }
        public ushort WireU=>(ushort)(u|wait<<10);
        public ushort WireShape=>(ushort)(r|form<<8);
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
    Texture2D contact,ceiling;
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
        Release(material);Release(atlas);if(contact) Release(contact);if(ceiling) Release(ceiling);
    }
    public void Clear() {
        for(int i=0;i<cells.Length;i++) if(cells[i]!=255) cells[i]=0;
        count[1]=count[2]=0;landing.Clear();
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
        var panel=new List<Vector4>(24);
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
                // Face-local metres and dimensions are independent of the paint atlas.
                panel.Add(new Vector4((u-.5f)*width,(v-.5f)*height,width,height));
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
        m.SetVertices(verts);m.SetUVs(0,uv);m.SetUVs(1,uv);m.SetUVs(2,panel);m.SetColors(tint);m.SetTriangles(idx,0);m.RecalculateNormals();
        meshes.Add(m);
        box.gameObject.AddComponent<MeshFilter>().sharedMesh=m;
        box.gameObject.AddComponent<MeshRenderer>().sharedMaterial=material;
    }
    // Soft occlusion where blocks meet the floor. Only the art shader samples it, never the
    // paint classifier. The sun shadow lives in the ceiling map below.
    void BakeContact(List<Bounds> blockers) {
        const int density=12,w=36*density,h=54*density;
        const float reach=.725f;
        var texels=new byte[w*h];
        foreach(var box in blockers) {
            var min=box.min;var max=box.max;
            int x0=Mathf.Max(0,(int)((min.x-reach+18)*density)),x1=Mathf.Min(w,(int)((max.x+reach+18)*density)+1);
            int y0=Mathf.Max(0,(int)((min.z-reach+27)*density)),y1=Mathf.Min(h,(int)((max.z+reach+27)*density)+1);
            for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++) {
                float u=(x+.5f)/density-18,v=(y+.5f)/density-27;
                float dx=Mathf.Max(0,Mathf.Max(min.x-u,u-max.x)),dy=Mathf.Max(0,Mathf.Max(min.z-v,v-max.z));
                float ao=Mathf.Clamp01(1-Mathf.Sqrt(dx*dx+dy*dy)*1.38f);
                int index=y*w+x;
                texels[index]=(byte)Mathf.Max(texels[index],Mathf.RoundToInt(255*ao*ao));
            }
        }
        contact=new Texture2D(w,h,TextureFormat.R8,false,true){wrapMode=TextureWrapMode.Clamp};
        contact.SetPixelData(texels,0);contact.Apply(false,true);material.SetTexture("_Contact",contact);
    }
    // Sun shadow of the whole course, for floors, walls and characters alike. Every texel holds
    // the height below which a point is shaded. Each roof is a tilted rectangle, so the first
    // and last contact of a ray towards the sun follow from its four edges without stepping.
    public void BakeCeiling(BoxCollider[] solids) {
        if(SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null) return;
        const int density=24,w=36*density,h=54*density;
        // Horizontal travel towards the sun for each metre climbed.
        const float sx=-.69f,sz=.385f,none=-10;
        var top=new float[w*h];Array.Fill(top,none);
        var ex=new float[4];var ez=new float[4];var ed=new float[4];var slope=new float[4];
        foreach(var box in solids) {
            var t=box.transform;var up=t.up;
            if(up.y<.5f || box.isTrigger) continue;
            var half=box.size*.5f;
            var middle=t.TransformPoint(box.center+Vector3.up*half.y);
            Vector3 right=t.TransformVector(Vector3.right*half.x),ahead=t.TransformVector(Vector3.forward*half.z);
            float peak=middle.y+Mathf.Abs(right.y)+Mathf.Abs(ahead.y);
            if(peak<.01f) continue;
            for(int k=0;k<4;k++) {
                var side=k<2?right:ahead;var other=k<2?ahead:right;float sign=k%2==0?1:-1;
                // Outward normal of this edge on the ground plane.
                var n=new Vector2(other.z,-other.x).normalized;
                if(n.x*side.x*sign+n.y*side.z*sign<0) n=-n;
                ex[k]=n.x;ez[k]=n.y;ed[k]=n.x*(middle.x+side.x*sign)+n.y*(middle.z+side.z*sign);
                slope[k]=n.x*sx+n.y*sz;
            }
            float gx=-up.x/up.y,gz=-up.z/up.y,rate=gx*sx+gz*sz-1;
            float wide=Mathf.Abs(right.x)+Mathf.Abs(ahead.x),deep=Mathf.Abs(right.z)+Mathf.Abs(ahead.z);
            int x0=Mathf.Max(1,(int)((middle.x-wide+18)*density)-1),x1=Mathf.Min(w-1,(int)((middle.x+wide-sx*peak+18)*density)+2);
            int y0=Mathf.Max(1,(int)((middle.z-deep-sz*peak+27)*density)-1),y1=Mathf.Min(h-1,(int)((middle.z+deep+27)*density)+2);
            for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++) {
                float u=(x+.5f)/density-18,v=(y+.5f)/density-27,enter=0,leave=peak+3;
                for(int k=0;k<4;k++) {
                    float gap=ex[k]*u+ez[k]*v-ed[k];
                    if(slope[k]>1e-5f) leave=Mathf.Min(leave,-gap/slope[k]);
                    else if(slope[k]<-1e-5f) enter=Mathf.Max(enter,-gap/slope[k]);
                    else if(gap>0) leave=-1;
                }
                if(enter>leave) continue;
                float height=middle.y+gx*(u-middle.x)+gz*(v-middle.z)+rate*(rate<0?enter:leave);
                int index=y*w+x;
                if(height>top[index]) top[index]=height;
            }
        }
        var packed=new ushort[w*h];
        ushort empty=Mathf.FloatToHalf(none);
        for(int i=0;i<packed.Length;i++) packed[i]=top[i]==none?empty:Mathf.FloatToHalf(top[i]);
        if(!ceiling) ceiling=new Texture2D(w,h,TextureFormat.RHalf,false,true){name="Court ceiling",wrapMode=TextureWrapMode.Clamp,filterMode=FilterMode.Bilinear};
        ceiling.SetPixelData(packed,0);ceiling.Apply(false,true);
        Shader.SetGlobalTexture("_CourtCeiling",ceiling);Shader.SetGlobalFloat("_CourtShade",1);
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
    // Along is the direction the paint was travelling. Wait is how long its drops are in the air:
    // the cells change hands at once, the picture follows when the splash lands.
    public int Splat(RaycastHit hit,int team,float radius,Vector3 along,float wait=0)=>
        Splat(Find(hit),hit.point,team,radius,along,wait);
    public int Splat(Face f,Vector3 point,int team,float radius,Vector3 along=default,float wait=0) {
        if(f==null) return 0;
        var q=f.Local(point);
        var d=new Dab(f.id,team,Mathf.Clamp(Mathf.RoundToInt(q.x),0,f.w-1),
            Mathf.Clamp(Mathf.RoundToInt(q.y),0,f.h-1),Mathf.Clamp(Mathf.RoundToInt(radius*Density),1,255));
        // Never the shared random stream: that one belongs to shot spread. The cut follows the
        // spot, so the same splash twice changes nothing the second time.
        int mix=d.u*73^d.v*151^d.r*31;
        int heading=mix>>3&15,flag=0;
        if(along!=default) {
            // On a wall the ink also runs down.
            if(f.normal.y<.5f) along+=Vector3.down*(.6f*along.magnitude);
            float x=Vector3.Dot(f.axisX,along),y=Vector3.Dot(f.axisY,along);
            if(x*x+y*y>.09f*along.sqrMagnitude) {
                heading=Mathf.RoundToInt(Mathf.Atan2(y,x)*8/Mathf.PI)&15;flag=Blot.Thrown;
            }
        }
        d.form=(byte)(heading|(mix%8)<<4|flag);
        d.wait=(byte)Mathf.Clamp(Mathf.RoundToInt(wait*100),0,63);
        int score=Apply(d,out bool changed);
        if(changed) onDab?.Invoke(d);
        return score;
    }
    public int Apply(Dab d,out bool changed) {
        changed=false;
        if(d.face>=faces.Count || d.team<1 || d.team>2) return 0;
        var f=faces[d.face];
        int score=0;
        var rows=Blot.Rows(d.r,d.form);
        for(int k=0;k<rows.Length;k+=3) {
            int y=d.v+rows[k];
            if(y<0 || y>=f.h) continue;
            int line=(y+f.y)*Size+f.x,last=Math.Min(f.w-1,d.u+rows[k+2]);
            for(int x=Math.Max(0,d.u+rows[k+1]);x<=last;x++) {
                byte before=cells[line+x];
                if(before==d.team || before==255) continue;
                if(f.scores) {
                    if(before>0) count[before]--;
                    count[d.team]++;score++;
                }
                cells[line+x]=d.team;
                changed=true;
            }
        }
        if(changed) {
            // Spread from the middle over two frames instead of switching on.
            float at=d.wait*.01f;
            if(d.r>5) {
                landing.Add(new Landing{dab=d,r=d.r*58/100,time=at});
                landing.Add(new Landing{dab=d,r=d.r*83/100,time=at+.022f});
                at+=.045f;
            }
            landing.Add(new Landing{dab=d,r=d.r,time=at});
        }
        return score;
    }
    struct Landing {
        public Dab dab;
        public int r;
        public float time;
    }
    readonly List<Landing> landing=new();
    // Copy what the cells hold by now, so late drops never bring back a colour that has lost.
    void Reveal(Dab d,int radius) {
        var f=faces[d.face];
        var raw=atlas.GetRawTextureData<ushort>();
        var rows=Blot.Rows(Math.Max(1,radius),d.form);
        for(int k=0;k<rows.Length;k+=3) {
            int y=d.v+rows[k];
            if(y<0 || y>=f.h) continue;
            int line=(y+f.y)*Size+f.x,last=Math.Min(f.w-1,d.u+rows[k+2]);
            for(int x=Math.Max(0,d.u+rows[k+1]);x<=last;x++) {
                byte v=cells[line+x];
                raw[line+x]=(ushort)(v==1?255:v==2?65280:0);
            }
        }
        dirty=true;
    }
    public void Settle(float dt) {
        int kept=0;
        for(int i=0;i<landing.Count;i++) {
            var next=landing[i];
            next.time-=dt;
            if(next.time>0) landing[kept++]=next;
            else Reveal(next.dab,next.r);
        }
        landing.RemoveRange(kept,landing.Count-kept);
    }
}
