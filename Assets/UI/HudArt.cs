using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;
using static UnityEngine.TextAnchor;

// Match HUD drawn with the generated art. Each method returns false when its art is not mapped,
// and the original flat HUD in MatchHUD.cs is drawn instead.
public partial class Drift {
    // team_bar is 1656×240: tracks at x 118–688 and 960–1534, rows 92–147 (highlight 100–111),
    // clock window x 718–932, rows 67–172.
    const float BarX=320,BarY=4,BarW=640,BarK=BarW/1656f;
    float BarPx(float px)=>BarX+px*BarK;
    float BarPy(float py)=>BarY+py*BarK;
    bool ClockSkinned=>ui.Has("team_bar") && ui.Has("squid") && ui.Has("squid_out");
    bool ClockArt() {
        if(!ClockSkinned) return false;
        int t=Mathf.CeilToInt(phase==Phase.Live?remaining:cfg.duration);
        bool rush=!practice && t<=10;
        ui.Art("team_bar",BarX,BarY,BarW,240*BarK,null,field.a,field.b);
        float full=SpecialRule?Mathf.Max(goalScore,tally[1]+tally[2]):100;
        float a=(SpecialRule?tally[1]:field.Percent(1))/full,b=(SpecialRule?tally[2]:field.Percent(2))/full;
        float top=BarPy(92),tall=55*BarK;
        float left=BarPx(688),right=BarPx(960),span=541*BarK;
        float la=span*Mathf.Clamp01(a),lb=span*Mathf.Clamp01(b);
        if(la>.5f) {ui.Rect(left-la,top,la,tall,field.a);ui.Rect(left-la,BarPy(100),la,11*BarK,Color.Lerp(field.a,Color.white,.35f));}
        if(lb>.5f) {ui.Rect(right,top,lb,tall,field.b);ui.Rect(right,BarPy(100),lb,11*BarK,Color.Lerp(field.b,Color.white,.35f));}
        string sa=SpecialRule?tally[1].ToString():$"{field.Percent(1):0.0}%",sb=SpecialRule?tally[2].ToString():$"{field.Percent(2):0.0}%";
        ui.Title(BarPx(130),top-1,120,tall,sa,14,Paper,MiddleLeft,1.6f);
        ui.Title(BarPx(1522)-120,top-1,120,tall,sb,14,Paper,MiddleRight,1.6f);
        string clock=lab?"8 × SP":practice?"LAB":$"{t/60}:{t%60:00}";
        var stamp=ui.Title(BarPx(718),BarPy(67)-2,214*BarK,105*BarK,clock,clock.Length>4?18:28,rush?Lime:Paper,MiddleCenter,2.5f);
        // The last ten seconds beat once a second.
        if(rush && phase==Phase.Live) {float beat=1+.28f*Mathf.Pow(remaining-Mathf.Floor(remaining),8);Scale(new Vector3(beat,beat,1),stamp);}
        if(SpecialRule) ui.Label(BarPx(718),BarPy(176),214*BarK,22,"/ "+goalScore,14,Soft);
        int na=0,nb=0;
        for(int i=0;i<crew.Count;i++) {
            var p=crew[i];
            float x=p.team==1?BarX-24-43*na++:BarX+BarW+24+43*nb++;
            bool alive=p.Alive && !p.left;
            if(p==me && !Spectating) {ui.Circle(x,48,23,Lime);ui.Circle(x,48,20,Navy);}
            var icon=ui.Art(alive?"squid":"squid_out",x-19,30,38,36,p.left?new Color(1,1,1,.35f):Color.white,ColorOf(p.team));
            if(!alive && !p.left && icon) icon.color=new Color(.85f,.85f,.85f,1);
            // Splatted: jolts big and shakes. Back in: pops up from small.
            float age=i<squidAt.Length?Now-squidAt[i]:1;
            if(icon && age<.4f) {
                float land=OutBack(age/.32f),s=alive?Mathf.LerpUnclamped(.45f,1,land):Mathf.LerpUnclamped(1.5f,1,land);
                Scale(new Vector3(s,s,1),icon);
                if(!alive) icon.rectTransform.localRotation=Quaternion.Euler(0,0,22*Wobble(age));
            }
        }
        return true;
    }
    // Ink tank meter inside the original panel.
    bool InkArt(bool low) {
        float ratio=Mathf.Clamp01(me.tank/cfg.capacity);
        if(!Bar(57,643,231,26,ratio,ColorOf(me.team))) return false;
        float k=26/82f,well=57+20*k,span=231-39*k;
        ui.Box(well+span*cfg.seedCost/cfg.capacity-1.5f,640,3,32,Paper);
        return true;
    }
    // Round special gauge in the bottom right corner.
    bool SpecialArt(bool ready) {
        if(!ui.Has("special_base") || !ui.Has("special_fill") || !ui.Has("special_ready")) return false;
        const float size=137,cx=1182,cy=642;
        string key=Gamepad.current!=null?"R3":KeyName(prefs.bindings[3]);
        string text=ready?key+L("  소나기 준비","  DOWNPOUR"):$"SP  {me.meter*100:F0}%";
        float tw=ui.Measure(text,19,true)+30;
        // Charging: the percentage sits in the ring's hub. Ready: the call to fire rides a lime tag.
        UnityEngine.UI.Graphic tag=null,words=null;
        if(ready) {
            tag=ui.Box(cx-size*.42f-tw,cy-24,tw+16,48,Lime);
            words=ui.Title(cx-size*.42f-tw+8,cy-24,tw-8,48,text,19,Navy,MiddleLeft,0);
        }
        if(ready) {
            // Full: bursts in oversized, then breathes gently.
            float age=Now-readyAt,s=size*(age<.36f?Mathf.LerpUnclamped(1.4f,1,OutBack(age/.32f)):1+.035f*Mathf.Sin(Now*8));
            ui.Art("special_ready",cx-s/2,cy-s/2,s,s);
            PopIn(age,tag,words);
        } else {
            ui.Art("special_base",cx-size/2,cy-size/2,size,size);
            ui.Gauge("special_fill",cx-size/2,cy-size/2,size,size,spShown,Image.FillMethod.Radial360,null,null,ColorOf(me.team),(int)Image.Origin360.Top);
            ui.Title(cx-40,cy-24,80,40,$"{me.meter*100:F0}",24,Paper,MiddleCenter,2.4f);
            ui.Title(cx-40,cy+8,80,20,"SP",12,Soft,MiddleCenter,1.4f);
        }
        return true;
    }
    // Map overlay frame; lime and pink corners take the two team colors.
    bool MapFrame() {
        // Sized to the stage plate (372 × 558 at 454, 75) with the frame's rails just outside it.
        return ui.Art("minimap_frame",400,28,480,646,null,field.a,field.b);
    }
    // A ribbon behind a stamp or heading; the rect is where the text sits.
    bool Ribbon(bool win,float x,float y,float w,float h) {
        string key=win?"ribbon_win":"ribbon_lose";
        if(!ui.Has(key)) return false;
        ui.Art(key,x+9,y+11,w,h,new Color(0,0,0,.85f));
        return ui.Art(key,x,y,w,h);
    }
}
