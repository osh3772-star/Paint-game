using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.UI;
using static UnityEngine.TextAnchor;

// Match HUD drawn with the generated art. Each method returns false when its art is not mapped,
// and the original flat HUD in MatchHUD.cs is drawn instead.
public partial class Drift {
    // team_bar is 1656×240: tracks at x 118–688 and 960–1534, rows 92–147 (highlight 100–111),
    // clock window x 718–932, rows 67–172.
    const float BarW=720,BarX=640-BarW/2,BarK=BarW/1656f;
    // The HUD sits on the real screen edges, but no further out than a 21:9 screen. The expedition HUD keeps the 16:9 frame.
    float HudLeft=>AtSea?0:Mathf.Max(ui.Left,-230);
    float HudRight=>AtSea?1280:Mathf.Min(ui.Right,1510);
    float HudTop=>AtSea?0:Mathf.Max(ui.Top,-90);
    float HudBottom=>AtSea?720:Mathf.Min(ui.Bottom,810);
    float BarPx(float px)=>BarX+px*BarK;
    float BarPy(float py)=>HudTop+3+py*BarK;
    bool ClockSkinned=>ui.Has("team_bar") && ui.Has("squid") && ui.Has("squid_out");
    float shareA,shareB,leadAt;
    int seenLead;
    readonly int[] tallySeen=new int[3];
    readonly float[] tallyAt=new float[3];
    bool ClockArt() {
        if(!ClockSkinned) return false;
        int t=Mathf.CeilToInt(phase==Phase.Live?remaining:cfg.duration);
        bool rush=!practice && t<=10 && phase==Phase.Live;
        ui.Art("team_bar",BarX,HudTop+3,BarW,240*BarK,null,field.a,field.b);
        float pa=SpecialRule?tally[1]:field.Percent(1),pb=SpecialRule?tally[2]:field.Percent(2);
        float full=SpecialRule?Mathf.Max(goalScore,tally[1]+tally[2]):100,ease=1-Mathf.Exp(-9*Time.unscaledDeltaTime);
        shareA=PhaseAge<.1f?pa/full:Mathf.Lerp(shareA,pa/full,ease);shareB=PhaseAge<.1f?pb/full:Mathf.Lerp(shareB,pb/full,ease);
        int lead=pa>pb?1:pb>pa?2:0;
        if(lead!=seenLead) {seenLead=lead;leadAt=Now;}
        float top=BarPy(92),tall=55*BarK,left=BarPx(688),right=BarPx(960),span=541*BarK;
        float la=span*Mathf.Clamp01(shareA),lb=span*Mathf.Clamp01(shareB);
        if(la>.5f) {ui.Rect(left-la,top,la,tall,field.a);ui.Rect(left-la,BarPy(100),la,11*BarK,Color.Lerp(field.a,Color.white,.35f));}
        if(lb>.5f) {ui.Rect(right,top,lb,tall,field.b);ui.Rect(right,BarPy(100),lb,11*BarK,Color.Lerp(field.b,Color.white,.35f));}
        float turned=Now-leadAt;
        if(lead!=0 && turned<.4f && !calm) {
            var flash=Paper;flash.a=.85f*(1-turned/.4f);
            ui.Rect(lead==1?left-la:right,top,lead==1?la:lb,tall,flash);
        }
        var wa=ui.Title(BarPx(128),top-3,120,tall+4,SpecialRule?Number(0,tally[1]):Percent(0,pa),lead==1?22:18,Paper,MiddleLeft,2.4f);
        var wb=ui.Title(BarPx(1524)-120,top-3,120,tall+4,SpecialRule?Number(1,tally[2]):Percent(1,pb),lead==2?22:18,Paper,MiddleRight,2.4f);
        if(lead!=0 && turned<.4f) {float k=1+.4f*(1-OutBack(turned/.36f));Scale(new Vector3(k,k,1),lead==1?wa:wb);}
        else if(SpecialRule) for(int i=1;i<3;i++) {
            float since=Now-tallyAt[i];
            if(tally[i]>tallySeen[i] && since>.4f) {tallyAt[i]=Now;since=0;}
            tallySeen[i]=tally[i];
            if(since<.24f && !calm) {float k=1+.28f*(1-OutBack(since/.24f));Scale(new Vector3(k,k,1),i==1?wa:wb);}
        }
        string clock=lab?"8 × SP":practice?L("연습","LAB"):Clock(2,t);
        var stamp=ui.Title(BarPx(718),BarPy(67)-2,214*BarK,105*BarK,clock,clock.Length>4?19:33,rush?Lime:Paper,MiddleCenter,3);
        if(rush) {float beat=Beat(remaining,.28f);Scale(new Vector3(beat,beat,1),stamp);}
        if(SpecialRule) ui.Title(BarPx(718),BarPy(172),214*BarK,22,Number(3,goalScore,L(" 점 선취"," to win")),14,Paper,MiddleCenter,1.6f);
        float cy=BarPy(120);
        int na=0,nb=0;
        for(int i=0;i<crew.Count;i++) {
            var p=crew[i];
            float x=p.team==1?BarX-26-46*na++:BarX+BarW+26+46*nb++;
            bool alive=p.Alive && !p.left,ally=p.team==me.team;
            Color team=ColorOf(p.team);
            if(p==me && !Spectating) {ui.Circle(x,cy,25,Lime);ui.Circle(x,cy,22,Navy);}
            bool charged=ally && alive && p!=me && p.meter>=1;
            if(charged) {var glow=Color.Lerp(team,Color.white,.5f);glow.a=.55f+.3f*Mathf.Sin(Now*6);ui.Circle(x,cy,24,glow);}
            var icon=ui.Art(alive?"squid":"squid_out",x-21,cy-20,42,39,p.left?new Color(1,1,1,.35f):Color.white,team);
            float s=1,age=i<squidAt.Length?Now-squidAt[i]:1;
            // Splatted: jolts big and shakes. Back in: pops up from small.
            if(age<.4f) {
                float land=OutBack(age/.32f);
                s=Mathf.LerpUnclamped(alive?.45f:1.5f,1,land);
                if(!alive && icon) icon.rectTransform.localRotation=Quaternion.Euler(0,0,22*Wobble(age));
            }
            if(icon) Scale(new Vector3(p.team==1?-s:s,s,1),icon);
            if(ally && !alive && !p.left && p.dead>0) {
                ui.Circle(x,cy+25,13,Color.black);
                ui.Title(x-20,cy+12,40,25,digits[Mathf.Clamp(Mathf.CeilToInt(p.dead),0,10)],17,Paper,MiddleCenter,0);
            } else if(charged) ui.Art(Sign(p),x-14,cy+9,28,28,Lime);
        }
        return true;
    }
    bool TankArt(bool low) {
        if(!ui.Has("box") || !ui.Has("mark_drop") || !ui.Has("mark_heart") || !ui.Has("bar_track")) return false;
        if(!me.Alive) return true;
        float struck=Now-woundAt,x=HudLeft+34+9*Wobble(struck),y=HudBottom-126+(calm?0:150*(1-OutBack((Now-riseAt)/.36f)));
        Color team=ColorOf(me.team);
        float pulse=calm?1:.5f+.5f*Mathf.Sin(Now*9);
        ui.Box(x+8,y+10,322,98,Shade);
        if(low) ui.Box(x-5,y-5,332,108,Color.Lerp(Orchid,Paper,.45f*pulse));
        if(struck<.3f) {var rim=Color.Lerp(Paper,ColorOf(3-me.team),struck/.12f);rim.a=1-Mathf.Clamp01((struck-.12f)/.18f);ui.Box(x-6,y-6,334,110,rim);}
        ui.Box(x,y,322,98,Charcoal);
        ui.Art("mark_drop",x+9,y+9,42,42,low?Orchid:team);
        float ratio=Mathf.Clamp01(me.tank/cfg.capacity),k=40/82f,well=x+52+20*k,span=258-39*k;
        Bar(x+52,y+11,258,40,ratio,low?Orchid:team);
        float seed=well+span*SubCost/cfg.capacity;
        ui.Rect(seed-1.5f,y+13,3,36,me.tank>=SubCost?Paper:Soft);
        var mark=ui.Art("sub_"+SubKind(me),seed-13+6*Wobble(Now-seedAt),y-12,26,26,me.tank>=SubCost?Paper:Now-seedAt<.25f?Orchid:new Color32(120,120,130,255));
        if(Now-seedAt<.3f) {float s=Mathf.LerpUnclamped(1.5f,1,OutBack((Now-seedAt)/.28f));Scale(new Vector3(s,s,1),mark);}
        ui.Title(x+52,y+10,248,40,Number(4,Mathf.FloorToInt(me.tank)),23,Paper,MiddleRight,2.8f);
        bool hurt=me.hp<35;
        float beat=hurt?Beat(1-Mathf.Repeat(Now*1.7f,1),.22f):1;
        if(struck<.26f && !calm) beat=Mathf.LerpUnclamped(1.6f,1,OutBack(struck/.26f));
        var heart=ui.Art("mark_heart",x+13,y+57,34,34,hurt?Orchid:Lime);
        Scale(new Vector3(beat,beat,1),heart);
        float hp=Mathf.Clamp01(me.hp/100),was=Mathf.Clamp01(hpShown/100);
        for(int i=0;i<10;i++) {
            float sx=x+60+i*20.4f,lit=Mathf.Clamp01(hp*10-i),lost=Mathf.Clamp01(was*10-i);
            ui.Rect(sx,y+66,17,16,new Color32(56,56,64,255));
            if(lost>lit) ui.Rect(sx,y+64,17*lost,20,Paper);
            if(lit>0) ui.Rect(sx,y+66,17*lit,16,hurt?Orchid:Lime);
        }
        ui.Title(x+262,y+58,50,32,Number(5,Mathf.CeilToInt(me.hp)),18,Paper,MiddleCenter,2);
        TankByReticle(low,pulse);
        return true;
    }
    float tankSeen;
    void TankByReticle(bool low,float pulse) {
        float ratio=Mathf.Clamp01(me.tank/cfg.capacity);
        float dry=Now-dryAt,full=Now-fullAt;
        tankSeen=Mathf.MoveTowards(tankSeen,ratio<.4f || low || me.Diving && ratio<.98f || full<.3f?1:0,Time.unscaledDeltaTime*(low?14:6));
        if(tankSeen<=0) return;
        const float y=326,w=11,h=68;
        float x=708+8*Wobble(dry),edge=full<.3f?3+5*(1-OutCubic(full/.3f)):3;
        ui.fade=tankSeen;
        ui.Rect(x-edge,y-edge,w+2*edge,h+2*edge,full<.3f?Lime:dry<.1f?Paper:Color.black);
        ui.Rect(x,y,w,h,low?Color.Lerp(Orchid,new Color(.3f,.05f,.16f),pulse):(Color)new Color32(70,70,80,255));
        ui.Rect(x,y+h*(1-ratio),w,h*ratio,low?Orchid:ColorOf(me.team));
        ui.Rect(x-3,y+h*(1-SubCost/cfg.capacity)-1,w+6,2,Paper);
        ui.fade=1;
        if(!low || me.Diving || !ui.Has("tape_pink")) return;
        string tag=L("잠수해서 충전!","Dive to refill!");
        float tw=ui.Measure(tag,17,true)+66,s=calm?1:(1+.04f*Mathf.Sin(Now*7)+.2f*Wobble(dry))*Mathf.LerpUnclamped(.4f,1,OutBack((Now-lowAt)/.24f));
        ui.Art("tape_pink",x+24+4,y+14+6,tw,42,Shade);
        var tape=ui.Art("tape_pink",x+24,y+14,tw,42);
        var words=ui.Title(x+24,y+14,tw,42,tag,17,Paper,MiddleCenter,2.4f,TapeTilt(tw,42));
        Scale(new Vector3(s,s,1),tape,words);
    }
    string Sign(Pilot p)=>signs[cfg.kits[p.kit].ult];
    static readonly string[] signs={"ult_0","ult_1","ult_2","ult_3","ult_4","ult_5","ult_6","ult_7"};
    // What the weapon's own trick is doing, right under the reticle.
    void PerkCue() {
        if(!me.Alive || me.Diving || me.form==Form.Spin) return;
        var perk=Trick(me);
        void Pips(int lit,int all,float pulse) {
            for(int i=0;i<all;i++) {
                float s=i<lit?11+3*pulse:8,x=640+(i-(all-1)/2f)*17;
                ui.Circle(x,394,s/2+2.5f,Color.black);ui.Circle(x,394,s/2,i<lit?Lime:new Color32(110,110,120,255));
            }
        }
        void Rail(float t,Color tone) {ui.Rect(596,389,88,10,Color.black);ui.Rect(599,392,82*Mathf.Clamp01(t),4,tone);}
        switch(me.kit) {
            case 0: if(me.beats>0) Pips(me.beats,(int)perk.limit,Mathf.Clamp01(me.beatFor/perk.time*2-1));break;
            case 1: if(me.rush>.05f) Rail(me.rush,me.rush>.98f?Lime:Paper);break;
            case 2: if(me.charge>=1 && me.Alive) Pips(1,1,.5f+.5f*Mathf.Sin(Now*10));break;
            case 4: if(me.rounds>0) Rail(me.volley,Lime);break;
            case 5: if(Parasol(me) && (me.firing || me.guard<.99f)) Rail(me.guard,me.guard<.34f?Orchid:Paper);break;
            case 6: if(me.firing || me.Rolls((int)perk.limit)<perk.limit) Pips(me.Rolls((int)perk.limit),(int)perk.limit,0);break;
        }
    }
    // A spent gauge: a wide band for one's own, a tag at the side for everybody else's.
    void Calls() {
        int row=0;
        for(int i=calls.Count-1;i>=0;i--) {
            var (who,kind,at)=calls[i];float age=Now-at;bool own=who==me;
            if(age>(own?1.45f:2.2f) || who.left) {calls.RemoveAt(i);continue;}
            var u=cfg.ults[kind];string name=L(u.title,u.en.ToUpper());var tone=ColorOf(who.team);
            if(own) {
                float rush=calm?0:1-OutCubic(age/.17f),away=calm?0:Mathf.Pow(Mathf.Clamp01((age-1.15f)/.3f),2);
                float w=ui.Measure(name,50,true)+190,x=640-w/2-760*rush+820*away;const float y=146,h=74;
                ui.fade=calm?Mathf.Clamp01((1.45f-age)*5):1;
                ui.Box(x+9,y+11,w,h,Shade);ui.Box(x-5,y-5,w+10,h+10,Color.black);ui.Box(x,y,w,h,tone);
                var art=ui.Art(signs[kind],x+14,y-14,102,102,Paper);
                if(art && !calm) {float s=Mathf.LerpUnclamped(1.7f,1,OutBack((age-.08f)/.26f));Scale(new Vector3(s,s,1),art);art.rectTransform.localRotation=Quaternion.Euler(0,0,16*Wobble(age*.7f));}
                ui.Title(x+126,y-4,w-136,h,name,50,Paper,MiddleLeft,4.5f);
                ui.fade=1;continue;
            }
            string text=Short(who.name)+"   "+name+"!";
            float tw=ui.Measure(text,19,true)+64,slide=calm?0:(tw+60)*(1-OutCubic(age/.18f));
            ui.fade=Mathf.Clamp01((2.2f-age)*4);
            float tx=HudLeft+28-slide,ty=HudTop+118+46*row++;
            ui.Box(tx+4,ty+5,tw,38,Shade);ui.Box(tx,ty,tw,38,tone);
            ui.Art(signs[kind],tx+6,ty-2,42,42,Paper);
            ui.Title(tx+52,ty-1,tw-56,38,text,19,Paper,MiddleLeft,2.4f);
            ui.fade=1;
        }
    }
    // Round special gauge in the bottom right corner.
    bool SpecialArt(bool ready) {
        if(!ui.Has("special_base") || !ui.Has("special_fill") || !ui.Has("special_ready")) return false;
        if(!me.Alive) return true;
        const float size=146;
        float cx=HudRight-102,cy=HudBottom-82+(calm?0:170*(1-OutBack((Now-riseAt)/.36f)));
        if(ready && landed) {
            string key=Gamepad.current!=null?"R3":KeyName(prefs.bindings[3]),text=L(Ult(me).title,Ult(me).en.ToUpper())+"!";
            float kw=Mathf.Max(38,ui.Measure(key,20,true)+20),tw=ui.Measure(text,22,true)+kw+42,left=cx-size*.42f-tw;
            float age=Now-landAt,shift=calm?0:60*(1-OutBack(age/.3f));
            ui.Box(left+shift+6,cy-25+8,tw+16,54,Shade);
            ui.Box(left+shift,cy-25,tw+16,54,Lime);
            ui.Box(left+shift+9,cy-16,kw,36,Navy);
            ui.Title(left+shift+9,cy-17,kw,36,key,20,Paper,MiddleCenter,0);
            ui.Title(left+shift+kw+20,cy-26,tw-kw-20,54,text,22,Navy,MiddleLeft,0);
            float s=size*(age<.36f?Mathf.LerpUnclamped(1.4f,1,OutBack(age/.32f)):calm?1:1+.035f*Mathf.Sin(Now*8));
            ui.Art("special_ready",cx-s/2,cy-s/2,s,s);
            ui.Art(Sign(me),cx+.279f*s-.105f*s,cy-.279f*s-.105f*s,.21f*s,.21f*s,Lime);
        } else {
            float no=Now-refuseAt;
            cx+=9*Wobble(no);
            ui.Art("special_base",cx-size/2,cy-size/2,size,size);
            ui.Gauge("special_fill",cx-size/2,cy-size/2,size,size,spShown,Image.FillMethod.Radial360,null,null,ColorOf(me.team),(int)Image.Origin360.Top);
            ui.Art(Sign(me),cx+27.5f,cy-53,29,29,new Color32(150,150,162,255));
            ui.Title(cx-44,cy-24,88,48,Number(6,Mathf.FloorToInt(me.meter*100)),29,no<.28f?Orchid:Paper,MiddleCenter,3);
            if(ready) ReadyCue(cx,cy);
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
        ui.Art(key,x+9,y+11,w,h,Shade);
        return ui.Art(key,x,y,w,h);
    }
}
