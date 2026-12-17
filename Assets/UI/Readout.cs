using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

public class Readout {
    readonly Canvas root;
    readonly Font font;
    sealed class Group<T> where T:Graphic {
        public readonly List<T> elements=new();
        public int cursor;
        public void Finish() {
            for(int i=cursor;i<elements.Count;i++) if(elements[i].enabled) elements[i].enabled=false;
            cursor=0;
        }
    }
    readonly Group<Text> words=new();
    readonly Group<Image> shapes=new();
    readonly Group<RawImage> pictures=new();
    int used;
    public Readout(Transform parent) {
        var go=new GameObject("Scoreboard",typeof(Canvas),typeof(CanvasScaler));
        go.transform.SetParent(parent,false);
        root=go.GetComponent<Canvas>();
        root.renderMode=RenderMode.ScreenSpaceOverlay;
        var s=go.GetComponent<CanvasScaler>();
        s.uiScaleMode=CanvasScaler.ScaleMode.ScaleWithScreenSize;
        s.referenceResolution=new Vector2(1280,720);
        s.screenMatchMode=CanvasScaler.ScreenMatchMode.Expand;
        font=Font.CreateDynamicFontFromOSFont(new[]{"Malgun Gothic","Arial"},32);
        if(!font) font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
    }
    public void Begin()=>used=0;
    public void End() {words.Finish();shapes.Finish();pictures.Finish();}
    T Item<T>(Group<T> group,float x,float y,float w,float h,Color c) where T:Graphic {
        if(group.cursor==group.elements.Count) {
            var graphic=new GameObject(typeof(T).Name,typeof(RectTransform),typeof(T)).GetComponent<T>();
            graphic.transform.SetParent(root.transform,false);
            graphic.raycastTarget=false;
            group.elements.Add(graphic);
        }
        var g=group.elements[group.cursor++];
        if(g.transform.GetSiblingIndex()!=used) g.transform.SetSiblingIndex(used);
        used++;
        g.enabled=true;
        var r=g.rectTransform;
        r.localRotation=Quaternion.identity;
        r.sizeDelta=new Vector2(Mathf.Max(0,w),h);
        r.anchoredPosition=new Vector2(x+w*.5f-640,360-y-h*.5f);
        g.color=c;
        return g;
    }
    public Text Label(float x,float y,float w,float h,string msg,int size,Color c,TextAnchor align=TextAnchor.MiddleCenter,bool stamp=false) {
        var txt=Item(words,x,y,w,h,c);
        txt.resizeTextForBestFit=false;txt.lineSpacing=1;txt.font=stamp?heavy:font;txt.fontStyle=stamp?FontStyle.Normal:FontStyle.Bold;txt.fontSize=size;
        txt.alignment=align;txt.horizontalOverflow=HorizontalWrapMode.Overflow;
        txt.verticalOverflow=VerticalWrapMode.Overflow;txt.supportRichText=false;
        txt.text=msg;
        return txt;
    }
    public RawImage Picture(float x,float y,float w,float h,Texture tex) {
        var g=Item(pictures,x,y,w,h,Color.white);g.texture=tex;g.uvRect=new Rect(0,0,1,1);return g;
    }
    public Image Rect(float x,float y,float w,float h,Color c,float tilt=0) {
        var g=Item(shapes,x,y,w,h,c);
        g.sprite=null;g.type=Image.Type.Simple;
        if(tilt!=0) g.rectTransform.localRotation=Quaternion.Euler(0,0,tilt);
        return g;
    }
    static Sprite rounded,disc;
    static Font heavy;
    static Sprite Rounded(bool circle) {
        var sprite=circle?disc:rounded;
        if(sprite) return sprite;
        const int n=80;
        var tex=new Texture2D(n,n,TextureFormat.RGBA32,false);
        tex.wrapMode=TextureWrapMode.Clamp;tex.filterMode=FilterMode.Bilinear;
        var pixels=new Color32[n*n];
        for(int i=0;i<pixels.Length;i++) {
            float dx=Mathf.Abs(i%n-39.5f),dy=Mathf.Abs(i/n-39.5f);
            float r=circle?39:18;
            var v=new Vector2(Mathf.Max(0,dx-39+r),Mathf.Max(0,dy-39+r));
            pixels[i]=new Color(1,1,1,Mathf.Clamp01(r-v.magnitude+.45f));
        }
        tex.SetPixels32(pixels);tex.Apply(false,true);
        sprite=Sprite.Create(tex,new Rect(0,0,n,n),Vector2.one*.5f,100,0,SpriteMeshType.FullRect,new Vector4(20,20,20,20));
        if(circle) disc=sprite;else rounded=sprite;
        return sprite;
    }
    public Image Box(float x,float y,float w,float h,Color c) {
        var g=Item(shapes,x,y,w,h,c);
        bool curved=w>=30 && h>=28;
        g.sprite=curved?Rounded(false):null;
        g.type=curved?Image.Type.Sliced:Image.Type.Simple;
        g.pixelsPerUnitMultiplier=h>100?1.04f:1.95f;
        return g;
    }
    public Image Circle(float cx,float cy,float radius,Color color) {
        var g=Item(shapes,cx-radius,cy-radius,radius*2,radius*2,color);
        g.sprite=Rounded(true);g.type=Image.Type.Simple;
        return g;
    }
    public Text Stamp(float x,float y,float w,float h,string msg,int size,Color tint,float tilt=0) {
        if(!heavy) heavy=Font.CreateDynamicFontFromOSFont(new[]{"Impact","Segoe UI Black","Arial Black"},100);
        var t=Label(x,y,w,h,msg,size,tint,TextAnchor.MiddleCenter,true);
        t.rectTransform.localRotation=Quaternion.Euler(0,0,tilt);
        return t;
    }
}
