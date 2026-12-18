using UnityEngine;
using static UnityEngine.TextAnchor;

// The match result as one composition: the ribbon as the panel's header, centred on its top edge,
// a scoreboard that counts up under it, a turf bar that fills with the count, and team-tinted rows.
// Falls back to the plain Results() when the art is not mapped.
public partial class Drift {
    bool ResultsArt() {
        if(!ui.Has("ribbon_team") || !ui.Has("ribbon_team_lose") || !ui.Has("box") || !ui.Has("splat_team")) return false;
        int lead=RelativeScore(me.team);
        bool draw=lead==0,won=lead>0 || Spectating && !draw;
        int side=Spectating?(RelativeScore(1)>=0?1:2):me.team;
        // A loss is a cool grey ribbon: neutral, still readable against the near-black band, and never a muddy recolour.
        Color mine=ColorOf(side),dull=new Color32(142,144,160,255);
        string verdict=lead==0?L("무승부","Draw"):Spectating?(RelativeScore(1)>0?"TEAM A":"TEAM B")+L(" 승리"," wins"):lead>0?L("승리!","Victory!"):L("패배","Defeat");
        float age=PhaseAge,count=OutCubic((age-.35f)/.7f);

        Sheet(396,51,832,486,Glass);
        // Header band stays near-black so the ribbon is the one warm shape; the result colour shows only as halftone.
        ui.Box(410,62,804,116,new Color32(21,21,26,255));
        Color dots=draw?Soft:won?mine:Soft;dots.a=.32f;
        ui.Art("halftone",1050,64,160,160,dots);

        // Scoreboard: both teams count up in their colours; the leader wears the crown.
        float pa=SpecialRule?tally[1]:field.Percent(1),pb=SpecialRule?tally[2]:field.Percent(2);
        int leader=RelativeScore(1)>0?1:RelativeScore(1)<0?2:0;
        string Show(float v)=>SpecialRule?Mathf.RoundToInt(v*count).ToString():(v*count).ToString("0.0")+"%";
        // Ribbon: the panel's header, centred on its top edge so it belongs to the panel rather than sitting on it.
        // Sized so its splats stay on screen. Drawn white and multiplied by the result colour, so its details keep that hue.
        const float rh=50,rw=rh/118f*610,rx=812-rw/2,ry=41;
        float drop=age<.1f?900:Drop(age-.1f,90);
        Color sash=draw?Soft:won?mine:dull;
        string sashKey=ui.Has("ribbon_white")?"ribbon_white":won || draw?"ribbon_team":"ribbon_team_lose";
        ui.Art(sashKey,rx+9,ry-drop+11,rw,rh,new Color(0,0,0,.85f));
        if(sashKey=="ribbon_white") ui.Art(sashKey,rx,ry-drop,rw,rh,sash);
        else ui.Art(sashKey,rx,ry-drop,rw,rh,null,sash,sash);
        ui.Title(rx-20,ry-5-drop,rw+40,rh+10,verdict,won?44:40,Paper,MiddleCenter,5,RibbonTilt(rw,rh),.18f);
        // Two splats burst from the ribbon's tails on a win.
        if(won) for(int k=0;k<2;k++) {
            float t=age-.5f-.1f*k;
            if(t<0) continue;
            float s=Mathf.LerpUnclamped(0,1,OutBack(t/.28f))*(k==0?46:40);
            float px=k==0?rx-120:rx+rw+120,py=k==0?ry+rh+6:ry-4;
            ui.Art("splat_team",px-s/2,py-s/2,ui.Wide("splat_team",s),s,mine);
        }

        // Scores sit under the ribbon, either side of VS, each in its team colour; the leader's wears the crown.
        for(int t=1;t<=2;t++) {
            // Kept clear of the ribbon's tails; the crown sits on the leader's outer side.
            float cx=t==1?506:1118;
            ui.Title(cx-110,108,220,54,Show(t==1?pa:pb),t==leader?38:32,ColorOf(t),MiddleCenter,3.5f);
            ui.Label(cx-80,156,160,22,t==1?"TEAM  A":"TEAM  B",13,Soft);
            if(t==leader && age>.9f) {
                float pop=Mathf.LerpUnclamped(.3f,1,OutBack((age-.9f)/.3f));
                float kx=t==1?cx-104:cx+66;
                var crown=ui.Art("crown",kx,104,40,28);
                if(crown) {Scale(new Vector3(pop,pop,1),crown);crown.rectTransform.localRotation=Quaternion.Euler(0,0,t==1?-18:18);}
            }
        }
        ui.Title(790,116,44,40,"VS",18,Soft,MiddleCenter,2);

        // Turf bar: the two teams' shares meet where they split, growing in from both ends with the count.
        float total=pa+pb,share=total>0?pa/total:.5f;
        ui.Box(410,188,804,24,Slate);
        float la=804*share*count,lb=804*(1-share)*count;
        if(la>24) ui.Box(410,188,la,24,field.a);
        if(lb>24) ui.Box(410+804-lb,188,lb,24,field.b);

        // Table: team-tinted rows, my row ringed in lime, splat badge on the edge, MVP crown.
        Pilot best=null;int merit=-1;
        foreach(var p in crew) {
            int score=p.points/144+30*p.outs+15*p.assists;
            if(!p.left && score>merit) {best=p;merit=score;}
        }
        for(int i=0;i<2;i++) {
            float x=416+i*404;
            TeamTape(x+60,218,i+1,17);
            ui.Label(x+190,222,66,30,L("칠 ㎡","Area"),13,Soft);
            ui.Label(x+256,222,44,30,L("처치","KO"),13,Soft);
            ui.Label(x+300,222,44,30,L("도움","AST"),13,Soft);
            ui.Label(x+344,222,44,30,L("특수","SP"),13,Soft);
        }
        int rowsA=0,rowsB=0;
        foreach(var p in crew) {
            float enter=OutCubic((age-.3f-.06f*(rowsA+rowsB))/.26f);
            ui.fade=enter;
            float x=416+(p.team-1)*404+28*(1-enter),y=258+(p.team==1?rowsA++:rowsB++)*66;
            bool self=p==me && !Spectating;
            // My rim appears once the row has landed, so a half-faded lime never shows as olive.
            if(self && enter>=.99f) ui.Box(x-4,y-4,396,66,Lime);
            // Neutral charcoal rows; the team shows as a stripe down the row's left edge.
            ui.Box(x,y,388,58,new Color32(36,36,42,255));
            ui.Rect(x+6,y+8,5,42,ColorOf(p.team));
            ui.Art("splat_team",x-20,y+9,ui.Wide("splat_team",40),40,ColorOf(p.team));
            bool badge=p==best || p.left;
            var name=ui.Label(x+30,y+(badge?3:9),150,40,p.name,18,self?Lime:Paper,MiddleLeft);
            Fit(name,12);
            if(badge) {
                bool crown=!p.left && ui.Art("crown",x+30,y+36,22,15);
                ui.Title(x+(crown?56:30),y+31,110,24,p.left?L("이탈","LEFT"):"MVP",13,Lime,MiddleLeft,1.6f);
            }
            ui.Title(x+186,y,66,58,(p.points/144f).ToString("0.0"),20,Paper,MiddleCenter,2);
            ui.Title(x+252,y,44,58,p.outs.ToString(),20,Paper,MiddleCenter,2);
            ui.Title(x+296,y,44,58,p.assists.ToString(),20,Paper,MiddleCenter,2);
            ui.Title(x+340,y,44,58,p.uses.ToString(),20,Paper,MiddleCenter,2);
        }
        ui.fade=1;

        // Stage name on a strip of dark tape across the panel's bottom-left corner, the rule on a dark tag beside it.
        string stage=MapName(mapIndex);
        float sw=ui.Measure(stage,20,true)+80;
        if(ui.Has("tape_dark")) {
            const float sx=372,sy=512;
            ui.Art("tape_dark",sx+5,sy+7,sw,50,new Color(0,0,0,.85f));
            ui.Art("tape_dark",sx,sy,sw,50);
            ui.Title(sx,sy,sw,50,stage,20,Lime,MiddleCenter,2.2f,TapeTilt(sw,50));
            float mw=ui.Measure(ModeName,13,true)+44;
            ui.Art("tape_dark",sx+sw+6,sy+10,mw,32);
            ui.Title(sx+sw+6,sy+10,mw,32,ModeName,13,Soft,MiddleCenter,1.4f,TapeTilt(mw,32));
        } else {
            ui.Box(43,590,309,60,Navy);ui.Label(52,590,291,60,stage,21,Paper);
            ui.Label(56,566,300,30,ModeName,15,Soft,MiddleLeft);
        }
        return true;
    }
}
