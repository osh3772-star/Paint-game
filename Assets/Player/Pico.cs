using UnityEngine;
public abstract class Performer {
    protected readonly Pilot p;
    public bool celebrate,defeat;
    protected MeshFilter[] shell;
    protected Performer(Pilot pilot) {p=pilot;}
    public abstract void Spawn();
    public abstract void Animate(float dt);
    Material echo;
    SkinnedMeshRenderer[] skins;
    public void SetEcho(Material next) {
        if(echo==next)return;
        echo=next;
        skins??=p.root.GetComponentsInChildren<SkinnedMeshRenderer>(true);
        foreach(var skin in skins) if(skin) {
            var basePaint=skin.sharedMaterial;
            skin.sharedMaterials=next?new[]{basePaint,next}:new[]{basePaint};
        }
    }
    public void Outline(RenderParams parameters) {
        SetEcho(parameters.material);
        shell??=p.root.GetComponentsInChildren<MeshFilter>(true);
        foreach(var part in shell) if(part && part.gameObject.activeInHierarchy) {
            var mesh=part.sharedMesh;
            var matrix=part.transform.localToWorldMatrix;
            for(int i=0;i<mesh.subMeshCount;i++) Graphics.RenderMesh(parameters,mesh,i,matrix);
        }
    }
}
public class Pico : Performer {
    static readonly string[] weapons={"shooter","roller","charger","bucket","gatling","bow","dual-pistols","brush"};
    internal static string Weapon(int slot,int finish)=>slot switch {
        0 when (finish&4)==0=>"InkGun",5 when (finish&1)!=0=>"umbrella-shield",
        7 when (finish&2)!=0=>"sword",_=>weapons[slot]};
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
    readonly FryRig fish;
    Transform tool,scanner,rotor;
    public Transform Port {get;private set;}
    readonly Color color;
    float clock,spawn=1;
    int slot=-1;
    public Pico(Pilot player,Color tint,int style):base(player) {
        color=tint;
        fish=new FryRig(p.root);p.walker=fish.root;
        p.drop=new GameObject("Submerged").transform;p.drop.SetParent(p.root,false);
        p.drop.gameObject.SetActive(false);
    }
    public string accessory;
    public override void Spawn()=>spawn=0;
    public override void Animate(float dt) {
        if(slot!=p.kit && accessory!=null) {
            slot=p.kit;shell=null;
            if(tool) Object.Destroy(tool.gameObject);
            tool=IslandArt.Fixture(accessory,p.walker,Vector3.zero,color);
            scanner=tool.Find("Dish");rotor=tool.Find("Rotor");
            Port=scanner?scanner.Find("Signal"):tool.Find(rotor?"Muzzle":"Signal");
            tool.localScale*=.59f;
        }
        clock+=dt;
        if(p.Diving)return;
        spawn=Mathf.Min(1,spawn+dt*4);
        float motion=Mathf.Clamp01(p.velocity.magnitude/5);
        fish.Swim(clock,motion);
        p.walker.localScale=Vector3.one*(1.62f*spawn);
        p.walker.localPosition=Vector3.up*(.46f+Mathf.Sin(clock*6)*.079f);
        p.walker.localRotation=Quaternion.Euler(8*motion,Mathf.Sin(clock*4)*6,Mathf.Sin(clock*5)*5);
        float action=p.firing?1:0;
        if(!tool)return;
        if(scanner) scanner.localRotation=Quaternion.Euler(0,Mathf.Sin(clock*2.6f)*34*(1-action),0);
        if(rotor) {
            rotor.localRotation=Quaternion.Euler(0,0,clock*(action>0?720:84));
        }
        tool.localPosition=new Vector3(.236f,.071f,.18f+action*.045f);
        tool.localRotation=Quaternion.Euler(slot==1||slot==7?0:action*19,0,0);
    }
}
