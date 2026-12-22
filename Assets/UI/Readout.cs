using UnityEngine;
using UnityEngine.UI;
using System.Collections.Generic;

public class Readout {
    readonly Canvas root;
    // Body text is Noto Sans KR Bold, display lettering Noto Sans KR Black (Resources/Fonts, OFL).
    readonly Font font,display;
    readonly FontStyle bodyStyle;
    readonly Dictionary<Text,InkText> inks=new();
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
    readonly Group<Image> art=new();
    readonly Dictionary<string,UISkin.Entry> skin=new();
    readonly Dictionary<long,Material> swaps=new();
    Shader swapShader;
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
        font=Resources.Load<Font>("Fonts/NotoSansKR-Bold");
        bodyStyle=font?FontStyle.Normal:FontStyle.Bold;
        if(!font) font=Font.CreateDynamicFontFromOSFont(new[]{"Malgun Gothic","Arial"},32);
        if(!font) font=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        display=Resources.Load<Font>("Fonts/NotoSansKR-Black");
        if(!display) display=font;
        var set=Resources.Load<UISkin>("UISkin");
        if(set) foreach(var e in set.entries) if(e.sprite && !string.IsNullOrEmpty(e.key)) skin[e.key]=e;
        swapShader=Resources.Load<Shader>("UITeamSwap");
        if(swapShader && !swapShader.isSupported) swapShader=null;
    }
    // Multiplies the alpha of everything drawn while it is below 1, for fades.
    public float fade=1;
    // Screen edges in layout units: outside 0..1280 on an ultrawide screen, outside 0..720 on 4:3.
    public float Left {get;private set;}
    public float Right {get;private set;}=1280;
    public float Top {get;private set;}
    public float Bottom {get;private set;}=720;
    public void Begin() {
        used=0;fade=1;
        var size=((RectTransform)root.transform).rect.size;
        float w=Mathf.Max(1280,size.x)*.5f,h=Mathf.Max(720,size.y)*.5f;
        Left=640-w;Right=640+w;Top=360-h;Bottom=360+h;
    }
    public void End() {
        if(fitted.Count>0) fitted.RemoveWhere(unfit??=Unfit);
        fitNow.Clear();
        words.Finish();shapes.Finish();pictures.Finish();art.Finish();
    }
    public bool Has(string key)=>skin.ContainsKey(key);
    public Sprite Face(string key)=>skin.TryGetValue(key,out var e)?e.sprite:null;
    // Fitting is undone at the end of the frame, not in Label: flipping it twice a frame would rebuild the text every frame.
    readonly HashSet<Text> fitted=new(),fitNow=new();
    System.Predicate<Text> unfit;
    public void Fit(Text t,int min) {
        t.horizontalOverflow=HorizontalWrapMode.Wrap;t.verticalOverflow=VerticalWrapMode.Truncate;
        t.resizeTextForBestFit=true;t.resizeTextMinSize=min;t.resizeTextMaxSize=t.fontSize;
        fitted.Add(t);fitNow.Add(t);
    }
    bool Unfit(Text t) {
        if(fitNow.Contains(t)) return false;
        t.resizeTextForBestFit=false;t.horizontalOverflow=HorizontalWrapMode.Overflow;t.verticalOverflow=VerticalWrapMode.Overflow;
        return true;
    }
    readonly TextGenerator measure=new();
    // Width a Label of this size would take, for fitting art around text before the text is drawn.
    public float Measure(string msg,int size,bool title=false) {
        var s=new TextGenerationSettings{font=title?display:font,fontSize=size,fontStyle=title?FontStyle.Normal:bodyStyle,scaleFactor=1,lineSpacing=1,richText=false,
            textAnchor=TextAnchor.MiddleLeft,horizontalOverflow=HorizontalWrapMode.Overflow,verticalOverflow=VerticalWrapMode.Overflow,
            generationExtents=new Vector2(4000,400),pivot=new Vector2(.5f,.5f),color=Color.white,updateBounds=true};
        return measure.GetPreferredWidth(msg??"",s);
    }
    // Width that keeps the sprite's proportions at the given height.
    public float Wide(string key,float h) {
        if(!skin.TryGetValue(key,out var e)) return h;
        var r=e.sprite.rect;var o=e.outset;
        return h*(r.width-o.x-o.z)/Mathf.Max(1,r.height-o.y-o.w);
    }
    // Draws a mapped sprite. Returns null when the key is not in UISkin.json so callers keep their plain shapes.
    // a and b replace the lime and pink in sprites marked as team art.
    // The rect is the body of the art; glow and margin listed as the entry's outset spill outside it.
    public Image Art(string key,float x,float y,float w,float h,Color? tint=null,Color? a=null,Color? b=null) {
        if(!skin.TryGetValue(key,out var e)) return null;
        var r=e.sprite.rect;var o=e.outset;var edge=e.sprite.border;
        bool sliced=edge!=Vector4.zero;
        float sx,sy;
        if(sliced) sx=sy=1/(e.scale>0?e.scale:(r.height-o.y-o.w)/Mathf.Max(1,h));
        else {sx=w/Mathf.Max(1,r.width-o.x-o.z);sy=h/Mathf.Max(1,r.height-o.y-o.w);}
        x-=o.x*sx;w+=(o.x+o.z)*sx;y-=o.w*sy;h+=(o.y+o.w)*sy;
        var g=Item(art,x,y,w,h,tint??Color.white);
        g.sprite=e.sprite;g.preserveAspect=false;
        if(sliced) {
            g.type=Image.Type.Sliced;g.fillCenter=true;
            g.pixelsPerUnitMultiplier=Mathf.Max(1/sx,(edge.x+edge.z)/Mathf.Max(1,w)*1.01f,(edge.y+edge.w)/Mathf.Max(1,h)*1.01f);
        } else {g.type=Image.Type.Simple;g.pixelsPerUnitMultiplier=1;}
        g.material=e.team && (a.HasValue || b.HasValue)?Swap(a??new Color(.82f,1,.28f),b??new Color(1,.12f,.55f)):null;
        return g;
    }
    // Same sprite revealed by fill amount, for gauges. A straight fill runs across the body only, not the outset.
    public Image Gauge(string key,float x,float y,float w,float h,float amount,Image.FillMethod method,Color? tint=null,Color? a=null,Color? b=null,int origin=0) {
        var g=Art(key,x,y,w,h,tint,a,b);
        if(!g) return null;
        var r=g.sprite.rect;var o=skin[key].outset;
        amount=Mathf.Clamp01(amount);
        if(method==Image.FillMethod.Horizontal) {float lead=origin==0?o.x:o.z;amount=(lead+amount*(r.width-o.x-o.z))/r.width;}
        else if(method==Image.FillMethod.Vertical) {float lead=origin==0?o.y:o.w;amount=(lead+amount*(r.height-o.y-o.w))/r.height;}
        g.type=Image.Type.Filled;g.fillMethod=method;g.fillOrigin=origin;g.fillClockwise=true;
        g.fillAmount=amount;
        return g;
    }
    Material Swap(Color a,Color b) {
        if(!swapShader) return null;
        Color32 p=a,q=b;
        long id=(long)p.r<<40|(long)p.g<<32|(long)p.b<<24|(long)q.r<<16|(long)q.g<<8|q.b;
        if(swaps.TryGetValue(id,out var m)) return m;
        m=new Material(swapShader){hideFlags=HideFlags.DontSave};
        m.SetColor("_SwapA",p);m.SetColor("_SwapB",q);
        swaps[id]=m;
        return m;
    }
    T Item<T>(Group<T> group,float x,float y,float w,float h,Color c,float tilt=0) where T:Graphic {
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
        var turn=tilt==0?Quaternion.identity:Quaternion.Euler(0,0,tilt);
        if(r.localRotation!=turn) r.localRotation=turn;
        if(r.localScale!=Vector3.one) r.localScale=Vector3.one;
        c.a*=fade;
        r.sizeDelta=new Vector2(Mathf.Max(0,w),h);
        r.anchoredPosition=new Vector2(x+w*.5f-640,360-y-h*.5f);
        g.color=c;
        return g;
    }
    public Text Label(float x,float y,float w,float h,string msg,int size,Color c,TextAnchor align=TextAnchor.MiddleCenter,bool stamp=false)=>
        Write(x,y,w,h,msg,size,c,align,stamp?heavy:font,stamp?FontStyle.Normal:bodyStyle,0,false);
    Text Write(float x,float y,float w,float h,string msg,int size,Color c,TextAnchor align,Font face,FontStyle style,float tilt,bool inked) {
        var txt=Item(words,x,y,w,h,c,tilt);
        txt.font=face;txt.fontStyle=style;txt.fontSize=size;txt.lineSpacing=1;txt.alignment=align;
        if(!fitted.Contains(txt)) {
            txt.resizeTextForBestFit=false;
            txt.horizontalOverflow=HorizontalWrapMode.Overflow;txt.verticalOverflow=VerticalWrapMode.Overflow;
        }
        txt.supportRichText=false;
        if(!inked && inks.TryGetValue(txt,out var plain) && plain.enabled) plain.enabled=false;
        txt.text=msg;
        return txt;
    }
    public RawImage Picture(float x,float y,float w,float h,Texture tex) {
        var g=Item(pictures,x,y,w,h,Color.white);g.texture=tex;g.uvRect=new Rect(0,0,1,1);return g;
    }
    public Image Rect(float x,float y,float w,float h,Color c,float tilt=0) {
        var g=Item(shapes,x,y,w,h,c,tilt);
        g.sprite=null;g.type=Image.Type.Simple;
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
    // Flat boxes take the sheets' look when the art is mapped: an outlined, shadowed panel for blocks,
    // an outlined strip for bars 10–33 tall. The box colour tints the white art.
    public Image Box(float x,float y,float w,float h,Color c) {
        if(w>=56 && h>=34 && skin.ContainsKey("box")) return Art("box",x,y,w,h,c);
        if(h>=10 && h<34 && w>=h*3 && skin.ContainsKey("bar_box")) return Art("bar_box",x,y,w,h,c);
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
    public Text Stamp(float x,float y,float w,float h,string msg,int size,Color tint,float tilt=0,float outline=0) {
        if(!heavy) heavy=Font.CreateDynamicFontFromOSFont(new[]{"Impact","Segoe UI Black","Arial Black"},100);
        var t=Write(x,y,w,h,msg,size,tint,TextAnchor.MiddleCenter,heavy,FontStyle.Normal,tilt,outline>0);
        if(outline>0) Ink(t,outline,new Vector2(0,-outline*1.4f),.1f);
        return t;
    }
    // Display lettering: Noto Sans KR Black with a black outline, a hard drop shadow and a slant.
    public Text Title(float x,float y,float w,float h,string msg,int size,Color fill,TextAnchor align=TextAnchor.MiddleCenter,float outline=3,float tilt=0,float slant=.14f) {
        var t=Write(x,y,w,h,msg,size,fill,align,display,FontStyle.Normal,tilt,outline>0);
        if(outline>0) Ink(t,outline,new Vector2(0,-Mathf.Max(2,outline*1.3f)),slant);
        return t;
    }
    public InkText Ink(Text t,float outline,Vector2 shadow,float slant=.14f,float shade=.22f) {
        if(!inks.TryGetValue(t,out var ink)) {ink=t.gameObject.AddComponent<InkText>();inks[t]=ink;}
        if(!ink.enabled) ink.enabled=true;
        if(ink.outline==outline && ink.shadow==shadow && ink.slant==slant && ink.shade==shade) return ink;
        ink.outline=outline;ink.shadow=shadow;ink.slant=slant;ink.shade=shade;
        t.SetVerticesDirty();
        return ink;
    }
}
