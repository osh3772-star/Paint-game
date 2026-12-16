using UnityEngine;
public partial class Drift {
    void DrawHUD() {
        if(phase==Phase.Score) {Results();return;}
        if(opened && me.Alive && phase==Phase.Live) {MapPanel();return;}
        TeamOverlay();
        ui.Box(978,623,250,57,Navy);
        ui.Box(989,661,228*me.meter,9,Lime);
        ui.Label(978,623,250,38,me.meter>=1?L("Q   소나기 준비","Q   READY"):$"SP    {me.meter*100:F0}%",19,Paper);
        if(me.charge>0) ui.Box(596,395,88*me.charge,6,Lime);
        float t=phase==Phase.Live?remaining:phase==Phase.Countdown?cfg.duration:0;
        ui.Box(532,14,216,68,Navy);
        ui.Label(532,13,216,49,practice?L("연습","PRACTICE"):$"{(int)t/60}:{(int)t%60:00}",36,t<=10?Lime:Color.white);
        ui.Label(532,53,216,24,$"{field.Percent(1):0.00}%   /   {field.Percent(2):0.00}%",16,Color.white);
        foreach(var p in crew) {
            int x=p.team==1?360+(p.id/2)*41:884-(p.id/2)*41;
            ui.Box(x,21,33,33,Navy);
            ui.Box(x+4,25,25,25,p.Alive && !p.left?ColorOf(p.team):Color.grey);
            ui.Label(x,21,33,33,p.Alive?(p==me?"P":""):"×",18,Color.white);
        }
        ui.Label(600,320,80,80,me.hit>0?"×":"+",me.hit>0?57:36,me.hit>0?Lime:Navy);
        if(me.hp<100) {
            Color c=ColorOf(3-me.team);c.a=.7f;
            float w=(100-me.hp)*.18f+3;
            ui.Box(0,0,w,720,c);ui.Box(1280-w,0,w,720,c);ui.Box(0,0,1280,w,c);ui.Box(0,720-w,1280,w,c);
        }
        ui.Box(44,623,244,57,Navy);
        ui.Box(53,661,226*me.tank/cfg.capacity,9,ColorOf(me.team));
        ui.Label(52,623,220,36,me.tank<cfg.kits[me.kit].cost?"잉크 부족  /  잠수":$"INK    {me.tank:F0}    /    {me.hp:F0} HP",19,Color.white);
        if(phase==Phase.Countdown || phase==Phase.End || !me.Alive || noticeTime>0) {
            string msg=phase==Phase.Countdown?Mathf.CeilToInt(remaining).ToString():phase==Phase.End?"TIME UP":!me.Alive?$"복귀까지  {me.dead:0.0}":notice;
            ui.Box(422,130,436,70,Navy);ui.Label(422,130,436,70,msg,36,Lime);
        }
    }
    void Results() {
        int lead=field.count[me.team]-field.count[3-me.team];
        ui.Box(76,54,1128,526,Glass);
        string win=lead==0?L("무승부","Draw"):lead>0?L("승리","Victory"):L("패배","Defeat");
        ui.Label(112,74,530,72,win,49,Lime,TextAnchor.MiddleLeft);
        ui.Label(642,80,515,60,$"{field.Percent(1):0.00}%    /    {field.Percent(2):0.00}%",38,Paper,TextAnchor.MiddleRight);
        ui.Box(112,155,1056,15,Slate);
        float a=field.Percent(1)*10.56f,b=field.Percent(2)*10.56f;
        ui.Box(112,155,a,15,field.a);ui.Box(1168-b,155,b,15,field.b);
        Pilot best=null;int merit=-1;
        foreach(var p in crew) {
            int score=p.points/144+30*p.outs+15*p.assists;
            if(!p.left && score>merit) {best=p;merit=score;}
        }
        int[] rows=new int[3];
        for(int i=0;i<2;i++) {
            float x=112+i*540;
            ui.Label(x,195,516,41,i==0?"TEAM A":"TEAM B",20,Paper,TextAnchor.MiddleLeft);
            ui.Label(x,195,502,41,L("칠 면적       처치     도움     특수","Area       KO      AST      SP"),16,Soft,TextAnchor.MiddleRight);
        }
        foreach(var p in crew) {
            float x=112+(p.team-1)*540,y=243+rows[p.team]++*72;
            ui.Box(x,y,516,64,Slate);
            ui.Box(x,y,7,64,ColorOf(p.team));
            ui.Label(x+20,y,232,64,p.name,20,p==me?Lime:Paper,TextAnchor.MiddleLeft);
            if(p==best || p.left) ui.Label(x+155,y,84,64,p.left?L("이탈","LEFT"):"MVP",15,Lime);
            ui.Label(x+235,y,77,64,(p.points/144f).ToString("0.0"),19,Paper);
            ui.Label(x+318,y,58,64,p.outs.ToString(),20,Paper);
            ui.Label(x+383,y,58,64,p.assists.ToString(),20,Paper);
            ui.Label(x+446,y,58,64,p.uses.ToString(),20,Paper);
        }
    }
}
