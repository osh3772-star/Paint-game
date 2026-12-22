using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;

// Full-screen loading cover: a wave of ink that floods up over the screen, holds the loading card, and washes off the top.
public sealed class Curtain {
    readonly CanvasGroup group;
    readonly RectTransform spinner,tag,flood;
    public bool calm;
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
        bg.color=Color.clear;
        flood=new GameObject("Flood",typeof(RectTransform)).GetComponent<RectTransform>();
        flood.SetParent(root.transform,false);
        // Layout in 1280x720 units, (x,y) is the top-left corner.
        Image Art(string key,float x,float y,float w,float h,Color tint,float tilt=0) {
            var s=Find(key);
            if(key!=null && !s) return null;
            var g=new GameObject(key??"Fill",typeof(Image)).GetComponent<Image>();
            g.transform.SetParent(flood,false);
            g.sprite=s;g.color=tint;g.raycastTarget=false;g.preserveAspect=false;
            Place(g.rectTransform,x,y,w,h,tilt);
            return g;
        }
        float Wide(string key,float h) {var s=Find(key);return s?h*s.rect.width/s.rect.height:h;}
        Color lime=new Color32(212,239,1,255),dark=new Color32(16,16,20,255),deep=new Color32(27,27,33,255);
        void Sheet(Color ink,float lead,float shift) {
            const float reach=1000;
            for(int i=-1;i<=1;i++) {
                Art("wave_crest",640-800+i*1600+shift,-reach-lead-198,1601,200,ink);
                Art("wave_crest",640-800+i*1600-shift,720+reach+lead-2,1601,200,ink).rectTransform.localRotation=Quaternion.Euler(0,0,180);
            }
            Art(null,-1800,-reach-lead,4880,720+2*(reach+lead),ink);
        }
        bool crest=Find("wave_crest");
        if(crest) {Sheet(lime,110,300);Sheet(dark,0,0);} else Art(null,-1800,-1000,4880,2720,dark);
        Art("halftone",760,-220,760,760,new Color(1,1,1,.06f));
        for(int i=-1;i<=1;i++) Art("wave_crest",-160+i*1600,500,1601,200,deep);
        Art(null,-1800,698,4880,1000,deep);
        for(int i=-1;i<=1;i++) Art("wave_crest",-820+i*1600,610,1601,150,lime);
        Art(null,-1800,758,4880,1000,lime);
        string big=Find("splat_big")?"splat_big":"splat_team";
        Art(big,640-Wide(big,470)/2,92,Wide(big,470),470,lime);
        Art("tape_lime",418+6,214+8,444,66,new Color(.04f,.04f,.06f,1),3);
        Art("tape_dark",418,214,444,66,Color.white,3);
        Words(flood,display,"SPLATOON  4  +  RAIDERS",26,new Color32(242,242,240,255),0,360-246,400,70,3.5f);
        Art("tape_dark",352+7,292+10,576,118,new Color(.04f,.04f,.06f,1),3);
        var strip=Art("tape_dark",352,292,576,118,Color.white,3);
        var title=Words(flood,display,"LOADING",70,lime,0,360-351,500,110,3.5f);
        var ink=title.gameObject.AddComponent<InkText>();
        ink.outline=5;ink.shadow=new Vector2(0,-7);ink.slant=.18f;
        tag=strip?strip.rectTransform:null;
        var ring=Art("spinner",590,436,100,100,Color.white);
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
        if(flood) {
            group.alpha=calm?progress:progress>0?1:0;
            float tall=((RectTransform)group.transform).rect.height*.5f+1360+110+200;
            float gone=1-progress;
            flood.anchoredPosition=calm?Vector2.zero:new Vector2(0,tall*(next!=null?-gone*gone:gone*gone));
        } else group.alpha=progress;
        if(spinner) spinner.localRotation=Quaternion.Euler(0,0,-Time.unscaledTime*300);
        if(tag) {float s=1+.03f*Mathf.Sin(Time.unscaledTime*6);tag.localScale=new Vector3(s,s,1);}
        if(progress==1 && next!=null && !hold) {
            var callback=next;
            next=null;
            callback();
        }
    }
}
