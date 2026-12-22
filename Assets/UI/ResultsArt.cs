using UnityEngine;
using static UnityEngine.TextAnchor;

// Falls back to the plain Results() when the art is not mapped.
public partial class Drift {
    const float CountFrom=.25f,CountEnd=1.1f,VerdictAt=1.15f,RowsAt=1.3f,AwardsAt=1.85f;
    static readonly Color Gold=new Color32(255,200,40,255);
    int scoreStep,scoreTick;
    void ScoreSounds(float age,bool won) {
        int tick=Mathf.FloorToInt((age-CountFrom)/.075f);
        if(age>CountFrom && age<CountEnd && tick>scoreTick) {
            scoreTick=tick;audioBank.Play(Cue.Button,null,.4f,.85f+.65f*Mathf.InverseLerp(CountFrom,CountEnd,age));
        }
        if(scoreStep==0 && age>=VerdictAt+.06f) {
            scoreStep=1;
            audioBank.Play(Cue.Blast,null,won?.5f:.3f,won?.85f:.6f);audioBank.Play(won?Cue.Vault:Cue.Plop,null,won?.6f:.5f,won?1:.6f);
        }
        while(scoreStep>0 && scoreStep<5 && age>=AwardsAt+.13f*(scoreStep-1)) {audioBank.Play(Cue.Pickup,null,.32f,.92f+.09f*scoreStep);scoreStep++;}
    }
    void VictoryRain(float age,Color ink) {
        if(calm || age<VerdictAt) return;
        float wide=ui.Right-ui.Left,tall=ui.Bottom-ui.Top+120,show=Mathf.Clamp01((age-VerdictAt)/.3f);
        for(int i=0;i<26;i++) {
            float seed=i*.618034f%1,near=i*.381966f%1;
            float column=ui.Left+wide*(i+.5f)/26;
            if(column>90 && column<305) column+=column<198?-115:115;
            float x=column+14*Mathf.Sin(age*1.3f+i),y=ui.Top-60+tall*Mathf.Repeat(seed+(age-VerdictAt)*(.2f+.22f*near),1);
            float h=14+22*near;
            var c=i%3==0?Gold:i%3==1?ink:Color.Lerp(ink,Color.white,.4f);c.a=show;
            if(i%4==0) ui.Art("splat_team",x,y,ui.Wide("splat_team",h*1.5f),h*1.5f,c);
            else ui.Art("mark_drop",x,y,h*1.3f,h*1.3f,c);
        }
    }
    bool ResultsArt() {
        if(!ui.Has("ribbon_team") || !ui.Has("ribbon_team_lose") || !ui.Has("box") || !ui.Has("splat_team")) return false;
        int lead=RelativeScore(me.team);
        bool draw=lead==0,won=lead>0 || Spectating && !draw;
        int side=Spectating?(RelativeScore(1)>=0?1:2):me.team;
        // A loss is a cool grey ribbon: neutral, still readable against the near-black band, and never a muddy recolour.
        Color mine=ColorOf(side),dull=new Color32(142,144,160,255);
        string verdict=draw?L("무승부","Draw"):Spectating?(RelativeScore(1)>0?"TEAM A":"TEAM B")+L(" 승리"," wins"):won?L("승리!","Victory!"):L("패배","Defeat");
        float age=PhaseAge,count=Mathf.SmoothStep(0,1,(age-CountFrom)/(CountEnd-CountFrom));
        ScoreSounds(age,won);
        bool told=age>=VerdictAt;
        if(podium?.art!=null) {podium.art.celebrate=told && lead>0;podium.art.defeat=told && lead<0;}
        StageInk(draw || !told?Soft:won?Color.Lerp(Gold,Color.white,.1f):new Color32(96,104,132,255));
        if(won) VictoryRain(age,mine);

        const float px=396,py=51,pw=832,ph=522;
        float enter=calm?0:120*(1-OutCubic(age/.24f));
        Sheet(px+enter,py,pw,ph,Glass);

        float pa=SpecialRule?tally[1]:field.Percent(1),pb=SpecialRule?tally[2]:field.Percent(2);
        int leader=RelativeScore(1)>0?1:RelativeScore(1)<0?2:0;
        string Show(int slot,float v)=>SpecialRule?Number(slot,Mathf.RoundToInt(v*count)):Percent(slot,v*count);
        float total=pa+pb,share=total>0?pa/total:.5f;
        const float bx=572,bw=480,by=140,bh=34;
        ui.Box(bx,by,bw,bh,Slate);
        // Until the last moment both ends run level, so the count does not give the winner away.
        float cut=Mathf.Lerp(.5f,share,Mathf.Clamp01((count-.45f)/.55f)),la=bw*cut*count,lb=bw*(1-cut)*count;
        if(la>bh) ui.Box(bx,by,la,bh,field.a);
        if(lb>bh) ui.Box(bx+bw-lb,by,lb,bh,field.b);
        if(count>=1) ui.Rect(bx+la-2,by-7,4,bh+14,Paper);
        float hit=told?1+.32f*(1-OutBack((age-VerdictAt)/.34f)):1;
        var na=ui.Title(406,by-15,156,64,Show(8,pa),told && leader==1?42:33,field.a,MiddleRight,4);
        var nb=ui.Title(1062,by-15,156,64,Show(9,pb),told && leader==2?42:33,field.b,MiddleLeft,4);
        if(told && leader!=0) Scale(new Vector3(hit,hit,1),leader==1?na:nb);

        const float rh=58,rw=690,rx=812-rw/2,ry=34;
        string where=MapName(mapIndex)+"   ·   "+ModeName;
        float sw=ui.Measure(where,16,true)+68;
        if(!told) {
            ui.Title(rx,ry+18,rw,54,L("결과는…","And the winner is…"),30,Paper,MiddleCenter,3.4f);
        } else {
            float t=age-VerdictAt,slam=calm?1:Mathf.LerpUnclamped(1.9f,1,OutBack(t/.26f));
            Color sash=draw?Soft:won?mine:dull;
            ui.fade=Mathf.Clamp01(t/.07f);
            if(won && !calm) for(int k=0;k<2;k++) {
                float s=Mathf.LerpUnclamped(0,1,OutBack((t-.06f)/.24f))*(k==0?150:128),sx=k==0?rx-52:rx+rw+44,sy=k==0?ry+44:ry+18;
                var splat=ui.Art(BigSplat,sx-ui.Wide(BigSplat,s)/2,sy-s/2,ui.Wide(BigSplat,s),s,k==0?Color.Lerp(mine,Color.white,.35f):Gold);
                if(splat) splat.rectTransform.localRotation=Quaternion.Euler(0,0,k*130);
            }
            string key=ui.Has("ribbon_white")?"ribbon_white":won || draw?"ribbon_team":"ribbon_team_lose";
            var shade=ui.Art(key,rx+9,ry+11,rw,rh,Shade);
            var band=key=="ribbon_white"?ui.Art(key,rx,ry,rw,rh,sash):ui.Art(key,rx,ry,rw,rh,null,sash,sash);
            var word=ui.Title(rx,ry-8,rw,rh+16,verdict,won?62:52,Paper,MiddleCenter,5.5f,RibbonTilt(rh/118f*610,rh),.18f);
            Scale(new Vector3(slam,slam,1),shade,band,word);
            ui.fade=1;
        }
        float tapeY=ry+rh+4;
        ui.Art("tape_dark",rx+rw-sw+70+5+enter,tapeY+7,sw,38,Shade);
        ui.Art("tape_dark",rx+rw-sw+70+enter,tapeY,sw,38);
        ui.Title(rx+rw-sw+70+enter,tapeY,sw,38,where,16,Lime,MiddleCenter,1.6f,TapeTilt(sw,38));

        Pilot best=null;int merit=-1;
        System.Span<int> top=stackalloc int[4],peak=stackalloc int[4];
        top.Fill(-1);peak.Clear();
        for(int i=0;i<crew.Count;i++) {
            var p=crew[i];
            if(p.left) continue;
            int score=p.points/144+30*p.outs+15*p.assists;
            if(score>merit) {best=p;merit=score;}
            for(int k=0;k<4;k++) {
                int v=k==0?p.points:k==1?p.outs:k==2?p.assists:p.uses;
                if(v>peak[k]) {peak[k]=v;top[k]=i;}
            }
        }
        for(int i=0;i<2;i++) {
            float x=416+i*404+enter;
            TeamTape(x+60,190,i+1,17);
            ui.Label(x+190,198,66,28,L("칠 ㎡","Area"),15,Soft);
            ui.Label(x+254,198,48,28,L("처치","KO"),15,Soft);
            ui.Label(x+298,198,48,28,L("도움","AST"),15,Soft);
            ui.Label(x+342,198,48,28,L("특수","SP"),15,Soft);
        }
        int rowsA=0,rowsB=0;
        for(int i=0;i<crew.Count;i++) {
            var p=crew[i];
            float land=OutCubic((age-RowsAt-.05f*(rowsA+rowsB))/.24f);
            float x=416+(p.team-1)*404+(p.team==1?-28:28)*(1-land),y=230+(p.team==1?rowsA++:rowsB++)*54;
            ui.fade=land;
            if(land<=0) continue;
            bool self=p==me && !Spectating,star=p==best;
            if(land>=.99f && (self || star)) ui.Box(x-5,y-5,398,58,self?Lime:Gold);
            ui.Box(x,y,388,48,star?new Color32(74,58,16,255):new Color32(36,36,42,255));
            ui.Art("squid",x+7,y+5,41,38,null,ColorOf(p.team));
            bool bot=p.name.EndsWith(" · CPU");
            string shown=bot?p.name.Substring(0,p.name.Length-6):p.name;
            bool note=star || p.left;
            var name=ui.Title(x+56,y+(note?-3:3),bot?82:132,40,shown,20,self?Lime:Paper,MiddleLeft,1.8f);
            Fit(name,13);
            if(bot) {
                float nw=Mathf.Min(82,ui.Measure(shown,20,true)+10),cy=y+(note?8:14);
                ui.Rect(x+56+nw-2,cy-2,40,22,Color.black,-4);
                ui.Rect(x+56+nw,cy,36,18,new Color32(70,70,80,255),-4);
                ui.Title(x+56+nw,cy-2,36,22,"CPU",12,Paper,MiddleCenter,0,-4);
            }
            if(star) {
                float pop=OutBack((age-AwardsAt)/.3f),beat=Mathf.Max(0,pop);
                var rim=ui.Art("crown",x-13,y-17,46,33,Color.black);
                var crown=ui.Art("crown",x-10,y-14,40,27);
                Scale(new Vector3(beat,beat,1),crown,rim);
                if(crown) crown.rectTransform.localRotation=rim.rectTransform.localRotation=Quaternion.Euler(0,0,16);
            }
            if(note) ui.Title(x+57,y+25,110,22,p.left?L("이탈","LEFT"):"MVP",14,star?Gold:Soft,MiddleLeft,1.6f);
            ui.Title(x+188,y,66,48,(p.points/144f).ToString("0.0"),21,Paper,MiddleCenter,2);
            // Zero counts recede so the numbers that happened stand out.
            void Stat(float sx,int v) {if(v==0) ui.Label(x+sx,y,48,48,"0",19,new Color(1,1,1,.36f));else ui.Title(x+sx,y,48,48,v.ToString(),21,Paper,MiddleCenter,2);}
            Stat(254,p.outs);Stat(298,p.assists);Stat(342,p.uses);
        }
        ui.fade=1;

        for(int k=0;k<4;k++) {
            float t=age-AwardsAt-.13f*k,x=416+k*201,y=462;
            ui.Box(x,y,189,92,new Color32(32,32,37,255));
            if(top[k]<0 || t<0) continue;
            var p=crew[top[k]];
            string art=k==0?"award_paint":k==1?"award_ko":k==2?"award_help":"award_rain";
            string title=k==0?L("최다 칠","Most paint"):k==1?L("최다 처치","Most splats"):k==2?L("최다 도움","Most assists"):L("최다 스페셜","Most specials");
            float land=OutBack(t/.3f),drop=calm?1:Mathf.LerpUnclamped(2.2f,1,land);
            ui.fade=Mathf.Clamp01(t/.08f);
            ui.Rect(x+8,y+82,173,5,ColorOf(p.team));
            var medal=ui.Art(art,x+3,y-9,82,96);
            if(medal) {
                Scale(new Vector3(drop,drop,1),medal);
                medal.rectTransform.localRotation=Quaternion.Euler(0,0,calm?0:-24*(1-Mathf.Clamp01(t/.3f))+2.5f*Mathf.Sin(age*2+k));
            }
            ui.Label(x+86,y+6,100,22,title,14,Soft,MiddleLeft);
            var name=ui.Title(x+86,y+25,98,30,Short(p.name),20,p==me && !Spectating?Lime:Paper,MiddleLeft,1.8f);
            Fit(name,13);
            string value=k==0?(peak[k]/144f).ToString("0.0")+" ㎡":peak[k]+L("회","");
            ui.Title(x+86,y+52,98,26,value,17,Gold,MiddleLeft,1.6f);
        }
        ui.fade=1;
        return true;
    }
}
