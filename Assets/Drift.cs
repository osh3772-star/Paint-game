using UnityEngine;
using UnityEngine.InputSystem;

public partial class Drift : MonoBehaviour {
    bool debugPanel, infinite, invulnerable;
    float fps;
    Transform pilot;
    System.Action wipe;
    void Update() {
        fps=Mathf.Lerp(fps,1/Mathf.Max(.001f,Time.unscaledDeltaTime),.08f);
        if(Keyboard.current?.f3Key.wasPressedThisFrame==true) debugPanel=!debugPanel;
    }
    void OnGUI() {
        GUI.Label(new Rect(10,10,150,32),$"{fps:F0} fps   F3");
        if (!debugPanel) return;
        GUILayout.BeginArea(new Rect(10,50,200,260),"Workshop",GUI.skin.window);
        infinite=GUILayout.Toggle(infinite,"Infinite pigment");
        invulnerable=GUILayout.Toggle(invulnerable,"Invulnerable");
        if(GUILayout.Button("Center") && pilot) pilot.position=Vector3.up*5;
        if(GUILayout.Button("Clear")) wipe?.Invoke();
        Time.timeScale=GUILayout.HorizontalSlider(Time.timeScale,0,3);
        if(GUILayout.Button("Pause / resume")) Time.timeScale=Time.timeScale==0?1:0;
        GUILayout.EndArea();
    }
}
