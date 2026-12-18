using System;
using UnityEngine;

// Sample the same solid surfaces the character controller uses once, then steer without physics queries.
public sealed class Footpaths {
    const int W=73,H=109,N=W*H;
    const float Step=.5f;
    readonly float[] levels=new float[N];
    readonly bool[] safe=new bool[N];
    readonly int[] from=new int[N],queue=new int[N];
    readonly byte[] edges=new byte[N];
    static readonly int[] offsets={W,1,-W,-1,W+1,1-W,-W-1,W-1};
    public int validCount {get;private set;}
    public Footpaths() {
        for(int i=0;i<N;i++) {
            var p=Point(i);
            levels[i]=Physics.Raycast(new Vector3(p.x,8,p.z),Vector3.down,out var floor,8.28f,1) && floor.normal.y>.68f?floor.point.y:-20;
        }
        bool Joins(int i,int k)=>levels[k]>-10 && Mathf.Abs(levels[i]-levels[k])<.38f;
        for(int i=W+1;i<N-W-1;i++) {
            if(i%W==0 || i%W==W-1 || levels[i]<-10) continue;
            safe[i]=true;
            for(int j=0;j<4;j++) if(!Joins(i,i+offsets[j])) {safe[i]=false;break;}
            if(safe[i]) validCount++;
        }
        for(int i=W+1;i<N-W-1;i++) if(safe[i]) {
            for(int j=0;j<8;j++) {
                int k=i+offsets[j];
                if(!safe[k] || Mathf.Abs(levels[i]-levels[k])>.42f) continue;
                if(j>=4 && (!safe[i+offsets[j-4]] || !safe[i+offsets[(j-3)%4]])) continue;
                edges[i]|=(byte)(1<<j);
            }
        }
        Array.Fill(from,-1);
    }
    int Cell(Vector3 p)=>Mathf.Clamp(Mathf.RoundToInt(p.x/Step)+W/2,0,W-1)+W*Mathf.Clamp(Mathf.RoundToInt(p.z/Step)+H/2,0,H-1);
    public Vector3 Point(int i)=>new((i%W-W/2)*Step,levels[i],(i/W-H/2)*Step);
    int Snap(Vector3 p) {
        int z=Cell(p);
        if(safe[z]) return z;
        float min=float.MaxValue;int picked=-1;
        for(int j=0;j<N;j++) if(safe[j]) {
            float d=(Point(j)-p).sqrMagnitude;
            if(d<min) {min=d;picked=j;}
        }
        return picked;
    }
    public Vector3 Nearest(Vector3 p) {int i=Snap(p);return i<0?p:Point(i);}
    public bool Find(Vector3 start,Vector3 destination,out Vector3 next) {
        int u=Snap(start),v=Snap(destination);next=destination;
        if(u<0 || v<0) return false;
        // On the last replan, keep an unsafe request on its sampled landing cell.
        Vector3 endpoint=safe[Cell(destination)]?destination:Point(v);
        if(u==v) {next=endpoint;return true;}
        Array.Fill(from,-1);
        int head=0,tail=0;
        queue[tail++]=v;from[v]=v;
        while(head<tail && from[u]<0) {
            int i=queue[head++];
            for(int j=0;j<8;j++) {
                if((edges[i]&(1<<j))==0) continue;
                int k=i+offsets[j];
                if(from[k]>=0) continue;
                from[k]=i;queue[tail++]=k;
            }
        }
        if(from[u]<0) return false;
        int at=u;
        for(int j=0;j<7 && at!=v;j++) {
            int step=from[at];
            if(j>0 && !Clear(start,Point(step))) break;
            at=step;
        }
        next=at==v?endpoint:Point(at);
        return true;
    }
    bool Clear(Vector3 a,Vector3 b) {
        var origin=Cell(a);
        if(!safe[origin]) return false;
        int prev=origin;
        for(int j=1;j<=16;j++) {
            int cur=Cell(Vector3.Lerp(a,b,j/16f));
            if(!safe[cur] || Mathf.Abs(levels[prev]-levels[cur])>.42f) return false;
            prev=cur;
        }
        return true;
    }
}

