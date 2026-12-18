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
        // A loss keeps a washed-out trace of my team colour, so the ribbon still reads against the near-black band.
        Color mine=ColorOf(side),dull=Color.Lerp(mine,new Color32(112,112,124,255),.72f);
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
        string Show(float v)=>SpecialRule?Mathf.RoundToInt(v*count).ToString():(v*count).ToString("0.00")+"%";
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
            float cx=t==1?650:974;
            ui.Title(cx-110,108,220,54,Show(t==1?pa:pb),t==leader?38:32,ColorOf(t),MiddleCenter,3.5f);
            ui.Label(cx-80,156,160,22,t==1?"TEAM  A":"TEAM  B",13,Soft);
            if(t==leader && age>.9f) {
                float pop=Mathf.LerpUnclamped(.3f,1,OutBack((age-.9f)/.3f));
                var crown=ui.Art("crown",cx-122,104,40,28);
                if(crown) {Scale(new Vector3(pop,pop,1),crown);crown.rectTransform.localRotation=Quaternion.Euler(0,0,18);}
            }
        }
        ui.Title(790,116,44,40,"VS",18,Soft,MiddleCenter,2);

        SummaryScore(out bool sameDisplay);
        string evidence=CellEvidence(sameDisplay,lead);
        if(evidence!=null) ui.Label(445,171,734,17,evidence,14,Soft);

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
            if(self) ui.Box(x-4,y-4,396,66,Lime);
            ui.Box(x,y,388,58,Color.Lerp(Navy,ColorOf(p.team),.1f));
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

        // Stage name on a strip of dark tape under the podium.
        string stage=MapName(mapIndex);
        float sw=ui.Measure(stage,22,true)+90;
        if(ui.Has("tape_dark")) {
            ui.Art("tape_dark",48+5,598+7,sw,56,new Color(0,0,0,.85f));
            ui.Art("tape_dark",48,598,sw,56);
            ui.Title(48,598,sw,56,stage,22,Lime,MiddleCenter,2.5f,2.5f);
            // The rule rides on a small lime tag pinned to the stage tape's corner.
            float mw=ui.Measure(ModeName,13,true)+50;
            if(ui.Art("tape_lime",40,574,mw,32)) ui.Title(40,574,mw,32,ModeName,13,Ink,MiddleCenter,0,TapeTilt(mw,32));
            else ui.Label(56,566,300,30,ModeName,15,Soft,MiddleLeft);
        } else {
            ui.Box(43,590,309,60,Navy);ui.Label(52,590,291,60,stage,21,Paper);
            ui.Label(56,566,300,30,ModeName,15,Soft,MiddleLeft);
        }
        return true;
    }
}
