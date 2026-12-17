using UnityEngine;
public abstract class Performer {
    protected readonly Pilot p;
    public bool celebrate,defeat;
    protected MeshFilter[] shell;
    protected Performer(Pilot pilot) {p=pilot;}
    public abstract void Spawn();
    public abstract void Animate(float dt);
    public void Outline(RenderParams parameters) {
        shell??=p.root.GetComponentsInChildren<MeshFilter>(true);
        foreach(var part in shell) if(part && part.gameObject.activeInHierarchy) {
            var mesh=part.sharedMesh;
            var matrix=part.transform.localToWorldMatrix;
            for(int i=0;i<mesh.subMeshCount;i++) Graphics.RenderMesh(parameters,mesh,i,matrix);
        }
    }
}
public class Pico : Performer {
    internal static readonly string[] names={"Coral","Picnic","Prism","Bubble","Rhythm","Fanfare","Coral","Picnic"};
    static readonly Color32[] lens={new(88,255,235,255),new(255,199,34,255),new(237,114,255,255),new(86,173,255,255)};
    public static Transform Model(string name,Transform parent,Color team,int style=0) {
        var proto=Resources.Load<GameObject>("Studio/"+name);
        var obj=Object.Instantiate(proto,parent,false);
        foreach(var mesh in obj.GetComponentsInChildren<MeshRenderer>(true)) {
            var mats=mesh.sharedMaterials;
            for(int i=0;i<mats.Length;i++) {
                Color swatch=mats[i].name switch {
                    "Team"=>team,"Lens"=>lens[(style>>3)&3],_=>Color.white
                };
                mats[i]=Coat.Get(swatch);
            }
            mesh.sharedMaterials=mats;
            mesh.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
            mesh.lightProbeUsage=UnityEngine.Rendering.LightProbeUsage.Off;
            mesh.reflectionProbeUsage=UnityEngine.Rendering.ReflectionProbeUsage.Off;
        }
        return obj.transform;
    }
    readonly Transform face,torso,left,right,hand,free,crest;
    Transform tool;
    readonly Color color;
    readonly Vector3 baseScale;
    float clock,squash,turn,action,flash,recoil,spawn=1;
    int slot=-1,oldShot;
    bool onGround;
    public Pico(Pilot player,Color tint,int style):base(player) {
        color=tint;
        p.walker=Model("CHR_Pico_A",p.root,color,style);
        p.drop=Model("CHR_Pico_Flow",p.root,color,style);
        p.drop.gameObject.SetActive(false);
        face=p.walker.Find("Bell");torso=p.walker.Find("Body");
        left=p.walker.Find("BootL");right=p.walker.Find("BootR");
        hand=p.walker.Find("GloveL");free=p.walker.Find("GloveR");
        for(int i=0;i<4;i++) {
            var t=p.walker.Find("Crest"+i);
            if(i==(style>>1&3)) {crest=t;t.SetParent(face,true);}
            else t.gameObject.SetActive(false);
        }
        baseScale=(style&1)==0?new Vector3(.91f,.91f,.91f):new Vector3(1.025f,.848f,1.02f);
        p.walker.localScale=baseScale;
    }
    public string accessory;
    public override void Spawn()=>spawn=0;
    public override void Animate(float dt) {
        if(slot!=p.kit) {
            slot=p.kit;shell=null;
            if(tool) Object.Destroy(tool.gameObject);
            tool=accessory!=null?IslandArt.Fixture(accessory,hand,Vector3.zero,color):Model("WPN_"+names[slot]+"_A",hand,color);
            tool.localPosition=new Vector3(.056f,-.105f,.416f);
            if(slot==6||slot==7) tool.localScale=Vector3.one*.8f;
        }
        clock+=dt;
        float swim=p.Hidden?.04f:p.form==Form.Flow?.55f:1;
        float f=Mathf.Min(1,dt*15);
        p.drop.localScale=Vector3.Lerp(p.drop.localScale,new Vector3(.9f,.68f+Mathf.Sin(clock*14)*.11f,1.09f)*swim,f);
        p.drop.localRotation=Quaternion.Euler(p.form==Form.Climb?-84:Mathf.Sin(clock*13)*7,0,Mathf.Sin(clock*12)*9);
        if(p.Diving) {squash=.25f;return;}
        float motion=Mathf.Clamp01(p.velocity.magnitude/5);
        turn+=dt*(6+motion*8);
        float step=Mathf.Sin(turn)*motion;
        bool air=!p.grounded && Mathf.Abs(p.vertical)>1;
        if(p.grounded && !onGround && p.vertical<0) squash=.16f;
        onGround=p.grounded;
        if(oldShot!=p.shot) {oldShot=p.shot;recoil=1;}
        if(p.flash>0) flash=p.flash*4;
        spawn=Mathf.Min(1,spawn+dt*3.8f);
        float spring=1+.16f*Mathf.Sin(spawn*Mathf.PI);
        float scale=spawn*spring;
        squash=Mathf.MoveTowards(squash,0,dt*1.6f);
        recoil=Mathf.MoveTowards(recoil,0,dt*7.5f);
        flash=Mathf.MoveTowards(flash,0,dt*5);
        action=Mathf.Lerp(action,p.firing?1:0,f);
        p.walker.localScale=Vector3.Scale(baseScale,new Vector3(1+squash*.42f,1-squash,1+squash*.42f))*scale;
        float bob=.011f*Mathf.Sin(clock*3.1f)+.062f*Mathf.Abs(step);
        if(celebrate) bob+=Mathf.Abs(Mathf.Sin(clock*6))*.308f;
        p.walker.localPosition=Vector3.up*bob;
        p.walker.localRotation=Quaternion.Euler(motion*6-flash*14,0,step*3);
        torso.localRotation=Quaternion.Euler(0,step*9,0);
        face.localRotation=Quaternion.Euler(defeat?22:Mathf.Clamp(p.pitch*.46f,-20,25)-recoil*3,step*-6,step*3+Mathf.Sin(clock*3)*2);
        crest.localRotation=Quaternion.Euler(step*11+Mathf.Sin(clock*5)*5,0,4*Mathf.Sin(clock*4));
        left.localRotation=Quaternion.Euler(air?33:step*44,0,0);
        right.localRotation=Quaternion.Euler(air?-40:-step*44,0,0);
        float lift=slot==1||slot==7?0:action*(Mathf.Clamp(p.pitch,-34,42)-21);
        hand.localRotation=Quaternion.Euler(lift+step*(1-action)*14-recoil*8,0,celebrate?95:0);
        free.localRotation=Quaternion.Euler(air?-45:-step*28+action*16,action*28,celebrate?-131:0);
        tool.localRotation=Quaternion.Euler(slot==1||slot==7?0:action*19,0,slot==4?clock*430:0);
    }
}
