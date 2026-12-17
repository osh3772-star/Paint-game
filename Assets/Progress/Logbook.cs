using System;
using System.IO;
using System.Text;
using UnityEngine;

[Serializable] public sealed class Logbook {
    public const int Count=6;
    public int cleared,parts,gadget,won,lost,tied,tags,falls,coats,loot,raids;
    public int[] stars=new int[Count],times=new int[Count],grade=new int[Count],tuning=new int[3],
        played=new int[32],wins=new int[32];
    public int Stars {
        get {int total=0;foreach(int s in stars) total+=s;return total;}
    }
    public int Matches=>won+lost+tied;
    public int Cost(int i)=>tuning[i]>=3?0:3+tuning[i]*2;
    public bool Upgrade(int i) {
        if(i<0 || i>=3) return false;
        int cost=Cost(i);
        if(cost<=0 || parts<cost) return false;
        parts-=cost;tuning[i]++;return true;
    }
    public int Record(int island,int found,int seconds,int rank,bool coffer) {
        if(island<0 || island>=Count || island>cleared) throw new ArgumentOutOfRangeException(nameof(island));
        found=Mathf.Clamp(found,0,3);
        int fresh=Mathf.Max(0,found-stars[island]);
        bool firstCache=coffer && (loot&(1<<island))==0;
        int gain=(island==cleared?3:0)+fresh+(firstCache?2:0);
        parts+=gain;raids++;
        cleared=Mathf.Max(cleared,island+1);
        stars[island]+=fresh;
        if(coffer) loot|=1<<island;
        grade[island]=Mathf.Max(grade[island],Mathf.Clamp(rank,1,3));
        times[island]=Mathf.Max(1,times[island]>0?Math.Min(times[island],seconds):seconds);
        return gain;
    }
    public void RecordMatch(int kit,int outcome,int outs,int downs,int ink) {
        if(kit<0 || kit>=played.Length) return;
        played[kit]++;
        if(outcome>0) {won++;wins[kit]++;} else if(outcome<0) lost++;else tied++;
        tags+=Math.Max(0,outs);falls+=Math.Max(0,downs);coats+=Math.Max(0,ink);
    }
    bool Valid() {
        if(stars?.Length!=Count || times?.Length!=Count || grade?.Length!=Count || tuning?.Length!=3 ||
            wins?.Length!=32 || played?.Length!=32 || cleared<0 || cleared>Count || loot<0 || loot>=1<<Count ||
            parts<0 || parts>48 || gadget<0 || gadget>=3 || Math.Min(won,Math.Min(lost,tied))<0 || raids<cleared) return false;
        for(int i=0;i<Count;i++) {
            if(stars[i]<0 || stars[i]>3 || times[i]<0 || grade[i]<0 || grade[i]>3) return false;
            if(i<cleared && (times[i]==0 || grade[i]==0)) return false;
            if(i>=cleared && (stars[i]>0 || times[i]>0 || grade[i]>0 || (loot & 1<<i)!=0)) return false;
        }
        for(int i=0;i<3;i++) if(tuning[i]<0 || tuning[i]>3) return false;
        for(int i=0;i<32;i++) if(played[i]<wins[i] || wins[i]<0) return false;
        return true;
    }
    [Serializable] class Envelope { public int version;public string data,digest; }
    public static Logbook Load(string path,out string status) {
        FindRecord(path,out var book,out status);
        return book??new Logbook();
    }
    // Readers and writers must agree on which generation is authoritative.
    static string FindRecord(string path,out Logbook book,out string status) {
        book=null;status="";
        if(string.IsNullOrEmpty(path)) return null;
        bool present=false;
        foreach(string file in new[]{path,path+".tmp",path+".bak"}) {
            if(!File.Exists(file)) continue;
            present=true;
            if(TryRead(file,out var item,out bool future)) {
                if(file!=path) status="restored";
                book=item;
                return file;
            }
            if(future) {status="newer";return null;}
        }
        if(present) status="invalid";
        return null;
    }
    static bool TryRead(string path,out Logbook book,out bool future) {
        book=null;future=false;
        try {
            if(!File.Exists(path) || new FileInfo(path).Length>262144) return false;
            var item=JsonUtility.FromJson<Envelope>(File.ReadAllText(path,Encoding.UTF8));
            if(item==null) return false;
            if(item.version>1) {future=true;return false;}
            if(item.version!=1 || string.IsNullOrWhiteSpace(item.data) || item.digest!=Hash128.Compute(item.data).ToString()) return false;
            book=JsonUtility.FromJson<Logbook>(item.data);
            return book!=null && book.Valid();
        } catch(Exception) {return false;}
    }
    static void Publish(string temp,string path,bool keepBackup) {
        if(File.Exists(path)) File.Replace(temp,path,keepBackup?path+".bak":path+".damaged."+DateTime.UtcNow.Ticks);
        else File.Move(temp,path);
    }
    public bool Write(string path) {
        if(string.IsNullOrEmpty(path) || !Valid()) return false;
        string temp=path+".tmp";
        try {
            Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(path)));
            string source=FindRecord(path,out _,out var status);
            if(status=="newer") return false;
            bool good=source==path;
            // Recovery may have selected .tmp as the only valid save. Move it
            // to the primary slot before reusing .tmp for the next generation.
            if(source==temp) {
                Publish(temp,path,false);
                good=true;
            }
            string data=JsonUtility.ToJson(this);
            var payload=new Envelope {version=1,data=data,digest=Hash128.Compute(data).ToString()};
            var content=Encoding.UTF8.GetBytes(JsonUtility.ToJson(payload));
            using(var output=new FileStream(temp,FileMode.Create,FileAccess.Write,FileShare.None)) {
                output.Write(content,0,content.Length);output.Flush(true);
            }
            if(!TryRead(temp,out _,out _)) return false;
            Publish(temp,path,good);
            return true;
        } catch(Exception) {return false;}
    }
}

