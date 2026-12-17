using System;
using System.IO;
using System.IO.Compression;

// The two immutable court masks are the same on all peers. Validate them before
// replacing the live field, then rebuild scores from the accepted surface cells.
public sealed partial class InkField {
    public const int MaxPacked=Size*Size+8192;
    static uint Hash(byte[] values) {
        uint hash=2166136261;
        unchecked {foreach(var b in values) hash=(hash^b)*16777619;}
        return hash;
    }
    public uint Checksum()=>Hash(cells);
    public byte[] Pack() {
        using var compressed=new MemoryStream();
        using(var writer=new DeflateStream(compressed,CompressionLevel.Fastest,true)) writer.Write(cells,0,cells.Length);
        return compressed.ToArray();
    }
    public bool Restore(byte[] wire,uint checksum) {
        if(wire==null || wire.Length==0 || wire.Length>MaxPacked) return false;
        var next=new byte[cells.Length];
        try {
            using var stream=new DeflateStream(new MemoryStream(wire,false),CompressionMode.Decompress);
            int filled=0;
            while(filled<next.Length) {
                int read=stream.Read(next,filled,next.Length-filled);
                if(read==0) return false;
                filled+=read;
            }
            if(stream.ReadByte()!=-1 || Hash(next)!=checksum) return false;
        } catch(Exception ex) when(ex is IOException || ex is InvalidDataException || ex is ArgumentException) {return false;}
        for(int i=0;i<next.Length;i++) if((cells[i]==255)!=(next[i]==255) || next[i]>2 && next[i]!=255) return false;
        Buffer.BlockCopy(next,0,cells,0,cells.Length);
        count[1]=count[2]=0;
        var raw=atlas.GetRawTextureData<ushort>();
        foreach(var f in faces) for(int y=0;y<f.h;y++) {
            int line=(f.y+y)*Size+f.x;
            for(int x=0;x<f.w;x++) {
                byte v=cells[line+x];
                if(f.scores && (v==1 || v==2)) count[v]++;
                raw[line+x]=(ushort)(v==1?255:v==2?65280:0);
            }
        }
        dirty=true;
        return true;
    }
}
