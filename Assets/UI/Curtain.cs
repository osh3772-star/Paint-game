using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Full-screen loading cover. With the UI skin it is laid out like the sheets: charcoal ground, halftone,
// a lime splat with the title tape slapped over it, LOADING on a dark tape, a spinning ring and an ink wave.
public sealed class Curtain {
    readonly CanvasGroup group;
    readonly RectTransform spinner,tag;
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
        var scaler=root.GetComponent<CanvasScaler>();
        scaler.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution=new Vector2(1280,720);
        scaler.screenMatchMode=CanvasScaler.ScreenMatchMode.Expand;
        group=root.GetComponent<CanvasGroup>();
        group.alpha=0;
        var bg=new GameObject("Backdrop",typeof(Image)).GetComponent<Image>();
        bg.transform.SetParent(root.transform,false);
        bg.rectTransform.anchorMin=Vector2.zero;
        bg.rectTransform.anchorMax=Vector2.one;
        bg.rectTransform.sizeDelta=new Vector2(400,400);
        var skin=Resources.Load<UISkin>("UISkin");
        Sprite Find(string key) {
            if(skin) foreach(var e in skin.entries) if(e.key==key) return e.sprite;
            return null;
        }
        var display=Resources.Load<Font>("Fonts/NotoSansKR-Black");
        if(!Find("tape_lime") || !Find("tape_dark") || !display) {
            bg.color=new Color32(24,37,59,255);
            var plain=Words(bg.transform,Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"),"SPLATOON   4   +   RAIDERS      /      LOADING",27,new Color32(212,239,1,255),0,0,450,100,0);
            plain.fontStyle=FontStyle.BoldAndItalic;
            return;
        }
        bg.color=new Color32(14,14,17,255);
        // Layout in 1280x720 units, (x,y) is the top-left corner.
        Image Art(string key,float x,float y,float w,float h,Color tint,float tilt=0) {
            var s=Find(key);
            if(!s) return null;
            var g=new GameObject(key,typeof(Image)).GetComponent<Image>();
            g.transform.SetParent(bg.transform,false);
            g.sprite=s;g.color=tint;g.raycastTarget=false;g.preserveAspect=false;
            Place(g.rectTransform,x,y,w,h,tilt);
            return g;
        }
        float Wide(string key,float h) {var s=Find(key);return s?h*s.rect.width/s.rect.height:h;}
        Art("halftone",820,-140,600,600,new Color(1,1,1,.07f));
        Art("halftone",-200,380,460,460,new Color(1,1,1,.04f));
        // A broad lime ink wave sweeps across the lower third behind the black one, so the screen is a composition, not a corner.
        Art("wave_white",-80,430,1460,250,new Color(.83f,.94f,0,.2f),-5);
        Art("ink_wave",-40,560,1360,200,new Color(0,0,0,.6f));
        Art("splat_team",48,368,Wide("splat_team",200),200,new Color32(212,239,1,255));
        Art("tape_lime",98,454,460,74,new Color(.04f,.04f,.06f,1),3);
        Art("tape_lime",90,446,460,74,Color.white,3);
        Words(bg.transform,display,"SPLATOON  4  +  RAIDERS",28,new Color32(13,13,16,255),320-640,360-483,400,70,3.5f);
        Art("tape_dark",86,538,520,96,new Color(.04f,.04f,.06f,1),3);
        var dark=Art("tape_dark",78,530,520,96,Color.white,3);
        var title=Words(bg.transform,display,"LOADING",54,new Color32(242,242,240,255),338-640,360-578,440,90,3.5f);
        var ink=title.gameObject.AddComponent<InkText>();
        ink.outline=4;ink.shadow=new Vector2(0,-6);ink.slant=.18f;
        tag=dark?dark.rectTransform:null;
        var ring=Art("spinner",1084,540,120,120,Color.white);
        spinner=ring?ring.rectTransform:null;
    }
    static void Place(RectTransform r,float x,float y,float w,float h,float tilt) {
        r.sizeDelta=new Vector2(w,h);
        r.anchoredPosition=new Vector2(x+w*.5f-640,360-y-h*.5f);
        r.localRotation=Quaternion.Euler(0,0,tilt);
    }
    static Text Words(Transform parent,Font font,string msg,int size,Color color,float cx,float cy,float w,float h,float tilt) {
        var t=new GameObject("Words",typeof(Text)).GetComponent<Text>();
        t.transform.SetParent(parent,false);
        t.font=font;t.fontSize=size;t.color=color;t.alignment=TextAnchor.MiddleCenter;
        t.horizontalOverflow=HorizontalWrapMode.Overflow;t.verticalOverflow=VerticalWrapMode.Overflow;
        t.raycastTarget=false;t.text=msg;
        t.rectTransform.sizeDelta=new Vector2(w,h);
        t.rectTransform.anchoredPosition=new Vector2(cx,cy);
        t.rectTransform.localRotation=Quaternion.Euler(0,0,tilt);
        return t;
    }
    public void Go(System.Action action) {next=action;progress=.01f;}
    // Screenshot review only: keeps the curtain fully shown instead of running its action straight away.
    public bool hold;
    public void Tick() {
        if(!Busy) return;
        progress=Mathf.MoveTowards(progress,next!=null?1:0,Time.unscaledDeltaTime*6);
        group.alpha=progress;
        if(spinner) spinner.localRotation=Quaternion.Euler(0,0,-Time.unscaledTime*300);
        if(tag) {float s=1+.03f*Mathf.Sin(Time.unscaledTime*6);tag.localScale=new Vector3(s,s,1);}
        if(progress==1 && next!=null && !hold) {
            var callback=next;
            next=null;
            callback();
        }
    }
}
