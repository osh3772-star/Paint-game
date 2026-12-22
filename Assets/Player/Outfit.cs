// The first 128 values were preset IDs. Each new ID represents one independent set of slots.
public readonly struct Outfit {
    public const int First=128, ToneCount=9, PerTone=3*5*5*3*3*3*2*8*6, Bodies=4, Crew=PerTone*ToneCount, Count=Crew*2;
    public readonly int body,hair,clothes,hat,phones,glasses,fry,finish,sub,tone;
    public Outfit(int body,int hair,int clothes,int hat,int phones,int glasses,int fry,int finish,int sub=0,int tone=0) {
        this.body=body;this.hair=hair;this.clothes=clothes;this.hat=hat;this.phones=phones;
        this.glasses=glasses;this.fry=fry;this.finish=finish;this.sub=sub;this.tone=tone;
    }
    public int Code=>First+body%3+Crew*(body/3)+3*hair+15*clothes+75*hat+225*phones+675*glasses+2025*fry+4050*finish+32400*sub+PerTone*tone;
    public static Outfit Read(int code) {
        if(code<0 || code>=First+Count) return default;
        if(code<First) {
            int old=((code>>1)&3)+((code>>5)&1)*4;
            return new Outfit(old switch {1=>1,2 or 6 or 7=>2,_=>0},0,0,
                old switch {0=>1,5=>2,_=>0},old switch {2=>1,6=>2,_=>0},
                old==4?1:0,old==3||old==7?1:0,((code>>6)&1)*3);
        }
        int v=code-First;
        // Bodies past the first three live in a second block, so that saved looks keep their number.
        int late=v/Crew;v%=Crew;if(late>0)v-=v%3;
        return new Outfit(v%3+3*late,v/3%5,v/15%5,v/75%3,v/225%3,v/675%3,v/2025%2,v/4050%8,v/32400%6,v/PerTone);
    }
    public int Cycle(int slot,int dir) {
        if(slot==0)return new Outfit(((body+dir)%Bodies+Bodies)%Bodies,hair,clothes,hat,phones,glasses,fry,finish,sub,tone).Code;
        int step=slot switch {0=>1,1=>3,2=>15,3=>75,4=>225,5=>675,6=>2025,7=>4050,8=>8100,9=>16200,10=>32400,11=>PerTone,_=>throw new System.ArgumentOutOfRangeException(nameof(slot))};
        int count=slot switch {1 or 2=>5,6 or 7 or 8 or 9=>2,10=>6,11=>ToneCount,_=>3};
        int old=(Code-First)/step%count;
        return Code+step*(((old+dir%count+count)%count)-old);
    }
}
