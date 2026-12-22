using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.TextAnchor;

public partial class Drift {
    static readonly Color Ink=new Color32(13,13,16,255), Lagoon=new Color32(28,224,255,255),
        Amber=new Color32(255,190,30,255), Orchid=new Color32(255,52,150,255);
    readonly Texture2D[] artCards=new Texture2D[3];
    Texture2D CardArt(int i) {
        if(!artCards[i]) artCards[i]=Resources.Load<Texture2D>("Covers/"+(i==0?"Match":i==1?"Campaign":"Shore"));
        return artCards[i];
    }
    void Backdrop(Color accentColor) {
        float fade=ui.fade;ui.fade=1;
        bool decor=ui.Has("halftone") && ui.Has("splat_team");
        ui.Rect(-2600,-1600,6500,3900,decor?new Color32(24,24,28,255):Ink);
        ui.fade=fade;
        if(decor) {
            float l=ui.Left,r=ui.Right,b=ui.Bottom,drift=calm?0:Now*9%1600;
            ui.Art("halftone",r-420,ui.Top-120,560,560,new Color(1,1,1,.07f));
            ui.Art("halftone",l-160,380,420,420,new Color(1,1,1,.04f));
            if(ui.Has("wave_crest")) {
                for(float x=l-drift;x<r;x+=1600) ui.Art("wave_crest",x,b-250,1601,200,new Color32(33,33,40,255));
                ui.Rect(l-4,b-52,r-l+8,60,new Color32(33,33,40,255));
                for(float x=l-1600+drift*.6f;x<r;x+=1600) ui.Art("wave_crest",x,b-176,1601,150,new Color32(42,42,51,255));
                ui.Rect(l-4,b-28,r-l+8,40,new Color32(42,42,51,255));
            }
            float land=PageAge<.4f?Mathf.LerpUnclamped(.6f,1,OutBack(PageAge/.34f)):1,s=220*land,w=ui.Wide(BigSplat,s);
            ui.Art(BigSplat,2-w*.5f,4-s*.5f,w,s,accentColor);

            return;
        }
        ui.Circle(1085,-79,386,Navy);
        ui.Circle(1085,-79,366,Ink);
        ui.Circle(203,804,364,Navy);
        ui.Circle(203,804,347,Ink);
        for(int j=0;j<9;j++) ui.Rect(1150+j*17,0,8,90,Slate,-27);
        // Mood decals from the sheets: halftone in the corner, faint ink splats.
        Color dots=accentColor;dots.a=.2f;
        ui.Art("halftone",930,-30,380,380,dots);
        Color ink=accentColor;ink.a=.13f;
        ui.Art("splat_team",-70,470,300,250,ink);
        ui.Art("splat_team",1000,560,200,166,ink);
        ui.Rect(0,0,1280,7,accentColor);
    }
    void Headline(string label,string kicker,Color tint) {
        if(!Tape(64,32,62,label,32,tint,840)) {
            ui.Rect(68,47,7,59,tint);
            ui.Label(93,35,810,56,label,34,Paper,MiddleLeft);
        }
        if(ui.Has("box")) ui.Title(98,94,743,25,kicker,15,tint,MiddleLeft,1.8f);
        else ui.Label(95,85,743,25,kicker,15,tint,MiddleLeft);
    }
    void Footer(string msg=null,string side=null) {
        if(PromptBar(msg,true,side)) return;
        bool pad=Gamepad.current!=null;
        if(ui.Has("box")) ui.Rect(-20,650,1320,80,new Color(0,0,0,.72f));
        else ui.Rect(68,647,1144,2,Slate);
        if(msg!=null || !PadHints(70,661,33,17,Paper)) ui.Label(68,654,786,47,msg??(pad?L("십자키   이동       A   선택       B   뒤로","D-PAD   Move       A   Select       B   Back"):
            L("방향키   이동       ENTER   선택       ESC   뒤로","ARROWS   Move       ENTER   Select       ESC   Back")),17,Soft,MiddleLeft);
        ui.Label(869,654,343,47,L("비공식 팬 프로젝트","UNOFFICIAL FAN PROJECT")+"    /    "+Application.version,15,Soft,MiddleRight);
    }
    bool Hover(int id,float x,float y,float w,float h) {
        bool over=pointer.x>=x && pointer.x<x+w && pointer.y>=y && pointer.y<y+h;
        if(over && (clicked || (pointer-lastPointer).sqrMagnitude>1)) focus=id;
        bool fire=over && clicked || focus==id && accept;
        if(fire) pressed=over && clicked?pointer:new Vector2(x+w/2,y+h/2);
        return fire;
    }
    void Hub() {
        optionsLast=8;
        Backdrop(Lime);
        Headline(L("게임 선택","Choose a game"),"SPLATOON    /    4 + RAIDERS",Lime);
        if(ui.Has("nameplate_avatar")) {
            // Player nameplate: squid in the ring, name on the band.
            const float px=948,py=36,ph=72;
            float pw=ui.Wide("nameplate_avatar",ph);
            ui.Art("nameplate_avatar",px+6,py+8,pw,ph,Shade);
            // The chrome plate is darkened to the panels' graphite so it is not the one metal object on screen.
            ui.Art("nameplate_avatar",px,py,pw,ph,new Color(.42f,.42f,.47f));
            ui.Art("squid",px+ph*.13f,py+ph*.2f,ph*.6f,ph*.56f,null,Tint(1));
            ui.Title(px+pw*.27f,py+ph*.3f,pw*.6f,ph*.36f,nick,22,Paper,MiddleLeft,2);
        } else {
            if(!ui.Art("squid",919,56,46,43,null,Tint(1))) {ui.Circle(942,77,19,Tint(1));ui.Circle(954,69,6,Paper);}
            ui.Label(977,49,220,51,nick,24,Paper,MiddleLeft);
        }
        for(int i=0;i<2;i++) {
            float x=68+i*590;
            bool expedition=i==1;
            if(Hover(i,x,144,554,402)) action=()=>Go(expedition?Page.Chart:Page.Main);
            bool hot=focus==i;
            bool art=ui.Has("box");
            float up=hot?OutBack((Now-focusAt)/.26f):0,y=art?151-7*up:hot?134:148;
            Color pop=expedition?Lagoon:Lime;
            if(art) ui.Box(x+11,y+11+9*up,554,390,Shade);
            else ui.Box(x+3,y+8,554,390,Color.black);
            if(art) ui.Box(x-7,y-7,568,403,hot?pop:Slate);
            else ui.Box(x-4,y-4,562,397,hot?pop:Slate);
            ui.Box(x,y,554,389,Navy);
            var cover=ui.Picture(x+9,y+10,536,237,CardArt(i));
            float zoom=1-.045f*up,sway=calm?0:.5f*Mathf.Sin(Now*.6f)*up;
            cover.uvRect=new Rect((1-zoom)*(.5f+sway),(1-zoom)*.5f,zoom,zoom);
            if(!hot) cover.color=new Color(.7f,.74f,.8f,ui.fade);
            if(art && ui.Has("wave_white")) {
                // The art's bottom edge breaks into an ink wave: a mode-colour crest, then the card body swallowing it.
                ui.Art("wave_white",x+9,y+196,536,58,pop);
                ui.Art("wave_white",x+9,y+204,536,54,Navy);
                ui.Rect(x+9,y+246,536,4,Navy);
            } else ui.Rect(x+9,y+242,536,5,pop);
            string chip=expedition?"01  /  SOLO":"4 vs 4  /  TEAM";
            if(art && ui.Has("tape_dark")) {
                float cw=ui.Measure(chip,16,true)+64;
                ui.Art("tape_dark",x-14+5,y+16+7,cw,46,Shade);
                ui.Art("tape_dark",x-14,y+16,cw,46);
                ui.Title(x-14,y+16,cw,46,chip,16,pop,MiddleCenter,1.6f,2.5f);
            } else {
                ui.Box(x+21,y+26,138,37,Glass);
                ui.Label(x+21,y+25,138,37,chip,15,pop);
            }
            ui.Title(x+26,y+258,463,57,expedition?L("스플래툰 레이더스","Splatoon Raiders"):L("스플래툰 4","Splatoon 4"),34,Paper,MiddleLeft,3);
            ui.Label(x+28,y+312,450,32,expedition?L("탐사편    /    사라진 항로","Expedition    /    The Lost Passage"):L("대전편    /    항구 리그","Battle    /    Harbor League"),19,pop,MiddleLeft);
            string detail=expedition?
                (logbook.cleared==0?L("피코와 함께 여섯 섬의 신호를 되찾아요.","Restore signals across six islands with Pico."):
                L("탐사 완료  ","Islands cleared  ")+logbook.cleared+" / 6     "+L("항로 조각  ","Stars  ")+logbook.Stars+" / 18"):
                L("온라인 · LAN · 봇 대전 · 연습장","Online · LAN · Bots · Practice");
            ui.Label(x+28,y+342,460,32,detail,17,Soft,MiddleLeft);
            if(art && ui.Has("button_focus")) {
                // Only the focused card shows its start button.
                // Both cards keep their start slot; it lights up on the focused one.
                if(hot) {
                    var go=ui.Art("button_focus",x+392,y+296,140,52);
                    var word=ui.Title(x+392,y+295,140,52,L("시작  ▶","GO  ▶"),18,Ink,MiddleCenter,0);
                    float k=1+.1f*Wobble(Now-focusAt)+(calm?0:.018f*Mathf.Sin(Now*5));Scale(new Vector3(k,k,1),go,word);
                } else {
                    ui.Art("row",x+392,y+296,140,52,new Color32(60,60,68,255));
                    ui.Title(x+392,y+295,140,52,L("시작  ▶","GO  ▶"),18,Soft,MiddleCenter,0);
                }
            } else {
                ui.Circle(x+496,y+323,30,hot?pop:Slate);
                ui.Label(x+465,y+287,62,68,"→",31,hot?Ink:Paper);
            }
        }
        // The Raiders card's own accent: a cyan splat over its lower-right corner, in front of the frame.
        if(ui.Has("box")) ui.Art(BigSplat,1172,486,ui.Wide(BigSplat,92),92,Lagoon);
        string[] tabs={L("장비","Loadout"),L("꾸미기","Style"),L("기록","Journal"),L("설정","Options"),L("제작 정보","Credits"),L("게임 종료","Exit")};
        // Each tab carries a sheet icon at its left; exit keeps none so it reads apart from the others.
        string[] glyphs={"icon_squid","icon_style","icon_scroll","icon_gear","icon_rosette","icon_exit"};
        for(int i=0;i<tabs.Length;i++) {
            if(!ui.Has(glyphs[i]) || !ui.Has("box")) continue;
            float gx=68+i*192+18,gy=567+12,gs=33,gw=ui.Wide(glyphs[i],gs);
            tabIcons[i]=(glyphs[i],gx,gy,gw,gs);
        }
        for(int i=0;i<tabs.Length;i++) if(TabWithIcon(i,tabs[i])) {
            int pick=i;
            action=()=>{switch(pick) {
                case 0:Choose(Page.Kit);break;
                case 1:Choose(Page.Style);break;
                case 2:Go(Page.Journal);break;
                case 3:OpenSettings();break;
                case 4:Go(Page.Credits);break;
                case 5:Application.Quit();break;
            }};
        }
        Footer();
    }
    void Credits() {
        Backdrop(Lime);
        Headline(L("제작 정보","Credits"),"SPLATOON    /    4 + RAIDERS    /    "+Application.version,Lime);
        bool art=ui.Has("box") && ui.Has("icon_squid") && ui.Has("splat_team");
        // With the art, the list narrows and a key-art block (pink splat, squid, edition tape) takes the right side.
        Sheet(68,143,art?842:1144,399,Navy);
        if(art) {
            Sheet(938,143,274,399,Navy);
            ui.Art(BigSplat,958,190,ui.Wide(BigSplat,230),230,Orchid);
            float bob=4*Mathf.Sin(Now*2.2f);
            ui.Art("icon_squid",1000,220+bob,150,150);
            Tape(952,420,52,"FAN  EDITION",20,Orchid,240);
        }
        string[] headings={L("프로젝트","Project"),L("제작 도구","Production"),L("제공 자료","Supplied art"),L("동작 환경","Runtime")};
        string[] details={
            L("비공식 개인용 팬 프로젝트 · 항구 리그, 사라진 항로","Private fan project · Harbor League and The Lost Passage"),
            "Unity "+Application.unityVersion+"    /    Blender    /    SDL 3"+(ui.Has("icon_squid")?"\n":"    /    ")+"Netcode for GameObjects    /    Google Flow Music",
            L("모드 선택 그림은 이 게임에서 직접 찍은 장면입니다.","Mode art is captured in this game."),
            SystemInfo.graphicsDeviceName+"    /    "+SystemInfo.graphicsDeviceType+"    /    "+Screen.width+" × "+Screen.height};
        for(int i=0;i<4;i++) {
            // Rows sit on faint stripes so label and value read as one line.
            if(art && i%2==0) ui.Rect(84,156+i*79,810,70,new Color(1,1,1,.022f));
            if(ui.Has("box")) ui.Title(101,164+i*79,190,56,headings[i],20,Lime,MiddleLeft,1.8f);
            else ui.Label(101,164+i*79,190,56,headings[i],19,Lime,MiddleLeft);
            ui.Label(294,164+i*79,art?590:875,56,details[i],18,Paper,MiddleLeft).lineSpacing=1.1f;
        }
        ui.Label(101,476,1085,44,"Splatoon © Nintendo. This fan project is not affiliated with or endorsed by Nintendo.",17,Soft,MiddleLeft);
        optionsLast=1;
        if(Tile(0,art?910-282:68,570,282,54,L("돌아가기","Back"),20)) action=Back;
        Footer();
    }
}
