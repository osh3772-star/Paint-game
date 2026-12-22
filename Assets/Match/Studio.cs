using UnityEngine;
public partial class Drift {
    Transform skyline,lobby;
    Material sky;
    int current=-1;
    readonly Vector4[] shadows=new Vector4[8];
    Pilot podium;
    void DropPodium() {
        if(podium==null) return;
        podium.root.gameObject.SetActive(false);
        Destroy(podium.root.gameObject);podium=null;
    }
    void Podium(float dt) {
        if(podium==null) {
            podium=new Pilot(me.id,me.team,transform,ColorOf(me.team),cfg,link?.seats[me.id]?.look??prefs.look);
            podium.Warp(Vector3.up*40);
            podium.body.enabled=false;
            podium.kit=me.kit;podium.grounded=true;podium.yaw=151;podium.pitch=0;
            if(podium.art!=null) {
                int lead=RelativeScore(me.team);
                podium.art.celebrate=lead>0;podium.art.defeat=lead<0;
                podium.art.Spawn();
            }
        }
        podium.Show(dt);
        cam.transform.SetPositionAndRotation(new Vector3(1.74f,41.08f,-4.01f),Quaternion.Euler(3,0,0));
        cam.fieldOfView=40;
    }
    void Stage() {
        if(SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null) return;
        if(!sky) {
            sky=new Material(Resources.Load<Shader>("Panorama"));
            RenderSettings.skybox=sky;
            lobby=Pico.Model("MAP_Showroom_A",transform,Color.white);
            lobby.position=new Vector3(0,40,0);lobby.rotation=Quaternion.Euler(0,180,0);
        }
        Shader.SetGlobalFloat("_Coast",AtSea?1:0);
        ObjectiveView(Time.deltaTime);
        if(!AtSea && mapIndex!=current) {
            current=mapIndex;
            if(skyline) Destroy(skyline.gameObject);
            skyline=IslandArt.Arena(current,court.root.transform,field.a,field.b);
            IslandArt.District(skyline,current);
            Shader.SetGlobalFloat("_Night",current switch {1=>1,2=>.18f,3=>.76f,_=>0});
        }
        for(int i=0;i<8;i++) shadows[i]=Vector4.zero;
        foreach(var p in crew) {
            if(!p.Alive || p.left || p.Hidden || p.flight>0) continue;
            shadows[p.id]=new Vector4(p.Pos.x,p.Pos.y,p.Pos.z,p.Diving?.41f:1);
        }
        Shader.SetGlobalVectorArray("_Riders",shadows);
    }
    void Present() {
        if(Shown is Page.Style or Page.Kit) return;
        if(Shown==Page.Title || Shown==Page.Main || Shown==Page.Name || Shown==Page.Setup || Shown==Page.Join || Shown==Page.Solo) {
            TryOn();
            float t=Time.unscaledTime;
            angle=12*Mathf.Sin(.76f*t);
            cam.transform.SetPositionAndRotation(new Vector3(-.97f,41.1f,-3.56f),Quaternion.Euler(4,0,0));
            cam.fieldOfView=41;
            if(fitting!=null) fitting.grounded=true;
        }
    }
}
