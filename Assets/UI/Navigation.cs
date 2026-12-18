using System;
using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.TextAnchor;
public partial class Drift {
    void DrawPage() {
        switch(Shown) {
            case Page.Hub:Hub();return;
            case Page.Credits:Credits();return;
            case Page.Journal:Journal();return;
            case Page.HowTo:Guide();return;
            case Page.Chart:Itinerary();return;
            case Page.Brief:Briefing();return;
            case Page.Workshop:WorkshopMenu();return;
            case Page.Title:
                Title();
                break;
            case Page.Name:
                Panel(L("선수 등록","Registration"));
                Row(L("이름","Name"),()=>Edit(L("이름","Name"),nick,12,v=>nick=string.IsNullOrWhiteSpace(v)?"Pilot":v),nick);
                Row(L("입장하기","Enter"),()=>{prefs.nick=nick;Save();Go(Page.Hub);},null,null,true);
                break;
            case Page.Main:
                Panel(L("항구 리그   /   대전","Harbor League   /   Battle"),66,54,520,39,10);
                Group(L("온라인","ONLINE"),Lime);
                Row(L("방 만들기","Host a room"),()=>{localRoom=false;pwd="";Go(Page.Setup);});
                Row(L("코드로 참가","Join by code"),()=>{localRoom=false;targetId=null;pwd="";Go(Page.Join);});
                Row(L("공개 방 찾기","Browse rooms"),Browse);
                Group(L("오프라인","OFFLINE"),Lime);
                Row(L("연습장","Practice"),StartPractice);
                Row(L("혼자 대전","Solo match"),()=>Go(Page.Solo),"4  vs  4");
                Group(L("준비","GEAR UP"),Lime);
                Row(L("장비","Kits"),()=>Choose(Page.Kit),L(cfg.kits[prefs.kit].title,cfg.kits[prefs.kit].en));
                Row(L("꾸미기","Style"),()=>Choose(Page.Style));
                Row(L("설정","Options"),OpenSettings);
                Row(L("닉네임","Name"),()=>Edit(L("닉네임","Name"),nick,12,v=>{if(v.Length>0) {prefs.nick=nick=v;Save();}}),nick);
                Row(L("모드 선택","Switch game"),()=>Go(Page.Hub));
                string status=signIn?.IsFaulted==true?"OFFLINE":signIn?.IsCompletedSuccessfully==true?"ONLINE":"BATTLE";
                if(ui.Has("nameplate_avatar")) {
                    // The player's nameplate hangs top-right, clear of the character on the stage.
                    const float ph=70;float pw=ui.Wide("nameplate_avatar",ph),px=1232-pw,py=52;
                    ui.Art("nameplate_avatar",px+7,py+9,pw,ph,new Color(0,0,0,.85f));
                    ui.Art("nameplate_avatar",px,py,pw,ph);
                    ui.Art("squid",px+ph*.13f,py+ph*.2f,ph*.6f,ph*.56f,null,Tint(1));
                    ui.Title(px+pw*.27f,py+ph*.28f,pw*.62f,ph*.4f,nick+"   ·   "+L(cfg.kits[prefs.kit].title,cfg.kits[prefs.kit].en),18,Paper,TextAnchor.MiddleLeft,2);
                    if(ui.Has("tape_lime")) {
                        float sw=ui.Measure(status,14,true)+56;
                        ui.Art("tape_lime",px+30+4,py-22+6,sw,34,new Color(0,0,0,.85f));
                        ui.Art("tape_lime",px+30,py-22,sw,34);
                        ui.Title(px+30,py-22,sw,34,status,14,Ink,TextAnchor.MiddleCenter,0,TapeTilt(sw,34));
                    } else ui.Title(px+pw*.3f,py-24,pw*.6f,26,status,14,Lime,TextAnchor.MiddleLeft,1.6f);
                } else {
                    Sheet(771,625,393,49,Glass,"panel_soft");
                    ui.Title(776,626,383,44,status+"  /  "+nick,19,Lime,TextAnchor.MiddleCenter,2,2.5f);
                }
                break;
            case Page.Solo:
                Panel(L("혼자 대전","Solo match"),66,54,520,52,9,false);
                Row(L("경기 시작","Start match"),()=>{
                    cfg.duration=minutes*60;
                    practice=soloTest=false;
                    curtain.Go(LocalGame);
                },null,null,true);
                RulesRows();
                Row(L("장비","Kits"),()=>Choose(Page.Kit),L(cfg.kits[prefs.kit].title,cfg.kits[prefs.kit].en));
                ui.Box(94,531,463,96,Slate);
                Tape(78,512,40,L("규칙","Rules"),18,Lagoon,200);
                ui.Label(102,541,447,78,PlayHint(),18,Paper);
                break;
            case Page.Setup:
                Panel(L("방 만들기","New room"),66,54,520,46,10);
                Row(L("방 이름","Room name"),()=>Edit(L("방 이름","Room name"),roomName,20,v=>roomName=v.Length>0?v:"Drift Club"),roomName);
                Check(L("LAN 직접 연결","LAN only"),localRoom,()=>localRoom=!localRoom);
                if(!localRoom) {
                    Check(L("초대 전용","Unlisted"),hidden,()=>hidden=!hidden);
                    Password();
                }
                RulesRows();
                Row(L("방 열기","Create"),()=>OpenRoom(true),null,null,true);
                break;
            case Page.Join:
                Panel(L("참가","Join"));
                if(targetId==null) {
                    Check(L("LAN 직접 연결","LAN only"),localRoom,()=>{localRoom=!localRoom;join="";});
                    Row(localRoom?"IPv4":L("참가 코드","Join code"),()=>Edit(localRoom?"IPv4":L("참가 코드","Join code"),join,18,v=>join=v),join);
                }
                if(!localRoom) Password();
                Row(L("참가하기","Join room"),()=>OpenRoom(false,targetId),null,null,true);
                break;
            case Page.Browse:
                Panel(L("공개 대기실","Open rooms"),66,54,720);
                Row(L("새로고침","Refresh"),Browse);
                if(rooms!=null) foreach(var info in rooms) {
                    if(info.IsLocked || info.AvailableSlots<=0) continue;
                    Row(info.Name,()=>{targetId=info.Id;localRoom=false;pwd="";if(info.HasPassword) Go(Page.Join);else OpenRoom(false,info.Id);},
                        RoomListingDetails(info.HasPassword,info.MaxPlayers,info.AvailableSlots));
                }
                if(rowIndex==1) ui.Label(108,243,560,48,L("열린 방이 없습니다.","No rooms available."),22,Soft,MiddleLeft);
                break;
            case Page.Room:WaitingRoom();break;
            case Page.Members:
                Panel(L("참가자 관리","Manage players"));
                foreach(var s in link.seats) if(s!=null && s.id!=0) {
                    Row(s.name,()=>link.Kick(s),L("내보내기","Remove"));
                }
                Row(L("돌아가기","Back"),Back);
                break;
            case Page.Play:
                if(AtSea) {if(phase==Phase.Score) VoyageActions();return;}
                if(Online && phase==Phase.Live) ConnectionMeter();
                if(phase==Phase.Score) {
                    if(Host || !Online) {
                        optionsLast=2;
                        if(Tile(0,396,591,512,60,Online?L("대기실로","Return to room"):L("다시 플레이","Rematch"),21))
                            action=()=>{if(Host) LobbyAgain();else curtain.Go(LocalGame);};
                        if(Tile(1,924,591,304,60,L("나가기","Leave"),21)) action=()=>Leave();
                    } else {ui.Box(396,591,832,60,Glass);ui.Label(397,591,830,60,L("방장이 다음 경기를 준비 중입니다.    ESC · B  나가기","Waiting for the host.    ESC · B  Leave"),20,Paper);}
                }
                return;
            case Page.Pause:
                Scrim();
                Panel(AtSea?L("탐사 메뉴","Expedition"):L("경기 메뉴","Match menu"));
                Row(L("계속하기","Resume"),Back);
                if(AtSea) {
                    Row(L("탐사 안내","Field guide"),OpenGuide);
                    Row(L("섬 다시 시작","Retry island"),StartVoyage);
                }
                if(practice) Row(L("장비 바꾸기","Switch kit"),()=>Choose(Page.Kit));
                Row(L("설정","Options"),OpenSettings);
                Row(L("나가기","Leave"),()=>Leave());
                if(Online) ui.Label(100,440,460,50,L("온라인 경기는 계속 진행됩니다.","Online play continues."),18,Lime);
                break;
            case Page.Style:Style();break;
            case Page.Kit:Kits();break;
            case Page.Settings:Settings();break;
            case Page.Input:KeyboardPanel();break;
            case Page.Message:
                Scrim();
                if(ui.Has("box")) {
                    Sheet(330,236,620,250,Glass);
                    Tape(306,210,58,L("알림","Notice"),26,Orchid,300);
                    ui.Label(350,280,580,100,problem,22,Paper);
                    if(Tile(0,490,396,300,62,L("확인","OK"),22,false,false,true)) action=Back;
                } else {
                    Sheet(223,207,834,306,Glass);ui.Label(241,242,798,106,problem,23,Paper);
                    if(Tile(0,384,382,512,65,L("확인","OK"),23)) action=Back;
                }
                break;
            default:
                Sheet(390,305,500,110,Glass,"panel_soft");ui.Label(390,305,500,110,rejoining?L("다시 연결하는 중","Reconnecting"):needsField?L("칠한 구역 동기화 중","Syncing paint"):Shown==Page.Sync?L("경기장 준비 중","Loading arena"):L("연결 중","Connecting"),28,Lime);
                break;
        }
        if(Shown!=Page.Title && !(Shown==Page.Input && ui.Has("box"))) {
            if(!PromptBar(null,false)) {
            ui.Box(64,672,524,38,Navy);
            if(!PadHints(70,677,34,16,Paper)) ui.Label(71,671,510,37,Gamepad.current!=null?L("십자키  이동       A  선택       B  뒤로","D-PAD  Move       A  Select       B  Back"):
                L("방향키  이동      ENTER  선택      ESC  뒤로","ARROWS  Move      ENTER  Select      ESC  Back"),16,Paper);
            }
        }
    }
    // The query reports access and seats, but not the host's selected rule.
    string RoomListingDetails(bool hasPassword,int capacity,int available) =>
        (hasPassword?L("비밀번호 필요","Password required"):L("비밀번호 없음","No password"))+"    "+(capacity-available)+"/"+capacity;
    void ConnectionMeter() {
        int ping=(int)link.Rtt;
        float top=ClockSkinned?78:24;
        ui.Box(999,top,244,47,Glass);
        for(int i=0;i<4;i++) {
            int h=7+5*i;
            ui.Box(1013+i*7,top+34-h,5,h,(ping>225?1:ping>150?2:ping>80?3:4)>i?(ping<=150?Lime:field.a):Slate);
        }
        ui.Label(1046,top,188,47,$"{ping} ms    {link.kbps/1024f:0.0} KB/s",16,Paper);
    }
    void Title() {
        float t=Time.unscaledTime;
        int k=Mathf.FloorToInt(t*7);
        if(k!=titleStroke) {
            titleStroke=k;
            var f=field.faces[0];
            field.Splat(f,f.Point(f.w*(.5f+.32f*Mathf.Sin(t*.9f)),f.h*(.5f+.26f*Mathf.Cos(t*1.8f))),1+(k/22)%2,2.3f);
        }
        float bob=Mathf.Sin(t*2.6f)*5;
        if(!TitleArt(bob,t)) TitlePlain(bob,t);
        if(Keyboard.current?.anyKey.wasPressedThisFrame==true || accept || clicked ||
            Gamepad.current?.startButton.wasPressedThisFrame==true) action=()=>Go(string.IsNullOrEmpty(prefs.nick)?Page.Name:Page.Hub);
    }
    void TitlePlain(float bob,float t) {
        ui.Circle(293,336,252,Glass);
        for(int j=0;j<14;j++) {
            float a=j*2.14f;
            float r=250+22*Mathf.Sin(j+3.5f*t);
            float rad=9+(1+Mathf.Sin(j*1.7f+t*3))*13;
            ui.Circle(300+Mathf.Cos(a)*r,336+Mathf.Sin(a)*r,rad,j%4==0?Lime:Navy);
        }
        ui.Circle(505,441,73,field.a);
        ui.Circle(83,283,65,field.b);
        ui.Stamp(61,127+bob,466,64,"FAN   EDITION",24,Lime,8);
        for(int i=0;i<2;i++) {
            string word=i==0?"JELLY":"DRIFT";
            float x=37+17*i,y=179+i*92+bob;int size=i==0?102:83;
            for(int j=0;j<12;j++) {
                float angle=j*Mathf.PI/6;
                ui.Stamp(x+Mathf.Cos(angle)*8,y+Mathf.Sin(angle)*8+4,520,155,word,size,Navy,8);
            }
            ui.Stamp(x,y+6,520,155,word,size,i==0?field.b:field.a,8);
            ui.Stamp(x,y,520,155,word,size,i==0?Paper:Lime,8);
        }
        ui.Box(107,527,395,69,Navy);
        ui.Box(107,521+bob*.28f,395,66,Lime);
        ui.Label(108,521+bob*.28f,392,66,L("아무 키나 눌러 시작","PRESS ANY KEY"),23,Navy);
        ui.Box(110,636,388,38,Navy);
        ui.Label(84,635,440,40,L("비공식 팬 프로젝트","UNOFFICIAL FAN PROJECT")+"    /    "+Application.version,15,Paper);
    }
    int titleStroke=-1;
    void Password()=>Row(L("비밀번호","Password"),()=>Edit(L("비밀번호","Password"),pwd,64,v=>pwd=v),pwd.Length==0?L("없음","None"):"••••••••");
    void RulesRows() {
        Choice(L("경기 방식","Rules"),ModeName,d=>{rule=(Rule)Wrap((int)rule+d,3);UpdateRules();});
        Choice(L("경기장","Map"),MapName(mapIndex),d=>{mapIndex=Wrap(mapIndex+d,4);UpdateRules();});
        Choice(L("제한 시간","Minutes"),minutes+L("분"," min"),d=>{minutes=1+Wrap(minutes-1+d,5);UpdateRules();});
        Choice(L("색 조합","Colors"),PaletteName(accent),d=>{accent=Wrap(accent+d,5);UpdateRules();},Tint(1),Tint(2));
        if(Shown==Page.Setup || Shown==Page.Room) Check(L("빈자리 봇 채우기","Fill with bots"),fillSeats,()=>{fillSeats=!fillSeats;UpdateRules();});
    }
    string PaletteName(int p)=>new[]{L("귤과 바다","Citrus"),L("딸기와 민트","Mint"),L("레몬과 포도","Lemon"),L("색각 보조","Accessible"),L("산호와 청록","Lagoon")}[p];
    void UpdateRules() {
        field.Colors(Tint(1),Tint(2));
        if(!Host) return;
        link.map=mapIndex;link.minutes=minutes;link.accent=accent;link.rule=(int)rule;link.withBots=fillSeats;
        foreach(var s in link.seats) if(s!=null) s.ready=false;
        link.Roster();
    }
    void UpdateSeat(int team=-1) {
        Save();
        if(!Online || link.local<0 || link.playing) return;
        var seat=link.seats[link.local];
        if(team<0) team=seat.team;
        if(Host) link.Change(seat,team,prefs.kit,prefs.look);
        else link.Write(Op.Change,w=>{w.Write((byte)team);w.Write((byte)prefs.kit);w.Write(prefs.look);});
    }
    void WaitingRoom() {
        if(link.local<0) {ui.Label(300,300,680,120,L("좌석 배정 중","Assigning seats"),28,Paper);return;}
        var mine=link.seats[link.local];
        accent=link.accent;mapIndex=link.map;minutes=link.minutes;rule=(Rule)link.rule;fillSeats=link.withBots;
        Panel(L("대기실","Lobby"),58,52,402,42,11);
        if(Host) Row(Startable()?L("경기 시작","Start"):L("상대와 준비를 기다리는 중","Waiting for players"),()=>{if(Startable()) BeginMatch();});
        else if(mine.team>0) Row(mine.ready?L("준비 취소","Unready"):L("준비 완료","Ready"),()=>link.Write(Op.Ready,w=>w.Write(!mine.ready)));
        Choice(L("팀 선택","Team"),mine.team==0?L("관전","Watch"):mine.team==1?"A":"B",d=>UpdateSeat(Host?3-mine.team:Wrap(mine.team+d,3)));
        Row(L("장비","Kit"),()=>Choose(Page.Kit),L(cfg.kits[prefs.kit].title,cfg.kits[prefs.kit].en));
        Row(L("꾸미기","Style"),()=>Choose(Page.Style));
        if(Host) {
            Row(L("팀 섞기","Shuffle teams"),Shuffle);
            Row(L("참가자 관리","Manage"),()=>Go(Page.Members));
            RulesRows();
        }
        Sheet(480,52,746,610,Glass);
        ui.Label(508,75,680,50,link.room+"    /    "+link.code,28,Lime,MiddleLeft);
        ui.Label(508,121,680,42,$"{ModeName}    /    {MapName(mapIndex)}    /    {minutes}:00"+(fillSeats?"    + CPU":""),19,Paper,MiddleLeft);
        int[] index={0,0,0};
        for(int col=0;col<2;col++) {
            float x=508+col*353;
            ui.Box(x,188,333,44,Tint(col+1));
            ui.Label(x,188,333,44,col==0?"TEAM A":"TEAM B",21,Paper);
            for(int j=0;j<4;j++) ui.Box(x,245+j*62,333,53,Slate);
        }
        foreach(var s in link.seats) if(s!=null) {
            float x=520+(s.team==0?index[0]:s.team-1)*353;
            float y=s.team==0?549:245+62*index[s.team];index[s.team]++;
            string state=s.id==0?"HOST":s.ready?"READY":"";
            ui.Label(x,y,298,53,s.name,19,s==mine?Lime:Paper,MiddleLeft);
            ui.Label(x,y,298,53,state,14,Soft,MiddleRight);
        }
        ui.Label(508,509,680,40,L("관전석","Spectators"),18,Soft,MiddleLeft);
    }
    void Shuffle() {
        var seats=Array.FindAll(link.seats,s=>s!=null && s.team>0);
        for(int i=0;i<seats.Length;i++) {
            int j=UnityEngine.Random.Range(i,seats.Length);(seats[i],seats[j])=(seats[j],seats[i]);
            seats[i].team=i%2+1;seats[i].ready=false;
        }
        link.Roster();
    }
}
