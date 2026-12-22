using System;
using System.Collections.Generic;

// Silhouettes of a paint stamp. Whole numbers only: every peer has to colour the same cells.
// A form packs a heading (bits 0-3, sixteen steps), a cut (bits 4-6) and a flag (bit 7) for
// stamps thrown along the heading. Each cut covers the same area as the plain disc it replaced.
static class Blot {
    public const int Thrown=128;
    // Rows of three: line, first cell, last cell, relative to the centre.
    static readonly Dictionary<int,short[]> cache=new();
    static readonly (int x,int y,int r)[][] cuts=new (int,int,int)[16][];
    static readonly int[] scale=new int[16];
    static readonly int[] quarter={0,401,799,1189,1567,1931,2276,2598,2896,3166,3406,3612,3784,3920,4017,4076,4096};
    static int Sin(int a) {
        a&=63;
        int k=a&31;
        int v=quarter[k>16?32-k:k];
        return a<32?v:-v;
    }
    static int Cos(int a)=>Sin(a+16);

    static Blot() {
        for(int i=0;i<16;i++) {
            cuts[i]=Balls(i&7,i>=8);
            // Equal coverage keeps the score balance that the old stamp had.
            const int size=96;
            int area=0;
            scale[i]=1024;
            var rows=Trace(size,i>=8?Thrown|(i&7)<<4:(i&7)<<4);
            for(int j=0;j<rows.Length;j+=3) area+=rows[j+2]-rows[j+1]+1;
            scale[i]=(int)(Math.Sqrt(.887*3.14159265*size*size/area)*1024);
        }
    }

    static (int,int,int)[] Balls(int cut,bool thrown) {
        uint v=unchecked((uint)(cut*7+(thrown?100:3))*2654435761u);
        int Pick(int a,int b) {
            v^=v<<13;v^=v>>17;v^=v<<5;
            return a+(int)((v>>8)%(uint)(b-a+1));
        }
        var list=new List<(int,int,int)>();
        void Add(int angle,int far,int r)=>list.Add((Cos(angle)*far>>12,Sin(angle)*far>>12,r));
        if(!thrown) {
            list.Add((0,0,150));
            int n=7+cut%3,turn=Pick(0,63);
            for(int i=0;i<n;i++) {
                int a=turn+i*64/n+Pick(-3,3);
                bool finger=Pick(0,3)==0;
                Add(a,Pick(120,142),Pick(44,62));
                if(!finger) continue;
                Add(a+Pick(-1,1),Pick(196,214),Pick(20,28));
                Add(a+Pick(-1,1),Pick(246,280),Pick(14,24));
            }
            for(int i=Pick(2,4);i>0;i--) Add(Pick(0,63),Pick(262,330),Pick(12,24));
            return list.ToArray();
        }
        // A round nose with a crown of drops ahead of it and a tail towards the muzzle.
        list.Add((-46,0,112));list.Add((36,Pick(-10,10),124));list.Add((116,Pick(-18,18),92));
        for(int s=-1;s<=1;s+=2) {
            Add(s*Pick(5,8),Pick(190,226),Pick(34,50));
            Add(s*Pick(11,15),Pick(130,158),Pick(34,50));
            Add(s*Pick(19,25),Pick(120,144),Pick(26,40));
        }
        Add(Pick(-3,3),Pick(214,250),Pick(36,50));
        Add(Pick(-3,3),Pick(292,322),Pick(20,28));
        Add(Pick(-4,4),Pick(356,392),Pick(16,24));
        Add(32+Pick(-3,3),Pick(150,176),Pick(34,46));
        Add(32+Pick(-2,2),Pick(214,242),Pick(18,26));
        for(int i=Pick(2,4);i>0;i--) Add(Pick(-11,11),Pick(300,400),Pick(11,22));
        return list.ToArray();
    }

    static short[] Trace(int radius,int form) {
        int index=(form>>4&7)+((form&Thrown)!=0?8:0);
        var balls=cuts[index];
        bool thrown=index>=8;
        int turn=(form&15)*4,c=Cos(turn),s=Sin(turn),unit=radius*scale[index];
        int reach=radius*(thrown?24:18)/10+2;
        var rows=new List<short>();
        for(int y=-reach;y<=reach;y++) {
            int first=int.MinValue;
            for(int x=-reach;x<=reach+1;x++) {
                bool wet=false;
                if(x<=reach) {
                    int px=x*262144/unit,py=y*262144/unit;
                    int u=px*c+py*s>>12,w=py*c-px*s>>12;
                    if(thrown) {u=u*205>>8;w=w*307>>8;}
                    int sum=0;
                    foreach(var b in balls) {
                        long dx=u-b.x,dy=w-b.y;
                        long limit=b.r*b.r*5/2,near=limit-dx*dx-dy*dy;
                        if(near<=0) continue;
                        int k=(int)(near*1024/limit);
                        sum+=k*k>>10;
                    }
                    wet=sum>=369;
                }
                if(wet) {if(first==int.MinValue) first=x;}
                else if(first!=int.MinValue) {
                    rows.Add((short)y);rows.Add((short)first);rows.Add((short)(x-1));first=int.MinValue;
                }
            }
        }
        return rows.ToArray();
    }

    public static short[] Rows(int radius,int form) {
        int key=radius<<8|form&255;
        if(!cache.TryGetValue(key,out var rows)) cache[key]=rows=Trace(radius,form);
        return rows;
    }
}
