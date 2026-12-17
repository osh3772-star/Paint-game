using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

public sealed class Curtain {
    readonly CanvasGroup group;
    float progress;
    System.Action next;
    public static bool Back => Keyboard.current?.escapeKey.wasPressedThisFrame == true ||
        Gamepad.current?.buttonEast.wasPressedThisFrame == true;
    public bool Busy => progress > 0 || next != null;

    public Curtain(Transform parent) {
        var root=new GameObject("Loading",typeof(Canvas),typeof(CanvasGroup),typeof(CanvasScaler));
        root.transform.SetParent(parent,false);
        var c=root.GetComponent<Canvas>();
        c.renderMode=RenderMode.ScreenSpaceOverlay;
        c.sortingOrder=100;
        group=root.GetComponent<CanvasGroup>();
        group.alpha=0;
        var bg=new GameObject("Backdrop",typeof(Image)).GetComponent<Image>();
        bg.transform.SetParent(root.transform,false);
        bg.rectTransform.anchorMin=Vector2.zero;
        bg.rectTransform.anchorMax=Vector2.one;
        bg.rectTransform.sizeDelta=Vector2.zero;
        bg.color=new Color32(24,37,59,255);
        var label=new GameObject("Loading text",typeof(Text)).GetComponent<Text>();
        label.transform.SetParent(bg.transform,false);
        label.rectTransform.sizeDelta=new Vector2(450,100);
        label.font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        label.fontSize=27;
        label.fontStyle=FontStyle.BoldAndItalic;
        label.color=new Color32(209,255,72,255);
        label.alignment=TextAnchor.MiddleCenter;
        label.text="SPLATOON   4   +   RAIDERS      /      LOADING";
    }
    public void Go(System.Action action) {next=action;progress=.01f;}
    public void Tick() {
        if(!Busy) return;
        progress=Mathf.MoveTowards(progress,next!=null?1:0,Time.unscaledDeltaTime*6);
        group.alpha=progress;
        if(progress==1 && next!=null) {
            var callback=next;
            next=null;
            callback();
        }
    }
}
