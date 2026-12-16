using UnityEngine;
using UnityEngine.InputSystem;

public enum Page {Title,Main,Connect,Room,Sync,Play,Name,Kit}
public partial class Drift {
    Page page;
    string nick="Pilot",join="",problem;
    int focus;
    public void LocalGame() {page=Page.Play;StartRound();}
    async void OpenRoom(bool host) {
        page=Page.Connect;
        var l=new Link{nick=nick};
        await l.Open(host,join);
        if(l.error!=null) {problem=l.error;page=Page.Main;return;}
        Probe(l);
    }
    async void Leave() {
        page=Page.Connect;
        if(link!=null) {var l=link;link=null;await l.Close();}
        page=Page.Main;
    }
    void Menus() {
        if(link?.error!=null) {problem=link.error;Leave();return;}
        var k=Keyboard.current;var pad=Gamepad.current;
        bool ok=k?.enterKey.wasPressedThisFrame==true || pad?.buttonSouth.wasPressedThisFrame==true;
        if(page==Page.Play) {
            if(Online) {
                ui.Label(980,20,260,36,$"{link.Rtt} ms   {link.kbps/1024f:F1} KB/s",18,Navy);
                if(Host && phase==Phase.Score && ok) LobbyAgain();
            }
            if(Curtain.Back) Leave();
            return;
        }
        if(Curtain.Back && page!=Page.Connect) {Leave();return;}
        ui.Box(90,64,1100,592,Navy);
        ui.Label(100,90,1080,80,"JELLY DRIFT",52,Lime);
        ui.Label(140,590,1000,44,problem??"ENTER  /  선택",19,Color.white);
        switch(page) {
            case Page.Title:
                ui.Label(100,240,1080,70,"시작하려면 키를 누르세요",28,Color.white);
                if(ok || k?.anyKey.wasPressedThisFrame==true) page=Page.Name;
                break;
            case Page.Name:
                ui.Label(100,240,1080,70,"이름    "+nick,28,Color.white);
                nick=Type(nick,12);
                if(ok && nick.Length>0) page=Page.Main;
                break;
            case Page.Main:
                if(k?.downArrowKey.wasPressedThisFrame==true) focus=(focus+1)%4;
                if(k?.upArrowKey.wasPressedThisFrame==true) focus=(focus+3)%4;
                join=Type(join,8);
                string[] list={"방 만들기","코드 참가    "+join,"장비 선택","끝내기"};
                for(int i=0;i<4;i++) ui.Label(100,220+i*70,1080,60,list[i],30,i==focus?Lime:Color.white);
                if(ok) {
                    if(focus<2) OpenRoom(focus==0);
                    if(focus==2) page=Page.Kit;
                    if(focus==3) Application.Quit();
                }
                break;
            case Page.Kit:
                ui.Label(100,240,1080,70,cfg.kits[0].title,28,Color.white);
                if(ok) page=Page.Main;
                break;
            case Page.Room:
                ui.Label(100,166,1080,46,"CODE   "+link.code,24,Lime);
                foreach(var s in link.seats) if(s!=null)
                    ui.Label(150+s.id%2*480,235+s.id/2*48,480,44,s.name+(s.id==0?" HOST":s.ready?" READY":""),23,Color.white);
                ui.Label(150,510,980,50,Host?"모두 준비 후 시작":"준비",24,Lime);
                if(ok && Host && Startable()) BeginMatch();
                else if(ok && !Host && link.local>=0) link.Write(Op.Ready,w=>w.Write(!link.seats[link.local].ready));
                break;
            default:ui.Label(100,240,1080,70,"연결 중",28,Color.white);break;
        }
    }
    string typed="";
    void OnEnable() {if(Keyboard.current!=null) Keyboard.current.onTextInput+=Key;}
    void OnDisable() {if(Keyboard.current!=null) Keyboard.current.onTextInput-=Key;}
    void Key(char c) {if(!char.IsControl(c)) typed+=c;}
    string Type(string input,int max) {
        if(Keyboard.current?.backspaceKey.wasPressedThisFrame==true && input.Length>0) input=input[..^1];
        input+=typed;typed="";
        return input.Length>max?input[..max]:input;
    }
}
