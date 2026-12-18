using UnityEngine;
using UnityEngine.Rendering;
public sealed class Splashes {
    struct Bead {
        public float life,span,radius;
        public int team;
        public Vector3 from,to,initial,accel;
        public bool ring;
    }
    readonly Bead[] beads=new Bead[520];
    int next;
    readonly int[] shots=new int[8],downs=new int[8];
    readonly float[] swim=new float[8],step=new float[8];
    readonly Material[] inks=new Material[2];
    readonly Matrix4x4[][] matrices={new Matrix4x4[520],new Matrix4x4[520],new Matrix4x4[520],new Matrix4x4[520]};
    readonly int[] buckets=new int[4];
    Mesh bead,hoop;
    public Splashes() {
        // Small droplets use an octagonal sphere instead of a dense primitive.
        const int sides=8;
        var verts=new Vector3[26];
        int[] indices=new int[48*3];int at=0;
        verts[0]=Vector3.down*.5f;verts[25]=Vector3.up*.5f;
        for(int j=0;j<3;j++) {
            float a=(j-1)*Mathf.PI*.25f;
            for(int s=0;s<sides;s++) {
                float b=s*Mathf.PI*2/sides;
                int x=1+j*sides+s,y=1+j*sides+(s+1)%sides;
                verts[x]=.5f*new Vector3(Mathf.Cos(a)*Mathf.Sin(b),Mathf.Sin(a),Mathf.Cos(a)*Mathf.Cos(b));
                if(j==0) {indices[at++]=0;indices[at++]=y;indices[at++]=x;}
                if(j==2) {indices[at++]=x;indices[at++]=y;indices[at++]=25;}
                else {
                    indices[at++]=x;indices[at++]=y;indices[at++]=x+sides;
                    indices[at++]=y;indices[at++]=y+sides;indices[at++]=x+sides;
                }
            }
        }
        bead=new Mesh{name="Pearl",vertices=verts,triangles=indices};
        bead.RecalculateNormals();
        const int N=24;
        var v=new Vector3[N*2];
        var tris=new int[N*6];
        for(int i=0;i<N;i++) {
            var dir=Quaternion.Euler(0,360f*i/N,0)*Vector3.forward;
            int a=2*i,b=2*((i+1)%N);
            v[a]=dir;v[a+1]=dir*.79f;
            int j=i*6;
            tris[j]=a;tris[j+1]=b;tris[j+2]=a+1;
            tris[j+3]=a+1;tris[j+4]=b;tris[j+5]=b+1;
        }
        hoop=new Mesh{name="Wake",vertices=v,triangles=tris};
        hoop.RecalculateNormals();
    }
    public void Reset(Color a,Color b) {
        System.Array.Clear(beads,0,beads.Length);System.Array.Clear(shots,0,8);System.Array.Clear(downs,0,8);
        for(int i=0;i<2;i++) {inks[i]=Coat.Get(i==0?a:b);inks[i].enableInstancing=true;}
    }
    public void Splash(Vector3 pos,int team,int amount,float size) {
        for(int i=0;i<amount;i++) {
            var vel=(Random.insideUnitSphere+Vector3.up)*size;
            Add(pos,team,Random.Range(.18f,.44f),Random.Range(.025f,.117f),vel,Vector3.down*18);
        }
    }
    void Add(Vector3 origin,int team,float life,float r,Vector3 velocity,Vector3 accel,bool ripple=false) {
        beads[next++%(Preferences.Light?244:beads.Length)]=new Bead{from=origin,team=team,life=life,span=life,radius=r,initial=velocity,accel=accel,ring=ripple};
    }
    public void Step(Pilot p,float dt,Chirps audio) {
        int id=p.id;
        if(downs[id]!=p.downs) {
            downs[id]=p.downs;
            Splash(p.Pos+Vector3.up*.67f,3-p.team,35,4.9f);
        }
        if(!p.Alive || p.left) return;
        if(shots[id]!=p.shot) {
            shots[id]=p.shot;
            var start=p.art is Machine enemy && enemy.muzzle?enemy.muzzle.position:
                p.art is CrewPilot player?player.Muzzle:p.Eye+p.Facing*new Vector3(.32f,-.22f,.72f);
            Vector3 delta=p.tip-start;
            if(delta.sqrMagnitude<1700 && delta.sqrMagnitude>.04f) {
                float time=Mathf.Clamp(delta.magnitude/55,.065f,.32f);
                for(int j=0;j<4;j++) Add(start,p.team,time+j*.008f,.18f-j*.027f,delta/(time+j*.008f),Vector3.zero);
                Splash(p.tip,p.team,5,2);
            }
            Splash(start,p.team,3,1.4f);
        }
        step[id]-=dt;swim[id]-=dt;
        if(p.form==Form.Flow && !p.Hidden && swim[id]<=0) {
            Add(p.Pos+Vector3.up*.048f,p.team,.32f,.59f,Vector3.zero,Vector3.zero,true);
            swim[id]=.078f;
        }
        bool footfall=!p.Diving && p.art is CrewPilot pilot && pilot.Motion.Stepped;
        bool timed=p.Diving || p.art is not CrewPilot;
        if(step[id]<0 && (footfall || timed && p.velocity.sqrMagnitude>2) && (p.grounded || p.form==Form.Climb)) {
            float gain=p.Diving?.42f:.29f;
            audio.Play(p.Diving?Cue.Flow:Cue.Step,p.Pos,gain);
            step[id]=p.Diving?.218f:footfall?.125f:.31f;
        }
    }
    public void Render(float dt) {
        System.Array.Clear(buckets,0,4);
        for(int i=0;i<beads.Length;i++) {
            ref var b=ref beads[i];
            if(b.life<=0) continue;
            b.life-=dt;
            float t=b.span-b.life;
            var point=b.from+t*b.initial+.5f*t*t*b.accel;
            float r=b.radius*(b.ring?t/b.span+.16f:Mathf.Clamp01(b.life/b.span*3));
            int k=b.team-1+(b.ring?2:0);
            matrices[k][buckets[k]++]=Matrix4x4.TRS(point,Quaternion.identity,Vector3.one*r);
        }
        for(int i=0;i<4;i++) if(buckets[i]>0) {
            var parameters=new RenderParams(inks[i%2]){shadowCastingMode=ShadowCastingMode.Off,receiveShadows=false};
            Graphics.RenderMeshInstanced(parameters,i<2?bead:hoop,0,matrices[i],buckets[i]);
        }
    }
    public void Dispose() {Object.Destroy(hoop);Object.Destroy(bead);}
}
