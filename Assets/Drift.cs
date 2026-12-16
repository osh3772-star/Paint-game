using UnityEngine;
using UnityEngine.InputSystem;
using System;

public partial class Drift : MonoBehaviour {
    bool debugPanel, infinite, invulnerable;
    float fps;
    Transform pilot;
    Curtain curtain;
    public InkField field;
    public Rules cfg;
    Camera cam;
    GameObject arena;
    Readout ui;
    float cooldown, tank;
    void Start() {
        cfg=JsonUtility.FromJson<Rules>(Resources.Load<TextAsset>("Rules").text);
        curtain=new Curtain(transform);
        ui=new Readout(transform);
        cam=Camera.main;
        GameObject.Find("Platform")?.SetActive(false);
        arena=new GameObject("Arena");
        field=new InkField(new Color32(255,97,41,255),new Color32(36,90,255,255));
        var floor=new GameObject("Court").AddComponent<BoxCollider>();
        floor.transform.SetParent(arena.transform,false);
        floor.size=new Vector3(36,1,54);
        floor.center=Vector3.down*.5f;
        field.Add(floor,false);
        field.Seal(new());
        tank=cfg.capacity;
        Physics.SyncTransforms();
    }
    public int Fire(int t=1) {
        var kit=cfg.kits[0];
        if(tank<kit.cost || cooldown>0) return 0;
        cooldown=kit.period;
        if(!infinite) tank-=kit.cost;
        var ray=cam.ViewportPointToRay(new Vector3(.5f,.5f,0));
        return Physics.Raycast(ray,out var hit,kit.range)?field.Splat(hit,t,kit.radius):0;
    }
    void Update() {
        fps=Mathf.Lerp(fps,1/Mathf.Max(.001f,Time.unscaledDeltaTime),.08f);
        if(Keyboard.current?.f3Key.wasPressedThisFrame==true) debugPanel=!debugPanel;
        curtain.Tick();
        cooldown-=Time.deltaTime;
        if(Mouse.current?.leftButton.isPressed==true || Gamepad.current?.rightTrigger.isPressed==true) Fire();
        field.Flush();
        ui.Begin();
        ui.Label(410,12,460,54,$"{field.Percent(1):0.00}%     /     {field.Percent(2):0.00}%",30,Color.white);
        ui.Label(600,320,80,80,"+",36,Color.white);
        ui.End();
    }
    void OnDestroy() {field?.Dispose();}
    void OnGUI() {
        GUI.Label(new Rect(10,10,150,32),$"{fps:F0} fps   F3");
        if (!debugPanel) return;
        GUILayout.BeginArea(new Rect(10,50,200,260),"Workshop",GUI.skin.window);
        infinite=GUILayout.Toggle(infinite,"Infinite pigment");
        invulnerable=GUILayout.Toggle(invulnerable,"Invulnerable");
        if(GUILayout.Button("Center") && pilot) pilot.position=Vector3.up*5;
        if(GUILayout.Button("Clear")) field.Clear();
        Time.timeScale=GUILayout.HorizontalSlider(Time.timeScale,0,3);
        if(GUILayout.Button("Pause / resume")) Time.timeScale=Time.timeScale==0?1:0;
        GUILayout.EndArea();
    }
}
