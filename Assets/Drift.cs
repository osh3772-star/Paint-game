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
        audioBank=new Chirps(transform);Boot();
        if(RunCheck.Arg("-jdRound")!=null) {page=Page.Play;StartRound();}
        else page=Page.Title;
        QualitySettings.vSyncCount=0;Application.targetFrameRate=120;
        Cursor.lockState=CursorLockMode.None;
    }
    Pilot AddPilot(int id,int team) {
        var p=new Pilot(id,team,court.root.transform,ColorOf(team),cfg);
        crew.Add(p);return p;
    }
    void Update() {
        fps=Mathf.Lerp(fps,1/Mathf.Max(.001f,Time.unscaledDeltaTime),.08f);
        if(!Online && page==Page.Play && Keyboard.current?.f3Key.wasPressedThisFrame==true) debugPanel=!debugPanel;
        curtain.Tick();
        float dt=Time.deltaTime;
        if(PeerCheck.Active) {if(link!=null) DriveTest(dt);return;}
        if(Online) NetworkTick(dt);
        else if(page==Page.Play && overlay==Page.None) TickRound(dt);
        if(page==Page.Play) FollowView(dt);
        else {
            cam.transform.SetPositionAndRotation(new Vector3(0,12,-22),Quaternion.Euler(30,9,0));
            cam.fieldOfView=58;
        }
        field.Flush();
        bool active=Playing && !debugPanel;
        Cursor.lockState=active?CursorLockMode.Locked:CursorLockMode.None;
        ui.Begin();
        if(page==Page.Play && overlay==Page.None) DrawHUD();
        Menus();
        ui.End();
    }
    void OnDestroy() {controls.gyro.Dispose();if(chart) Destroy(chart);audioBank?.Dispose();court?.Dispose();Cursor.lockState=CursorLockMode.None;}
    void OnGUI() {
        GUI.Label(new Rect(10,10,150,32),$"{fps:F0} fps   F3");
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

