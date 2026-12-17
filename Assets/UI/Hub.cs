using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.TextAnchor;

public partial class Drift {
    static readonly Color Ink=new Color32(11,17,33,255), Lagoon=new Color32(64,236,211,255),
        Amber=new Color32(255,197,58,255), Orchid=new Color32(182,161,255,255);
    readonly Texture2D[] artCards=new Texture2D[3];
    Texture2D CardArt(int i) {
        if(!artCards[i]) artCards[i]=Resources.Load<Texture2D>("Covers/"+(i==0?"Match":i==1?"Campaign":"Shore"));
        return artCards[i];
    }
    void Backdrop(Color accentColor) {
        float fade=ui.fade;ui.fade=1;
        ui.Rect(-2600,-1600,6500,3900,Ink);
        ui.fade=fade;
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
        ui.Label(95,85,743,25,kicker,15,tint,MiddleLeft);
    }
    void Footer(string msg=null) {
        bool pad=Gamepad.current!=null;
        ui.Rect(68,647,1144,2,Slate);
        if(msg!=null || !PadHints(70,661,33,17,Soft)) ui.Label(68,654,786,47,msg??(pad?L("십자키   이동       A   선택       B   뒤로","D-PAD   Move       A   Select       B   Back"):
            L("방향키   이동       ENTER   선택       ESC   뒤로","ARROWS   Move       ENTER   Select       ESC   Back")),17,Soft,MiddleLeft);
        ui.Label(869,654,343,47,L("비공식 팬 프로젝트","UNOFFICIAL FAN PROJECT")+"    /    "+Application.version,15,Soft,MiddleRight);
    }
    bool Hover(int id,float x,float y,float w,float h) {
        bool over=pointer.x>=x && pointer.x<x+w && pointer.y>=y && pointer.y<y+h;
        if(over && (clicked || (pointer-lastPointer).sqrMagnitude>1)) focus=id;
        return over && clicked || focus==id && accept;
    }
    void Hub() {
        optionsLast=8;
        Backdrop(Lime);
        Headline(L("게임 선택","Choose a game"),"SPLATOON    /    4 + RAIDERS",Lime);
        if(!ui.Art("squid",919,56,46,43,null,Tint(1))) {ui.Circle(942,77,19,Tint(1));ui.Circle(954,69,6,Paper);}
        ui.Label(977,49,220,51,nick,24,Paper,MiddleLeft);
        for(int i=0;i<2;i++) {
            float x=68+i*590;
            bool expedition=i==1;
            if(Hover(i,x,144,554,402)) action=()=>Go(expedition?Page.Chart:Page.Main);
            bool hot=focus==i;
            float y=hot?134:148;
            Color pop=expedition?Lagoon:Lime;
            ui.Box(x+3,y+8,554,390,Color.black);
            ui.Box(x-4,y-4,562,397,hot?pop:Slate);
            ui.Box(x,y,554,389,Navy);
            var art=ui.Picture(x+9,y+10,536,237,CardArt(i));
            art.uvRect=expedition?new Rect(.122f,.302f,.76f,.638f):new Rect(.02f,.432f,.851f,.565f);
            if(!hot) art.color=new Color(.79f,.84f,.9f,ui.fade);
            ui.Rect(x+9,y+242,536,5,pop);
            ui.Box(x+21,y+26,138,37,Glass);
            ui.Label(x+21,y+25,138,37,expedition?"01   /   SOLO":"4 vs 4   /   TEAM",15,pop);
            ui.Label(x+26,y+258,463,57,expedition?L("스플래툰 레이더스","Splatoon Raiders"):L("스플래툰 4","Splatoon 4"),34,Paper,MiddleLeft);
            ui.Label(x+28,y+312,450,32,expedition?L("탐사편    /    사라진 항로","Expedition    /    The Lost Passage"):L("대전편    /    항구 리그","Battle    /    Harbor League"),19,pop,MiddleLeft);
            string detail=expedition?
                (logbook.cleared==0?L("피코와 함께 여섯 섬의 신호를 되찾으세요.","Restore signals across six islands with Pico."):
                L("탐사 완료  ","Islands cleared  ")+logbook.cleared+" / 6     "+L("항로 조각  ","Stars  ")+logbook.Stars+" / 18"):
                L("온라인 · LAN · 봇 대전 · 연습장","Online · LAN · Bots · Practice");
            ui.Label(x+28,y+342,460,32,detail,16,Soft,MiddleLeft);
            ui.Circle(x+496,y+323,30,hot?pop:Slate);
            ui.Label(x+465,y+287,62,68,"→",31,hot?Ink:Paper);
        }
        string[] tabs={L("장비","Loadout"),L("꾸미기","Style"),L("기록","Journal"),L("설정","Options"),L("제작 정보","Credits"),L("게임 종료","Exit")};
        for(int i=0;i<tabs.Length;i++) if(Tile(i+2,68+i*192,567,184,57,tabs[i],20)) {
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
        Backdrop(Orchid);
        Headline(L("제작 정보","Credits"),"SPLATOON    /    4 + RAIDERS    /    "+Application.version,Orchid);
        Sheet(68,143,1144,399,Navy);
        string[] headings={L("프로젝트","Project"),L("제작 도구","Production"),L("제공 자료","Supplied art"),L("동작 환경","Runtime")};
        string[] details={
            L("비공식 개인용 팬 프로젝트 · 항구 리그, 사라진 항로","Private fan project · Harbor League and The Lost Passage"),
            "Unity "+Application.unityVersion+"    /    Blender    /    SDL 3    /    Netcode for GameObjects    /    Google Flow Music",
            L("모드 선택 그림은 작업 폴더의 Nintendo 참고 자료를 사용했습니다.","Mode art uses Nintendo reference images supplied in the project folder."),
            SystemInfo.graphicsDeviceName+"    /    "+SystemInfo.graphicsDeviceType+"    /    "+Screen.width+" × "+Screen.height};
        for(int i=0;i<4;i++) {
            ui.Label(101,164+i*79,190,56,headings[i],19,Orchid,MiddleLeft);
            ui.Label(294,164+i*79,875,56,details[i],18,Paper,MiddleLeft);
        }
        ui.Label(101,476,1085,44,"Splatoon © Nintendo. This fan project is not affiliated with or endorsed by Nintendo.",17,Soft,MiddleLeft);
        optionsLast=1;
        if(Tile(0,68,570,282,54,L("돌아가기","Back"),20)) action=Back;
        Footer();
    }
}
