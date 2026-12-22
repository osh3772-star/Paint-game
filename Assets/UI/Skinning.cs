using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;
using static UnityEngine.TextAnchor;

// Drawing helpers for the generated UI art in Assets/Art/UI. Every helper returns false when
// its art is not mapped in UISkin.json, and the caller then draws the original flat shapes.
public partial class Drift {
    string TapeKey(Color tint)=>tint==Lagoon?"tape_cyan":tint==Orchid?"tape_pink":tint==Amber?"tape_dark":"tape_lime";
    // A strip of tape sized to the heading, with the heading written along it.
    // The tapes rise to the right by about a fifth of their height, so the text is turned to follow.
    bool Tape(float x,float y,float h,string text,int size,Color tint,float max=1100) {
        string key=TapeKey(tint);
        if(!ui.Has(key)) return false;
        size=Mathf.Min(size,Mathf.RoundToInt(h*.45f));
        // The torn ends and their ink splats take about 13% of the strip at each side.
        float tw=ui.Measure(text,size,true),w=Mathf.Min(max,Mathf.Max(tw+1.24f*h,tw/.74f)),pad=Mathf.Max(0,(w-tw)/2);
        var shade=ui.Art(key,x+6,y+8,w,h,Shade);
        var strip=ui.Art(key,x,y,w,h);
        var label=ui.Title(x+pad,y,w-2*pad,h,text,size,key=="tape_dark"?tint:Ink,MiddleCenter,key=="tape_dark"?2:0);
        label.rectTransform.localRotation=Quaternion.Euler(0,0,TapeTilt(w,h));
        // Slapped on: lands oversized and settles with a small overshoot.
        if(PageAge<.4f) {float s=Mathf.LerpUnclamped(1.3f,1,OutBack(PageAge/.32f));Scale(new Vector3(s,s,1),shade,strip,label);}
        return true;
    }
    // Gamepad prompts as button icons. False without a pad or art, so callers keep their text line.
    bool PadHints(float x,float y,float h,int size,Color color,string[] icons=null,string[] words=null) {
        icons??=new[]{"prompt_dpad","prompt_a","prompt_b"};
        words??=new[]{L("이동","Move"),L("선택","Select"),L("뒤로","Back")};
        if(Gamepad.current==null) return false;
        foreach(var icon in icons) if(!ui.Has(icon)) return false;
        for(int i=0;i<icons.Length;i++) {
            float w=ui.Wide(icons[i],h);
            ui.Art(icons[i],x,y,w,h);
            x+=w+7;
            float tw=ui.Measure(words[i],size);
            ui.Label(x,y,tw+4,h,words[i],size,color,MiddleLeft);
            x+=tw+24;
        }
        return true;
    }
    // Thin meter: the empty track, and the fill stretched to the ratio inside its well. A team color replaces the lime.
    // The well of bar_track sits 20, 20, 19 and 21 px inside its 464×82 body (left, top, right, bottom).
    bool Bar(float x,float y,float w,float h,float ratio,Color? team=null) {
        if(!ui.Has("bar_track") || !ui.Has("bar_fill")) return false;
        ui.Art("bar_track",x,y,w,h);
        ratio=Mathf.Clamp01(ratio);
        if(ratio<=0) return true;
        float k=h/82f,tall=h-41*k,span=w-39*k;
        ui.Art("bar_fill",x+20*k,y+20*k,Mathf.Max(tall*.75f,span*ratio),tall,null,team);
        return true;
    }
    // Expedition rescues as life rings: lit for each one left, dark for each used.
    bool Rings(float x,float y,float h) {
        if(!ui.Has("ring") || !ui.Has("ring_down")) return false;
        string caption=L("구조","Rescue");
        ui.Label(x,y,90,h,caption,17,Soft,MiddleLeft);
        x+=ui.Measure(caption,17)+10;
        int total=Mathf.Min(seaCfg.rescues,4);
        for(int i=0;i<total;i++) {
            var ring=ui.Art(i<rescuesLeft?"ring":"ring_down",x,y+3,h-6,h-6);
            // The ring just used spins down into place.
            if(i==rescuesLeft && Now-ringAt<.5f && ring) {
                float t=OutCubic((Now-ringAt)/.45f),s=Mathf.Lerp(1.6f,1,t);
                Scale(new Vector3(s,s,1),ring);ring.rectTransform.localRotation=Quaternion.Euler(0,0,(1-t)*240);
            }
            x+=h-2;
        }
        return true;
    }
    // Graffiti grade emblem for S, A and B.
    bool Emblem(string grade,float cx,float cy,float size) {
        string key="rank_"+grade.ToLowerInvariant();
        if(!ui.Has(key)) return false;
        // Stamped in after the panel settles: drops from large and tilted, overshoots, lands.
        float t=(PhaseAge-.25f)/.34f;
        if(t<0) return true;
        float w=ui.Wide(key,size),land=OutBack(t);
        var mark=ui.Art(key,cx-w/2,cy-size/2,w,size,new Color(1,1,1,Mathf.Clamp01(t*4)));
        if(t<1) {
            float s=Mathf.LerpUnclamped(2.3f,1,land);
            Scale(new Vector3(s,s,1),mark);
        }
        // Settles a little tilted, like a stamp.
        mark.rectTransform.localRotation=Quaternion.Euler(0,0,t<1?(1-land)*-16-6*land:-6);
        return true;
    }
    // Speaker name tag.
    bool Plate(float x,float y,float h,string text,int size) {
        if(!ui.Has("nameplate")) return false;
        float w=ui.Measure(text,size)+h*.9f;
        var tag=ui.Art("nameplate",x,y,w,h);
        var name=ui.Label(x,y,w,h,text,size,Ink);
        PopIn(PageAge-.12f,tag,name);
        if(PageAge<.12f) {tag.color=Color.clear;name.color=Color.clear;}
        return true;
    }
    // Numeric setting as an ink-drop slider with its value; the stepper row when the art is missing.
    void Slide(string caption,int value,int min,int max,System.Action<int> change) {
        if(!ui.Has("slider_track") || !ui.Has("slider_fill") || !ui.Has("slider_knob")) {Choice(caption,value.ToString(),change);return;}
        int id=rowIndex;
        Row(caption,()=>{change(1);Step(id,1);},null,d=>{change(d);Step(id,d);});
        if(rowShown<0) return;
        float h=rowStep-18,w=rowW*.4f,x=rowX+rowW-w-(rowStep-6)*.5f,y=rowShown+6,t=Mathf.InverseLerp(min,max,value);
        ui.Label(x-74,rowShown,62,rowStep-6,value.ToString(),18,focus==id?Navy:Soft,MiddleRight);
        ui.Art("slider_track",x,y,w,h);
        ui.Gauge("slider_fill",x,y,w,h,t,Image.FillMethod.Horizontal);
        float kh=h*1.15f,kw=ui.Wide("slider_knob",kh);
        var knob=ui.Art("slider_knob",x+w*t-kw/2,y+h/2-kh*.62f,kw,kh);
        if(stepId==id) {float k=Wobble(Now-stepAt);Scale(new Vector3(1-.14f*k,1+.18f*k,1),knob);}
    }
    // Earned items as icons: lit for each one found, dark for the rest.
    bool Icons(string key,float x,float y,float size,int lit,int total,float gap=2) {
        if(!ui.Has(key)) return false;
        float w=ui.Wide(key,size);
        for(int i=0;i<total;i++) ui.Art(key,x+i*(w+gap),y,w,size,i<lit?Color.white:new Color(.25f,.27f,.33f,.9f));
        return true;
    }
    // An icon floating over a point in the world, like the text tags.
    bool WorldIcon(Vector3 point,string key,float size) {
        if(!ui.Has(key)) return false;
        var v=cam.WorldToViewportPoint(point);
        if(v.z<=.2f || v.x<0 || v.x>1 || v.y<0 || v.y>1) return true;
        float x=640+(v.x-.5f)*Mathf.Max(1280,720*cam.aspect),y=360-(v.y-.5f)*Mathf.Max(720,1280/cam.aspect);
        float w=ui.Wide(key,size),bob=2.5f*Mathf.Sin(Now*3+point.x);
        ui.Art(key,x-w/2,y-size/2+bob,w,size);
        return true;
    }
    // TEAM A / TEAM B on a strip of tape in that team's colour, centred on cx.
    bool TeamTape(float cx,float y,int team,int size) {
        if(!ui.Has("tape_team")) return false;
        string text=team==1?"TEAM  A":"TEAM  B";
        float h=size*2.2f,w=ui.Measure(text,size,true)+h*1.4f;
        ui.Art("tape_team",cx-w/2+4,y+6,w,h,Shade);
        ui.Art("tape_team",cx-w/2,y,w,h,null,ColorOf(team));
        var label=ui.Title(cx-w/2,y,w,h,text,size,Paper,MiddleCenter,1.8f);
        label.rectTransform.localRotation=Quaternion.Euler(0,0,TapeTilt(w,h));
        return true;
    }
    // The tapes rise 0.086 px per px and the ribbons 0.062; stretching changes the drawn angle, so text follows it.
    static float TapeTilt(float w,float h)=>Mathf.Atan2(.25f*h,w)*Mathf.Rad2Deg;
    // The ribbon face leans a little more than its outline's mean slope; lettering follows the face.
    static float RibbonTilt(float w,float h)=>1.3f*Mathf.Atan2(.062f*h/118f,w/610f)*Mathf.Rad2Deg;
    // One prompt bar for every screen: an opaque strip under a lime rule, hints from x 100, the version at the right.
    bool PromptBar(string msg,bool version,string side=null) {
        if(!ui.Has("box")) return false;
        ui.Rect(ui.Left-4,664,ui.Right-ui.Left+8,ui.Bottom-660,new Color32(14,14,18,242));
        ui.Rect(ui.Left-4,664,ui.Right-ui.Left+8,3,Lime);
        if(msg!=null) ui.Label(100,670,900,46,msg,17,Paper,MiddleLeft);
        else if(!PadHints(100,675,34,17,Paper)) KeyHints(100,673,38,side);
        if(version) ui.Label(860,670,360,46,L("비공식 팬 프로젝트","UNOFFICIAL FAN PROJECT")+"   /   "+Application.version,14,new Color(1,1,1,.5f),MiddleRight);
        return true;
    }
    // Every hard drop shadow: opaque near-black, so it never turns into a grey smudge over the bright scene.
    static readonly Color Shade=new Color(.04f,.04f,.06f,1);
    // Large splats use the 4x re-cut copy so their edges stay sharp.
    string BigSplat=>ui.Has("splat_big")?"splat_big":"splat_team";
    // Any row of keycaps and their words, and its width for centring.
    float HintsWidth(string[] caps,string[] words,float h) {
        float w=0;
        for(int i=0;i<caps.Length;i++) w+=Mathf.Max(h*1.5f,ui.Measure(caps[i],14,true)+26)+8+ui.Measure(words[i],17)+(i<caps.Length-1?30:4);
        return w;
    }
    void Hints(float x,float y,float h,string[] caps,string[] words) {
        for(int i=0;i<caps.Length;i++) {
            float cw=Mathf.Max(h*1.5f,ui.Measure(caps[i],14,true)+26);
            ui.Box(x,y+2,cw,h-4,new Color32(70,70,80,255));
            ui.Title(x,y+1,cw,h-4,caps[i],14,Paper,MiddleCenter,0);
            x+=cw+8;
            float tw=ui.Measure(words[i],17);
            ui.Label(x,y,tw+4,h,words[i],17,Paper,MiddleLeft);
            x+=tw+30;
        }
    }
    // Keyboard hints as keycaps.
    // side, when given, adds a ← → keycap first for screens where left and right do something of their own.
    void KeyHints(float x,float y,float h,string side=null) {
        string[] caps=side!=null?new[]{"← →","↑↓","ENTER","ESC"}:new[]{"↑↓","ENTER","ESC"};
        string[] words=side!=null?new[]{side,L("이동","Move"),L("선택","Select"),L("뒤로","Back")}:new[]{L("이동","Move"),L("선택","Select"),L("뒤로","Back")};
        for(int i=0;i<caps.Length;i++) {
            float cw=Mathf.Max(h*1.5f,ui.Measure(caps[i],14,true)+26);
            ui.Box(x,y+2,cw,h-4,Slate);
            ui.Title(x,y+1,cw,h-4,caps[i],14,Paper,MiddleCenter,0);
            x+=cw+8;
            float tw=ui.Measure(words[i],17);
            ui.Label(x,y,tw+4,h,words[i],17,Paper,MiddleLeft);
            x+=tw+30;
        }
    }
    // A dark plate sized to a centered line of text, to keep it readable over busy art.
    void Backing(float cx,float y,float h,string text,int size) {
        float w=ui.Measure(text,size)+h*.9f;
        ui.Box(cx-w/2,y,w,h,Glass);
    }
    // Large panel art in place of a flat box. Returns the art, or null when the flat box was drawn.
    // Containers: the generated charcoal ink panel (for "panel" and the retired "panel_soft") or a sheet frame,
    // always with the sheets' hard offset shadow under it.
    Image Sheet(float x,float y,float w,float h,Color fallback,string key="panel") {
        if((key=="panel" || key=="panel_soft") && ui.Has("box")) {
            ui.Box(x+8,y+10,w,h,Shade);
            var box=ui.Box(x,y,w,h,Charcoal);
            // A small halftone patch clear of the rows: top-right on short panels, bottom-left on tall ones.
            float s=Mathf.Min(140,Mathf.Min(w,h)*.38f);
            if(h>=320) ui.Art("halftone",x+10,y+h-s-10,s,s,new Color(1,1,1,.045f));
            else ui.Art("halftone",x+w-s-10,y+10,s,s,new Color(1,1,1,.05f));
            return box;
        }
        if(!ui.Has(key)) {ui.Box(x,y,w,h,fallback);return null;}
        ui.Art(key,x+8,y+10,w,h,Shade);
        return ui.Art(key,x,y,w,h);
    }
    // Dims the game or menu behind a modal.
    // Drawn at full strength straight away, not with the page fade, so a menu never opens over the bright scene.
    void Scrim(float alpha=.62f) {
        if(!ui.Has("box")) return;
        float fade=ui.fade;ui.fade=1;
        ui.Rect(-2600,-1600,6500,3900,new Color(0,0,0,alpha));
        ui.fade=fade;
    }
    // Readable names for Input System key paths shown in hints.
    static string KeyName(string k) {
        if(string.IsNullOrEmpty(k)) return k;
        switch(k) {
            case "leftShift":case "rightShift":return "Shift";
            case "leftCtrl":case "rightCtrl":return "Ctrl";
            case "leftAlt":case "rightAlt":return "Alt";
            case "space":return "Space";case "tab":return "Tab";case "enter":return "Enter";
            case "escape":return "Esc";case "backspace":return "Backspace";
        }
        return k.Length<=2?k.ToUpperInvariant():char.ToUpperInvariant(k[0])+k.Substring(1);
    }
    // A row that shows its options as a strip of tabs, the current one lit; left and right still step it.
    bool Segments(string[] options,int index,System.Action<int> change) {
        if(!ui.Has("row") || !ui.Has("button_focus")) return false;
        int id=rowIndex;
        Row("",()=>change(1),null,d=>{change(d);Step(id,d);});
        if(rowShown<0) return true;
        bool hot=focus==id;
        // The strip's own container stays dark; focus shows as a white rim, and only the active tab is lime.
        if(hot) ui.Art("row",rowX-4,rowShown-4,rowW+8,rowStep-6+8,Paper);
        ui.Art("row",rowX,rowShown,rowW,rowStep-6,new Color32(30,30,34,255));
        float h=rowStep-14,gap=6,w=(rowW-2*h*.3f-gap*(options.Length-1))/options.Length,x=rowX+h*.3f,y=rowShown+4;
        for(int i=0;i<options.Length;i++) {
            bool on=i==index;
            // The active tab is lime only while the strip has focus; otherwise it is underlined in lime.
            ui.Art(on && hot?"button_focus":"row",x,y,w,h,on && hot?(Color?)null:(Color)(on?new Color32(60,60,68,255):new Color32(52,52,58,255)));
            if(on && !hot) ui.Rect(x+w*.22f,y+h-7,w*.56f,4,Lime);
            ui.Title(x,y-1,w,h,options[i],16,on?(hot?Navy:Lime):Soft,MiddleCenter,0);
            x+=w+gap;
        }
        return true;
    }
}
