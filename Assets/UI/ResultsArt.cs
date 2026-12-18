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

        Sheet(396,51,832,464,Glass);

        // Scoreboard: both teams count up in their colours; the leader wears the crown.
        float pa=SpecialRule?tally[1]:field.Percent(1),pb=SpecialRule?tally[2]:field.Percent(2);
        int leader=RelativeScore(1)>0?1:RelativeScore(1)<0?2:0;
        string Show(float v)=>SpecialRule?Mathf.RoundToInt(v*count).ToString():(v*count).ToString("0.0")+"%";
        // Ribbon: the panel's header. It spans the panel with its tails hanging past both sides (the band stretches,
        // the tails and splats keep their shape), straddles the top edge, and stays fully on screen.
        // Drawn white and multiplied by the result colour, so its details keep that hue.
        const float rh=52,rw=690,rx=812-rw/2,ry=40;
        float drop=age<.1f?900:Drop(age-.1f,90);
        Color sash=draw?Soft:won?mine:dull;
        string sashKey=ui.Has("ribbon_white")?"ribbon_white":won || draw?"ribbon_team":"ribbon_team_lose";
        var sashShade=ui.Art(sashKey,rx+9,ry-drop+11,rw,rh,Shade);
        var sashArt=sashKey=="ribbon_white"?ui.Art(sashKey,rx,ry-drop,rw,rh,sash):ui.Art(sashKey,rx,ry-drop,rw,rh,null,sash,sash);
        var sashWord=ui.Title(rx,ry-6-drop,rw,rh+12,verdict,won?54:48,Paper,MiddleCenter,5,RibbonTilt(rh/118f*610,rh),.18f);
        // It slams in oversized and settles, its own beat before the scores count up.
        if(age<.6f) {float k=Mathf.LerpUnclamped(1.22f,1,OutBack((age-.1f)/.32f));Scale(new Vector3(k,k,1),sashShade,sashArt,sashWord);}
        // Two splats burst from the ribbon's tails on a win.
        if(won) for(int k=0;k<2;k++) {
            float t=age-.5f-.1f*k;
            if(t<0) continue;
            float s=Mathf.LerpUnclamped(0,1,OutBack(t/.28f))*(k==0?46:40);
            float px=k==0?rx-96:rx+rw+96,py=k==0?ry+rh+4:ry-2;
            ui.Art("splat_team",px-s/2,py-s/2,ui.Wide("splat_team",s),s,mine);
        }

        // Under the ribbon, a tug-of-war meter: each team's share grows in from its own end and the counts
        // sit at the two ends in team colours. The leader's end wears the crown.
        float total=pa+pb,share=total>0?pa/total:.5f;
        const float bx=566,bw=492,by=150,bh=28;
        ui.Box(bx,by,bw,bh,Slate);
        float la=bw*share*count,lb=bw*(1-share)*count;
        if(la>bh) ui.Box(bx,by,la,bh,field.a);
        if(lb>bh) ui.Box(bx+bw-lb,by,lb,bh,field.b);
        ui.Rect(bx+la-1.5f,by-6,3,bh+12,count>=1?Paper:new Color(1,1,1,0));
        ui.Title(408,by-14,150,56,Show(pa),leader==1?36:30,field.a,MiddleRight,3.5f);
        ui.Title(1066,by-14,150,56,Show(pb),leader==2?36:30,field.b,MiddleLeft,3.5f);
        if(leader!=0 && age>.9f) {
            float pop=Mathf.LerpUnclamped(.3f,1,OutBack((age-.9f)/.3f));
            // Hung on the leader's score, overlapping its corner.
            float cx=leader==1?bx-148:bx+bw-2,tilt=leader==1?-18:18;
            // A black cut-out behind the crown gives the glossy sprite the sheets' thick outline.
            var rim=ui.Art("crown",cx-3,by-31,46,34,Color.black);
            var crown=ui.Art("crown",cx,by-28,40,28);
            if(crown) {Scale(new Vector3(pop,pop,1),crown,rim);crown.rectTransform.localRotation=rim.rectTransform.localRotation=Quaternion.Euler(0,0,tilt);}
        }

        // Table: team-tinted rows, my row ringed in lime, splat badge on the edge, MVP crown.
        Pilot best=null;int merit=-1;
        foreach(var p in crew) {
            int score=p.points/144+30*p.outs+15*p.assists;
            if(!p.left && score>merit) {best=p;merit=score;}
        }
        for(int i=0;i<2;i++) {
            float x=416+i*404;
            TeamTape(x+60,200,i+1,17);
            ui.Label(x+190,204,66,30,L("칠 ㎡","Area"),13,Soft);
            ui.Label(x+256,204,44,30,L("처치","KO"),13,Soft);
            ui.Label(x+300,204,44,30,L("도움","AST"),13,Soft);
            ui.Label(x+344,204,44,30,L("특수","SP"),13,Soft);
        }
        int rowsA=0,rowsB=0;
        foreach(var p in crew) {
            float enter=OutCubic((age-.3f-.06f*(rowsA+rowsB))/.26f);
            ui.fade=enter;
            float x=416+(p.team-1)*404+28*(1-enter),y=240+(p.team==1?rowsA++:rowsB++)*66;
            bool self=p==me && !Spectating;
            // My rim appears once the row has landed, so a half-faded lime never shows as olive.
            if(self && enter>=.99f) ui.Box(x-6,y-6,400,70,Lime);
            // Neutral charcoal rows; the team shows as a stripe down the row's left edge.
            ui.Box(x,y,388,58,new Color32(36,36,42,255));
            // The team shows as its squid, overlapping the row's left edge.
            if(!ui.Art("squid",x+6,y+11,40,37,null,ColorOf(p.team))) ui.Art("splat_team",x+4,y+9,ui.Wide("splat_team",40),40,ColorOf(p.team));
            bool badge=p==best || p.left;
            // Bots show their name with a small CPU chip instead of '· CPU' in display type.
            bool bot=p.name.EndsWith(" · CPU");
            string shown=bot?p.name.Substring(0,p.name.Length-6):p.name;
            var name=ui.Title(x+52,y+(badge?3:9),bot?84:132,40,shown,18,self?Lime:Paper,MiddleLeft,1.6f);
            Fit(name,12);
            if(bot) {
                // A small outlined, tilted chip, like a mini tape.
                float nw=Mathf.Min(84,ui.Measure(shown,18,true)+10),cy=y+(badge?13:19);
                ui.Rect(x+52+nw-2,cy-2,40,24,Color.black,-4);
                ui.Rect(x+52+nw,cy,36,20,new Color32(70,70,80,255),-4);
                ui.Title(x+52+nw,cy-1,36,22,"CPU",11,Paper,MiddleCenter,0,-4);
            }
            if(badge) {
                bool crown=!p.left && ui.Art("crown",x+52,y+36,22,15);
                ui.Title(x+(crown?78:52),y+31,100,24,p.left?L("이탈","LEFT"):"MVP",13,Lime,MiddleLeft,1.6f);
            }
            ui.Title(x+186,y,66,58,(p.points/144f).ToString("0.0"),20,Paper,MiddleCenter,2);
            // Zero counts recede so the numbers that happened stand out.
            void Stat(float sx,int v) {if(v==0) ui.Label(x+sx,y,44,58,"0",18,new Color(1,1,1,.32f));else ui.Title(x+sx,y,44,58,v.ToString(),20,Paper,MiddleCenter,2);}
            Stat(252,p.outs);Stat(296,p.assists);Stat(340,p.uses);
        }
        ui.fade=1;

        // Stage and rule on one dark tape hanging off the ribbon's right tail, the way the lineup and voyage do it.
        string stage=MapName(mapIndex);
        if(ui.Has("tape_dark")) {
            string where=stage+"   ·   "+ModeName;
            float sw=ui.Measure(where,15,true)+64,sx=rx+rw-sw+70,sy=ry+rh+4-drop;
            ui.Art("tape_dark",sx+5,sy+7,sw,38,Shade);
            ui.Art("tape_dark",sx,sy,sw,38);
            ui.Title(sx,sy,sw,38,where,15,Lime,MiddleCenter,1.6f,TapeTilt(sw,38));
        } else {
            ui.Box(43,590,309,60,Navy);ui.Label(52,590,291,60,stage,21,Paper);
            ui.Label(56,566,300,30,ModeName,15,Soft,MiddleLeft);
        }
        return true;
    }
}
