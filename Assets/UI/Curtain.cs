using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

public sealed class Curtain {
    readonly CanvasGroup group;
    readonly Image spinner;
    readonly Text label;
    readonly System.Func<string> caption;
    float progress;
    System.Action next;
    public static bool Back => Keyboard.current?.escapeKey.wasPressedThisFrame == true ||
        Gamepad.current?.buttonEast.wasPressedThisFrame == true;
    public bool Busy => progress > 0 || next != null;

    public Curtain(Transform parent,Font font,System.Func<string> caption) {
        this.caption=caption;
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
        label=new GameObject("Loading text",typeof(Text)).GetComponent<Text>();
        label.transform.SetParent(bg.transform,false);
        label.rectTransform.sizeDelta=new Vector2(450,100);
        label.font=font;
        label.fontSize=27;
        label.fontStyle=FontStyle.BoldAndItalic;
        label.color=new Color32(209,255,72,255);
        label.alignment=TextAnchor.MiddleCenter;
        var skin=Resources.Load<UISkin>("UISkin");
        if(skin) foreach(var e in skin.entries) if(e.key=="ink_wave" && e.sprite) {
            var wave=new GameObject("Wave",typeof(Image)).GetComponent<Image>();
            wave.transform.SetParent(bg.transform,false);
            wave.sprite=e.sprite;wave.raycastTarget=false;wave.color=new Color(0,0,0,.55f);
            var r=wave.rectTransform;
            r.anchorMin=new Vector2(0,0);r.anchorMax=new Vector2(1,0);r.pivot=new Vector2(.5f,0);
            r.sizeDelta=new Vector2(0,Screen.height*.22f);r.anchoredPosition=Vector2.zero;
        }
        if(skin) foreach(var e in skin.entries) if(e.key=="spinner" && e.sprite) {
            spinner=new GameObject("Spinner",typeof(Image)).GetComponent<Image>();
            spinner.transform.SetParent(bg.transform,false);
            spinner.sprite=e.sprite;spinner.preserveAspect=true;spinner.raycastTarget=false;
            spinner.rectTransform.sizeDelta=new Vector2(88,88);
            spinner.rectTransform.anchoredPosition=new Vector2(0,-96);
        }
    }
    public void Go(System.Action action) {
        label.text=caption();
        next=action;progress=.01f;
    }
    public void Tick() {
        if(!Busy) return;
        progress=Mathf.MoveTowards(progress,next!=null?1:0,Time.unscaledDeltaTime*6);
        group.alpha=progress;
        if(spinner) spinner.rectTransform.localRotation=Quaternion.Euler(0,0,-Time.unscaledTime*300);
        if(progress==1 && next!=null) {
            var callback=next;
            next=null;
            callback();
        }
    }
}
