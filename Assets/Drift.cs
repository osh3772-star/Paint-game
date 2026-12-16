using UnityEngine;
using UnityEngine.InputSystem;
using System;
using System.Collections.Generic;

public partial class Drift : MonoBehaviour {
    bool debugPanel, infinite, invulnerable;
    float fps;
    Curtain curtain;
    public InkField field;
    public Rules cfg;
    Camera cam;
    Court court;
    Readout ui;
    readonly Controls controls=new();
    readonly Shoulder shoulder=new();
    public Pilot me;
    public List<Pilot> crew=new();
    public Orders? forced;
    public static readonly Color Navy=new Color32(24,37,59,255), Lime=new Color32(209,255,72,255);
    public Color ColorOf(int team)=>team==1?field.a:field.b;
    void Start() {
        cfg=JsonUtility.FromJson<Rules>(Resources.Load<TextAsset>("Rules").text);
        curtain=new Curtain(transform);
        ui=new Readout(transform);
        cam=Camera.main;
        GameObject.Find("Platform")?.SetActive(false);
        court=new Court(new Color32(255,97,41,255),new Color32(36,90,255,255));
        field=court.field;
        me=AddPilot(0,1);
        me.Warp(new Vector3(0,.04f,-22));
        Physics.SyncTransforms();
        shoulder.Follow(cam,me,1);
        QualitySettings.vSyncCount=0;Application.targetFrameRate=120;
        Cursor.lockState=CursorLockMode.Locked;
    }
    Pilot AddPilot(int id,int team) {
        var p=new Pilot(id,team,court.root.transform,ColorOf(team),cfg);
        crew.Add(p);return p;
    }
    void TickPilot(Pilot p,Orders o,float dt) {
        p.Move(o,field,cfg,dt);
        p.cooldown-=dt;
        p.firing=o.shoot && !p.Diving && p.lockout<=0;
        if(!p.firing) p.tank=Mathf.Min(cfg.capacity,p.tank+dt*
            (p.form==Form.Flow || p.form==Form.Climb?cfg.refill:cfg.dryRefill));
        if(p.form==Form.Slowed && !invulnerable) p.hp=Mathf.Max(0,p.hp-dt*cfg.burn);
        if(p.firing && p.cooldown<=0) Spray(p);
        p.Show(dt);
    }
    void Spray(Pilot p) {
        var kit=cfg.kits[p.kit];
        if(p.tank<kit.cost) return;
        p.cooldown=kit.period;
        if(!infinite) p.tank-=kit.cost;
        var origin=p.Eye;
        var aim=Quaternion.LookRotation(Shoulder.Target(p,kit.range)-origin);
        Vector2 spread=UnityEngine.Random.insideUnitCircle*kit.spread;
        var dir=aim*Quaternion.Euler(spread.x,spread.y,0)*Vector3.forward;
        if(Physics.Raycast(origin,dir,out var hit,kit.range,1)) {
            p.points+=field.Splat(hit,p.team,kit.radius);
        }
        if(Physics.Raycast(p.Pos+Vector3.up*.38f,Vector3.down,out var drip,.84f,1))
            p.points+=field.Splat(drip,p.team,.49f);
    }
    void Update() {
        fps=Mathf.Lerp(fps,1/Mathf.Max(.001f,Time.unscaledDeltaTime),.08f);
        if(Keyboard.current?.f3Key.wasPressedThisFrame==true || Curtain.Back) {
            debugPanel=!debugPanel;
            Cursor.lockState=debugPanel?CursorLockMode.None:CursorLockMode.Locked;
        }
        curtain.Tick();
        float dt=Time.deltaTime;
        TickPilot(me,forced??(debugPanel?default:controls.Sample()),dt);
        shoulder.Follow(cam,me,dt);
        field.Flush();
        ui.Begin();
        DrawHUD();
        ui.End();
    }
    void DrawHUD() {
        ui.Box(460,18,360,50,Navy);
        ui.Label(460,18,360,50,$"{field.Percent(1):0.00}%     /     {field.Percent(2):0.00}%",25,Color.white);
        ui.Label(600,320,80,80,"+",36,Navy);
        ui.Box(44,623,244,57,Navy);
        ui.Box(53,661,226*me.tank/cfg.capacity,9,ColorOf(me.team));
        ui.Label(52,623,220,36,me.tank<cfg.kits[me.kit].cost?"잉크 부족  /  잠수":$"INK    {me.tank:F0}    /    {me.hp:F0} HP",19,Color.white);
    }
    void OnDestroy() {court?.Dispose();Cursor.lockState=CursorLockMode.None;}
    void OnGUI() {
        GUI.Label(new Rect(10,10,150,32),$"{fps:F0} fps   F3");
        if (!debugPanel) return;
        GUILayout.BeginArea(new Rect(10,50,200,260),"Workshop",GUI.skin.window);
        infinite=GUILayout.Toggle(infinite,"Infinite pigment");
        invulnerable=GUILayout.Toggle(invulnerable,"Invulnerable");
        if(GUILayout.Button("Center")) me.Warp(Vector3.up*5);
        if(GUILayout.Button("Clear")) field.Clear();
        Time.timeScale=GUILayout.HorizontalSlider(Time.timeScale,0,3);
        if(GUILayout.Button("Pause / resume")) Time.timeScale=Time.timeScale==0?1:0;
        GUILayout.EndArea();
    }
}
