using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

public class Readout {
    readonly Canvas root;
    readonly Font font;
    readonly List<Graphic> pool=new();
    int used;
    public Readout(Transform parent) {
        var go=new GameObject("Scoreboard",typeof(Canvas),typeof(CanvasScaler));
        go.transform.SetParent(parent,false);
        root=go.GetComponent<Canvas>();
        root.renderMode=RenderMode.ScreenSpaceOverlay;
        var s=go.GetComponent<CanvasScaler>();
        s.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;
        s.referenceResolution=new Vector2(1280,720);
        s.matchWidthOrHeight=.5f;
        font=Font.CreateDynamicFontFromOSFont(new[]{"Malgun Gothic","Arial"},32);
        if(!font) font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
    }
    public void Begin()=>used=0;
    public void End() {for(int i=used;i<pool.Count;i++) if(pool[i].enabled) pool[i].enabled=false;}
    T Item<T>(float x,float y,float w,float h,Color c) where T:Graphic {
        T g=used<pool.Count?pool[used] as T:null;
        if(!g) {
            if(used<pool.Count) {Object.Destroy(pool[used].gameObject);pool.RemoveAt(used);}
            g=new GameObject(typeof(T).Name,typeof(RectTransform),typeof(T)).GetComponent<T>();
            g.transform.SetParent(root.transform,false);
            g.transform.SetSiblingIndex(used);
            g.raycastTarget=false;
            pool.Insert(used,g);
        }
        used++;
        g.enabled=true;
        var r=g.rectTransform;
        r.anchorMin=r.anchorMax=r.pivot=new Vector2(.5f,.5f);
        r.sizeDelta=new Vector2(w,h);
        r.anchoredPosition=new Vector2(x+w*.5f-640,360-y-h*.5f);
        g.color=c;
        return g;
    }
    public Text Label(float x,float y,float w,float h,string msg,int size,Color c,TextAnchor align=TextAnchor.MiddleCenter) {
        var txt=Item<Text>(x,y,w,h,c);
        txt.lineSpacing=1;txt.font=font;txt.fontStyle=FontStyle.Bold;txt.fontSize=size;
        txt.alignment=align;txt.horizontalOverflow=HorizontalWrapMode.Overflow;
        txt.verticalOverflow=VerticalWrapMode.Overflow;txt.supportRichText=false;
        txt.text=msg;
        return txt;
    }
    public RawImage Picture(float x,float y,float w,float h,Texture tex) {
        var g=Item<RawImage>(x,y,w,h,Color.white);g.texture=tex;return g;
    }
    public Image Box(float x,float y,float w,float h,Color c)=>Item<Image>(x,y,w,h,c);
}
