using UnityEngine;
using UnityEngine.InputSystem;
using System;
using System.Collections.Generic;

public partial class Drift : MonoBehaviour {
    bool debugPanel, infinite, invulnerable;
    float fps;
    [NonSerialized] public StormLab lab;
    Curtain curtain;
    public InkField field;
    public Rules cfg;
    Camera cam;
    Court court;
    Splashes splashes;
    Readout ui;
    readonly Controls controls=new();
    readonly Shoulder shoulder=new();
    public Pilot me;
    public List<Pilot> crew=new();
    public Orders? forced;
    (Vector3 eye,Quaternion turn,float lens)? holdView;
    public static readonly Color Navy=new Color32(26,26,30,255), Lime=new Color32(212,239,1,255);
    public Color ColorOf(int team)=>team==1?field.a:field.b;
    void Start() {
        if(!lab && RunCheck.Arg("-jdStress")!=null) {
            enabled=false;UnityEngine.SceneManagement.SceneManager.LoadScene("StormLab");return;
        }
        cfg=JsonUtility.FromJson<Rules>(Resources.Load<TextAsset>("Rules").text);
        curtain=new Curtain(transform);
        ui=new Readout(transform);
        cam=Camera.main;cam.nearClipPlane=.055f;
        if(SystemInfo.graphicsDeviceType!=UnityEngine.Rendering.GraphicsDeviceType.Null)
            splashes=new Splashes{kits=cfg.kits};
        GameObject.Find("Platform")?.SetActive(false);
        court=new Court(new Color32(255,97,41,255),new Color32(36,90,255,255));
        field=court.field;
        audioBank=new Chirps(transform);
        if(splashes!=null) splashes.sing=(tone,at,gain)=>audioBank.Sing(tone,at,gain);
        Boot();
        if(lab) {page=Page.Play;mapIndex=1;cfg.duration=2800;StartRound();}
        else if(RunCheck.Arg("-jdRound")!=null && RunCheck.Arg("-jdReview")==null) {page=Page.Play;mapIndex=int.Parse(RunCheck.Arg("-jdMap","0"));StartRound();}
        else page=Page.Title;
        QualitySettings.vSyncCount=0;Application.targetFrameRate=PeerCheck.Active?60:Preferences.caps[prefs.refresh];
        Cursor.lockState=CursorLockMode.None;
    }
    Pilot AddPilot(int id,int team) {
        var p=new Pilot(id,team,court.root.transform,ColorOf(team),cfg,link?.seats[id]?.look??(id==0?prefs.look:BotLook(id)));
        crew.Add(p);return p;
    }
    void Update() {
        fps=Mathf.Lerp(fps,1/Mathf.Max(.001f,Time.unscaledDeltaTime),.08f);
        if(!Online && page==Page.Play && Keyboard.current?.f3Key.wasPressedThisFrame==true) debugPanel=!debugPanel;
        curtain.Tick();
        float dt=Time.deltaTime;
        if(PeerCheck.Active) {if(link!=null) DriveTest(dt);return;}
        if(Online) NetworkTick(dt);
        else if(page==Page.Play && overlay==Page.None) {
            if(AtSea) VoyageTick(dt);else TickRound(dt);
        }
        if(InMatch && !recorded && !AtSea && phase==Phase.Score && !practice && !Spectating && me!=null) {
            recorded=true;
            logbook.RecordMatch(me.kit,RelativeScore(me.team),me.outs,me.downs,me.points);
            StoreJournal();
        }
        if(lab) lab.View(cam);
        else if(holdView is {} hold) {cam.transform.SetPositionAndRotation(hold.eye,hold.turn);cam.fieldOfView=hold.lens;}
        else if(page==Page.Play) FollowView(dt);
        else {
            cam.transform.SetPositionAndRotation(new Vector3(0,12,-22),Quaternion.Euler(30,9,0));
            cam.fieldOfView=58;
        }
        if(!InMatch) Present();
        if(page==Page.Play && phase==Phase.Live) Feel();else controls.Calm(true);
        Stage();field.Settle(dt);field.Flush();ScoreMusic();
        if(splashes!=null && InMatch && phase==Phase.Live) {
            foreach(var p in crew) {splashes.Step(p,dt,audioBank);splashes.Guard(p,dt);}
            foreach(var f in feats) splashes.Show(f,dt,me?.team??1,cam.transform,cfg);
            splashes.Settle();
            splashes.Render(dt,cam.transform);
        }
        bool active=Playing && !debugPanel;
        Cursor.lockState=active?CursorLockMode.Locked:CursorLockMode.None;
        Motion();
        ui.Begin();
        if(page==Page.Play && overlay==Page.None) {
            if(AtSea) VoyageHud();else DrawHUD();
        }
        Menus();
        ui.End();
    }
    void OnDestroy() {controls.Calm(true);IslandArt.Release();splashes?.Dispose();controls.gyro.Dispose();if(chart) Destroy(chart);if(sky) Destroy(sky);if(allyEcho) Destroy(allyEcho);audioBank?.Dispose();court?.Dispose();Cursor.lockState=CursorLockMode.None;}
    void OnGUI() {
        if(page==Page.Play && phase==Phase.Live) GUI.Label(new Rect(12,12,145,32),Online?$"{fps:F0} fps":$"{fps:F0} fps   F3");
        if (!debugPanel || Online || page!=Page.Play) return;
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

