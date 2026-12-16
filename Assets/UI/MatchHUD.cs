using UnityEngine;
public partial class Drift {
    void DrawHUD() {
        if(phase==Phase.Score) {Results();return;}
        float t=phase==Phase.Live?remaining:phase==Phase.Countdown?cfg.duration:0;
        ui.Box(532,14,216,68,Navy);
        ui.Label(532,13,216,49,$"{(int)t/60}:{(int)t%60:00}",36,t<=10?Lime:Color.white);
        ui.Label(532,53,216,24,$"{field.Percent(1):0.00}%   /   {field.Percent(2):0.00}%",16,Color.white);
        foreach(var p in crew) {
            int x=p.team==1?360+(p.id/2)*41:884-(p.id/2)*41;
            ui.Box(x,21,33,33,Navy);
            ui.Box(x+4,25,25,25,p.Alive?ColorOf(p.team):Color.grey);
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
        ui.Box(240,140,800,440,Navy);
        ui.Label(240,180,800,84,lead==0?"무승부":lead>0?"승리":"패배",62,Lime);
        ui.Label(240,296,800,80,$"{field.Percent(1):0.00}%   /   {field.Percent(2):0.00}%",56,Color.white);
        ui.Label(240,477,800,56,"ENTER   /   한 판 더",24,Color.white);
    }
}
