using UnityEngine;
using UnityEngine.InputSystem;

public partial class Drift {
    // Two independent tracks leave unpainted ground visible between them.
    void AreaBar(float x,float y,float w,float h,float progress=1) {
        ui.Box(x,y,w,h,Slate);
        float full=SpecialRule?Mathf.Max(goalScore,tally[1]+tally[2]):100;
        float a=(SpecialRule?tally[1]:field.Percent(1))*w/full*progress,b=(SpecialRule?tally[2]:field.Percent(2))*w/full*progress;
        if(a>.1f) ui.Box(x,y,a,h,field.a);
        if(b>.1f) ui.Box(x+w-b,y,b,h,field.b);
    }
    string FinishReason=>ObjectiveTargetReached?L("목표 달성!","TARGET MET!"):L("시간 종료!","TIME UP!");
    string DownCause(Pilot last)=>last!=null?L("상대  /  ","Tagged by  /  ")+last.name:
        me.killer==EnemyInkOut?L("상대 잉크에 쓰러짐","Downed by enemy ink"):L("경기장 이탈","Out of bounds");
    string CellEvidence(bool sameDisplay,int lead) {
        if(!sameDisplay || (!SpecialRule && lead==0)) return null;
        string reason=SpecialRule?L("동점 판정 · 칠한 칸 수","Tiebreak · Painted cells"):L("칠한 칸 수","Painted cells");
        return reason+$"    A {field.count[1]}   /   B {field.count[2]}";
    }
    void DrawHUD() {
        if(phase==Phase.Score) {Results();return;}
        if(phase==Phase.End) {
            float r=Mathf.SmoothStep(0,1,(1.55f-remaining)*1.35f);
            if(ui.Has("ribbon_win") && ui.Has("box")) {
                Scrim(.3f);
                float fall=Drop(PhaseAge);
                Ribbon(true,400,236-fall,480,70);
                var stamp=ui.Stamp(300,214-fall,680,112,FinishReason,66,Paper,RibbonTilt(480,70),4.5f);
                if(!prefs.english) stamp.font=ui.BodyFont;
                float pa=SpecialRule?tally[1]:field.Percent(1),pb=SpecialRule?tally[2]:field.Percent(2),all=pa+pb,cut=all>0?pa/all:.5f;
                ui.Box(360,386,560,26,Slate);
                float la=560*cut*r,lb=560*(1-cut)*r;
                if(la>26) ui.Box(360,386,la,26,field.a);
                if(lb>26) ui.Box(360+560-lb,386,lb,26,field.b);
                string sa=SpecialRule?Mathf.RoundToInt(pa*r).ToString():$"{pa*r:0.0}%",sb=SpecialRule?Mathf.RoundToInt(pb*r).ToString():$"{pb*r:0.0}%";
                ui.Title(250,374,104,50,sa,26,field.a,TextAnchor.MiddleRight,3);
                ui.Title(926,374,104,50,sb,26,field.b,TextAnchor.MiddleLeft,3);
                // The stage name hangs from the bar on a strip of dark tape.
                string stage=MapName(mapIndex);
                float sw=ui.Measure(stage,17,true)+70;
                if(ui.Has("tape_dark")) {
                    ui.Art("tape_dark",640-sw/2+5,418+7,sw,40,new Color(0,0,0,.85f));
                    ui.Art("tape_dark",640-sw/2,418,sw,40);
                    ui.Title(640-sw/2,418,sw,40,stage,17,Lime,TextAnchor.MiddleCenter,1.6f,TapeTilt(sw,40));
                } else ui.Title(440,424,400,40,stage,18,Paper,TextAnchor.MiddleCenter,2);
                return;
            }
            Sheet(300,221,680,265,Glass,"panel_soft");
            var title=ui.Stamp(302,237,676,102,FinishReason,70,Lime,4);
            if(!prefs.english) title.font=ui.BodyFont;
            AreaBar(345,395,590,18,r);
            ui.Label(354,333,572,57,SpecialRule?ModeName+"   "+SummaryScore():$"{field.Percent(1)*r:0.00}%      /      {field.Percent(2)*r:0.00}%",30,Paper);
            ui.Label(345,419,590,51,MapName(mapIndex),19,Soft);
            return;
        }
        if(phase==Phase.Countdown && remaining>1.64f) {Lineup();return;}
        if(opened && me.Alive && phase==Phase.Live) {MapPanel();return;}
        TeamOverlay();
        DrawClock();ObjectiveHUD();
        if(Spectating) {
            Sheet(422,618,436,58,Glass,"panel_soft");
            ui.Label(428,618,424,58,L("←   관전 중  /  ","←   Watching  /  ")+me.name+"    →",22,Paper);
        } else {
            Tanks();
            if(me.Alive) Reticle();
            if(me.hp<100) {
                Color c=ColorOf(3-me.team);
                if(ui.Has("splat_team")) {
                    // Damage: the enemy's ink creeps in from the corners.
                    float k=(100-me.hp)/100f,s=220+300*k;c.a=.3f+.45f*k;
                    float sw=ui.Wide("splat_team",s);
                    ui.Art("splat_team",-sw*.42f,-s*.4f,sw,s,c);ui.Art("splat_team",1280-sw*.58f,-s*.42f,sw,s,c);
                    ui.Art("splat_team",-sw*.4f,720-s*.6f,sw,s,c);ui.Art("splat_team",1280-sw*.6f,720-s*.58f,sw,s,c);
                } else {
                    c.a=.65f;
                    float w=(100-me.hp)*.16f+4;
                    ui.Box(0,0,w,720,c);ui.Box(1280-w,0,w,720,c);ui.Box(0,0,1280,w,c);ui.Box(0,720-w,1280,w,c);
                }
            }
        }
        if(phase==Phase.Countdown) {
            if(!ui.Art("count_ring",582,108,116,116)) ui.Circle(640,166,55,Navy);
            var count=ui.Stamp(500,116,280,100,Mathf.CeilToInt(remaining).ToString(),64,Lime,5,4);
            if(ui.Has("panel")) {float beat=1+.3f*Mathf.Pow(remaining-Mathf.Floor(remaining),8);Scale(new Vector3(beat,beat,1),count);}
        } else if(!me.Alive && RespawnArt()) {
        } else if(!me.Alive) {
            var last=FindPilot(me.killer);
            Sheet(421,110,438,114,Glass,"panel_soft");
            string cause=DownCause(last);
            ui.Label(431,122,418,36,cause,18,Soft);
            ui.Label(431,157,418,54,L("복귀까지  ","Respawn in  ")+me.dead.ToString("0.0"),29,Lime);
        } else if(noticeTime>0) {
            var plate=Sheet(448,110,384,64,Navy,"panel_soft");
            var line=ui.Title(448,110,384,64,notice,28,Lime,TextAnchor.MiddleCenter,2.5f);
            if(plate) PopIn(Now-noticeAt,plate,line);
        }
        if(practice) {
            string lab=L("연습장   /   ESC · START  장비 변경","Practice   /   ESC · START  Switch kit");
            if(ui.Has("tape_dark") && ui.Has("box")) {
                // Practice note hangs under the turf bar like a strip of tape.
                float lw=ui.Measure(lab,16,true)+90;
                ui.Art("tape_dark",640-lw/2+5,106+7,lw,46,new Color(0,0,0,.85f));
                ui.Art("tape_dark",640-lw/2,106,lw,46);
                ui.Title(640-lw/2,106,lw,46,lab,16,Lime,TextAnchor.MiddleCenter,1.6f,TapeTilt(lw,46));
            } else {
                Sheet(434,632,412,48,Glass,"panel_soft");
                ui.Label(434,632,412,48,lab,17,Paper);
            }
        }
    }
    void Reticle() {
        bool hit=me.hit>0;
        float r=14+(hit?6:0)+me.charge*4;
        for(int i=0;i<4;i++) {
            float a=i*Mathf.PI*.5f+(hit?Mathf.PI*.25f:0);
            float x=640+Mathf.Cos(a)*r,y=360+Mathf.Sin(a)*r;
            var g=ui.Box(x-6,y-2.6f,12,5.2f,Navy);g.rectTransform.localRotation=Quaternion.Euler(0,0,-a*Mathf.Rad2Deg);
            var h=ui.Box(x-4.5f,y-1.25f,9,2.5f,hit?Lime:Paper);h.rectTransform.localRotation=g.rectTransform.localRotation;
        }
        ui.Circle(640,360,4,Navy);ui.Circle(640,360,2.5f,hit?Lime:Paper);
        if(me.charge>0) {ui.Box(593,395,94,8,Navy);ui.Box(596,397,88*me.charge,4,Lime);}
    }
    void DrawClock() {
        if(ClockArt()) return;
        int t=Mathf.CeilToInt(phase==Phase.Live?remaining:cfg.duration);
        bool rush=!practice && t<=10;
        ui.Box(533,15,214,78,Navy);
        ui.Stamp(534,13,212,51,lab?"8 × SP":practice?"LAB":$"{t/60}:{t%60:00}",36,rush?Lime:Paper);
        ui.Label(538,58,204,24,SpecialRule?$"{tally[1]}   /   {goalScore}   /   {tally[2]}":$"{field.Percent(1):0.0}%   /   {field.Percent(2):0.0}%",16,Soft);
        AreaBar(555,84,170,4);
        int a=0,b=0;
        foreach(var p in crew) {
            int x=p.team==1?501-(a++)*47:779+(b++)*47;
            bool alive=p.Alive && !p.left;
            if(p==me && !Spectating) ui.Circle(x,45,23,Lime);
            ui.Circle(x,45,21,Navy);
            ui.Circle(x,45,16,alive?ColorOf(p.team):Slate);
            if(alive) {
                ui.Box(x-11,40,22,10,Navy);
                ui.Circle(x-11,45,5,Navy);ui.Circle(x+11,45,5,Navy);
                ui.Circle(x-5,45,2.4f,Paper);ui.Circle(x+5,45,2.4f,Paper);
            } else ui.Label(x-15,28,30,33,p.left?"–":"×",23,Soft);
        }
    }
    void Tanks() {
        bool low=me.tank<cfg.kits[me.kit].cost;
        bool ready=me.meter>=1;
        bool tanked=ui.Has("box") && ui.Has("tape_dark") && ui.Has("bar_track");
        if(ui.Has("box")) ui.Box(50,614,263,82,new Color(0,0,0,.85f));
        ui.Box(42,604,263,82,Charcoal);
        if(tanked) {
            // INK on a dark tape tab over the tank's top edge, in my team's colour (pink and pulsing when low).
            string ink="INK  "+Mathf.FloorToInt(me.tank);
            float iw=ui.Measure(ink,17,true)+56;
            Color word=low?Color.Lerp(Orchid,Paper,.5f+.5f*Mathf.Sin(Now*9)):ColorOf(me.team);
            ui.Art("tape_dark",30+4,586+6,iw,38,new Color(0,0,0,.85f));
            ui.Art("tape_dark",30,586,iw,38);
            ui.Title(30,586,iw,38,ink,17,word,TextAnchor.MiddleCenter,2,TapeTilt(iw,38));
            ui.Title(160,604,100,32,$"{me.hp:0}",17,Paper,TextAnchor.MiddleRight,1.8f);
            ui.Label(263,606,30,30,"HP",13,Soft,TextAnchor.MiddleLeft);
        } else {
            ui.Title(60,606,120,37,"INK  "+Mathf.FloorToInt(me.tank),19,low?Lime:Paper,TextAnchor.MiddleLeft,2);
            ui.Label(166,608,119,37,$"{me.hp:0} HP",18,Soft,TextAnchor.MiddleRight);
        }
        bool inkArt=InkArt(low);
        if(!inkArt) {
            ui.Box(60,647,225,17,Slate);
            ui.Box(60,647,225*Mathf.Clamp01(me.tank/cfg.capacity),17,ColorOf(me.team));
            float seed=60+225*cfg.seedCost/cfg.capacity;
            ui.Box(seed,644,3,23,Paper);
        }
        if(tanked) {
            // Health as ten segments under the tank.
            float hp=Mathf.Clamp01(me.hp/100);
            for(int i=0;i<10;i++) {
                float sx=60+i*22.8f,lit=Mathf.Clamp01(hp*10-i);
                ui.Rect(sx,671,19,8,new Color32(52,52,60,255));
                if(lit>0) ui.Rect(sx,671,19*lit,8,me.hp<35?Orchid:Lime);
            }
        } else ui.Box(60,inkArt?674:672,225*Mathf.Clamp01(me.hp/100),4,Lime);
        if(low && me.Alive) {
            string warn=L("잉크 부족   /   아군 색에 잠수","Low ink   /   Dive in your color");
            if(tanked && ui.Has("tape_pink")) {
                // A short pink tag hangs off the tank beside the INK tab and pulses.
                string tag=L("잠수해서 충전!","Dive to refill!");
                float ww=ui.Measure(tag,15,true)+60,wob=1+.05f*Mathf.Sin(Now*7);
                float tx=30+ui.Measure("INK  "+Mathf.FloorToInt(me.tank),17,true)+56+8;
                ui.Art("tape_pink",tx+4,556+6,ww,38,new Color(0,0,0,.85f));
                var tape=ui.Art("tape_pink",tx,556,ww,38);
                var words=ui.Title(tx,556,ww,38,tag,15,Paper,TextAnchor.MiddleCenter,2,TapeTilt(ww,38));
                Scale(new Vector3(wob,wob,1),tape,words);
            } else if(ui.Has("tape_pink")) {
                float ww=ui.Measure(warn,20,true)+90,wob=1+.04f*Mathf.Sin(Now*7);
                // The warning rises off the ink tank it is about.
                ui.Art("tape_pink",38+5,524+7,ww,56,new Color(0,0,0,.85f));
                var tape=ui.Art("tape_pink",38,524,ww,56);
                var words=ui.Title(38,524,ww,56,warn,20,Paper,TextAnchor.MiddleCenter,2.5f,TapeTilt(ww,56));
                Scale(new Vector3(wob,wob,1),tape,words);
            } else {
                Sheet(461,438,358,52,Navy,"panel_soft");
                ui.Label(461,438,358,52,warn,20,Lime);
            }
        }
        if(SpecialArt(ready)) return;
        ui.Box(975,604,263,82,ready?Lime:Navy);
        string key=Gamepad.current!=null?"R3":KeyName(prefs.bindings[3]);
        ui.Label(992,609,229,39,ready?key+L("  소나기 준비","  DOWNPOUR"):$"SP    {me.meter*100:F0}%",20,ready?Navy:Paper);
        for(int i=0;i<10;i++) {
            float x=993+i*23;
            ui.Box(x,650,19,16,Slate);
            float level=Mathf.Clamp01(me.meter*10-i);
            if(level>0) ui.Box(x,650,19*level,16,ready?Navy:Lime);
        }
    }
    void Lineup() {
        string rules=ModeName+"  /  "+(cfg.duration/60).ToString("0")+L("분"," min");
        if(ui.Has("ribbon_win") && ui.Has("tape_dark")) {
            // Stage name on the lime ribbon, rules on a dark tape tucked under its left tail.
            float fall=Drop(PhaseAge,90);
            Ribbon(true,450,52-fall,380,64);
            ui.Title(450,48-fall,380,72,MapName(mapIndex),38,Paper,TextAnchor.MiddleCenter,4,RibbonTilt(380,64),.18f);
            float rw=ui.Measure(rules,16,true)+70;
            ui.Art("tape_dark",364+5,116-fall+7,rw,42,new Color(0,0,0,.85f));
            ui.Art("tape_dark",364,116-fall,rw,42);
            ui.Title(364,116-fall,rw,42,rules,16,Lime,TextAnchor.MiddleCenter,1.6f,2.5f);
        } else {
            Sheet(406,45,468,82,Glass,"panel_soft");
            ui.Label(416,50,448,31,rules,17,Soft);
            ui.Label(416,79,448,42,MapName(mapIndex),26,Paper);
        }
        if(!ui.Art("count_ring",586,149,108,108)) ui.Circle(640,203,51,Navy);
        ui.Stamp(518,155,244,94,Mathf.CeilToInt(remaining).ToString(),57,Lime,6,4);
        if(ui.Has("tape_dark") && ui.Has("box")) {LineupPlates();return;}
        for(int i=0;i<2;i++) {
            float x=i==0?79:650;
            int idx=0,count=0;
            foreach(var p in crew) if(p.team==i+1) count++;
            ui.Box(x,552,551,95,Navy);
            if(!TeamTape(x+275,530,i+1,19)) {ui.Box(x+14,564,523,6,ColorOf(i+1));ui.Label(x+14,575,523,26,"TEAM  "+(i==0?"A":"B"),16,Soft);}
            float width=523f/Mathf.Max(1,count);
            foreach(var p in crew) if(p.team==i+1) {
                var name=ui.Label(x+14+width*idx++,599,width,36,p.name,19,p==me?Lime:Paper);
                Fit(name,12);
            }
        }
    }
    static void Fit(UnityEngine.UI.Text text,int min) {
        text.horizontalOverflow=HorizontalWrapMode.Wrap;text.verticalOverflow=VerticalWrapMode.Truncate;
        text.resizeTextForBestFit=true;
        text.resizeTextMinSize=min;text.resizeTextMaxSize=text.fontSize;
    }
    void Results() {
        if(ResultsArt()) return;
        int lead=RelativeScore(me.team);
        string win=lead==0?L("무승부","Draw"):Spectating?(RelativeScore(1)>0?"TEAM A":"TEAM B")+L(" 승리"," wins"):lead>0?L("승리","Victory"):L("패배","Defeat");
        Sheet(396,51,832,526,Glass);
        float drop=Drop(PhaseAge-.1f,90);
        if(PhaseAge<.1f) drop=900;
        if(Ribbon(lead>=0 || Spectating,420,76-drop,330,62)) ui.Label(420,72-drop,330,66,win,40,lead<0 && !Spectating?Paper:Navy);
        else ui.Label(425,71,354,70,win,44,Lime,TextAnchor.MiddleLeft);
        ui.Art(lead>=0 || Spectating?"slash_win":"slash_lose",800,50,360,140,new Color(1,1,1,.85f));
        string summary=SummaryScore(out bool sameDisplay);
        ui.Stamp(769,80,425,56,summary,29,Paper);
        AreaBar(423,155,778,16);
        // Objective ties use paint as a tiebreak. Turf uses exact cells even when the percentages look tied.
        string evidence=CellEvidence(sameDisplay,lead);
        if(evidence!=null) ui.Label(423,171,778,24,evidence,16,Soft);
        Pilot best=null;int merit=-1;
        foreach(var p in crew) {
            int score=p.points/144+30*p.outs+15*p.assists;
            if(!p.left && score>merit) {best=p;merit=score;}
        }
        int rowsA=0,rowsB=0;
        for(int i=0;i<2;i++) {
            float x=423+i*396;
            if(!TeamTape(x+70,195,i+1,19)) ui.Label(x,195,180,41,i==0?"TEAM A":"TEAM B",19,Paper,TextAnchor.MiddleLeft);
            ui.Label(x+182,195,66,41,L("칠 ㎡","Area"),14,Soft);
            ui.Label(x+248,195,44,41,L("처치","KO"),14,Soft);
            ui.Label(x+292,195,44,41,L("도움","AST"),14,Soft);
            ui.Label(x+336,195,44,41,L("특수","SP"),14,Soft);
        }
        foreach(var p in crew) {
            // Rows slide in one after another once the heading lands.
            float enter=ui.Has("panel")?OutCubic((PhaseAge-.3f-.06f*(rowsA+rowsB))/.26f):1;
            ui.fade=enter;
            float x=423+(p.team-1)*396+28*(1-enter),y=242+(p.team==1?rowsA++:rowsB++)*72;
            ui.Box(x,y,382,64,Slate);
            if(!ui.Art("splat_team",x-30,y+4,ui.Wide("splat_team",42),42,ColorOf(p.team))) ui.Box(x,y,7,64,ColorOf(p.team));
            bool badge=p==best || p.left;
            var name=ui.Label(x+15,y+(badge?4:12),160,41,p.name,18,p==me && !Spectating?Lime:Paper,TextAnchor.MiddleLeft);
            Fit(name,12);
            bool crown=!p.left && badge && ui.Art("crown",x+15,y+38,23,16);
            if(badge) ui.Label(x+(crown?42:16),y+37,145,18,p.left?L("이탈","LEFT"):"MVP",14,Lime,TextAnchor.MiddleLeft);
            ui.Label(x+182,y,66,64,(p.points/144f).ToString("0.0"),17,Paper);
            ui.Label(x+248,y,44,64,p.outs.ToString(),18,Paper);
            ui.Label(x+292,y,44,64,p.assists.ToString(),18,Paper);
            ui.Label(x+336,y,44,64,p.uses.ToString(),18,Paper);
        }
        ui.fade=1;
        ui.Box(43,590,309,60,Navy);
        ui.Label(52,590,291,60,MapName(mapIndex),21,Paper);
    }
}
