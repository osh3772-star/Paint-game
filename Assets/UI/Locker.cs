using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.TextAnchor;
public partial class Drift {
    bool practice;
    Pilot fitting;
    int fitLook=-1,fitKit=-1,fitAccent=-1;
    void StartPractice() {
        curtain.Go(()=>{
            practice=soloTest=true;
            LocalGame();
            phase=Phase.Live;
        });
    }
    void OpenSettings() {settingsFrom=Shown;tab=0;Go(Page.Settings);}
    void Settings() {
        Panel(L("설정","Options"),66,54,534,48);
        Choice(L("분류","Page"),new[]{L("조작","Controls"),L("화면","Display"),L("소리와 언어","Audio & language"),L("키 설정","Keyboard")}[tab],d=>{tab=Wrap(tab+d,4);focus=0;});
        if(tab==0) {
            Choice(L("마우스 감도","Mouse"),prefs.mouse.ToString(),d=>prefs.mouse=Change(prefs.mouse,d,25));
            Choice(L("스틱 감도","Stick"),prefs.stick.ToString(),d=>prefs.stick=Change(prefs.stick,d,25));
            Check(L("상하 반전","Invert Y"),prefs.invert,()=>prefs.invert=!prefs.invert);
            Check(L("자이로","Gyro"),prefs.gyro,()=>prefs.gyro=!prefs.gyro);
            Choice(L("자이로 감도","Gyro gain"),prefs.tilt.ToString(),d=>prefs.tilt=Change(prefs.tilt,d,25));
        } else if(tab==2) {
            Choice(L("효과음","Effects"),prefs.fx.ToString(),d=>prefs.fx=Mathf.Clamp(prefs.fx+d,0,10));
            Choice(L("음악","Music"),prefs.music.ToString(),d=>prefs.music=Mathf.Clamp(prefs.music+d,0,10));
            Choice(L("메뉴 소리","Interface"),prefs.menu.ToString(),d=>prefs.menu=Mathf.Clamp(prefs.menu+d,0,10));
            Check("English",prefs.english,()=>prefs.english=!prefs.english);
        } else if(tab==1) {
            Choice(L("해상도","Resolution"),new[]{"1280 × 720","1600 × 900","1920 × 1080","2560 × 1440"}[prefs.res],d=>prefs.res=Wrap(prefs.res+d,4));
            Check(L("전체 화면","Fullscreen"),prefs.wide,()=>prefs.wide=!prefs.wide);
            Choice(L("그래픽","Graphics"),prefs.quality==1?L("고화질","High"):L("내장 그래픽","Integrated"),d=>prefs.quality=1-prefs.quality);
            Choice(L("렌더링 해상도","Render scale"),Preferences.percents[prefs.scale]+"%",d=>prefs.scale=Wrap(prefs.scale+d,3));
            Choice(L("초당 프레임","Frame limit"),Preferences.caps[prefs.refresh]+" FPS",d=>prefs.refresh=Wrap(prefs.refresh+d,4));
            Row(L("저사양 추천 설정","Low power preset"),()=>{prefs.res=0;prefs.quality=0;prefs.refresh=1;prefs.scale=0;});
        } else {
            string[] actions={L("점프","Jump"),L("잠수","Dive"),L("보조","Sub"),L("스페셜","Special"),L("지도","Map"),L("정면","Center"),L("이쪽","Here"),L("좋아","Nice")};
            for(int i=0;i<actions.Length;i++) {
                int idx=i;
                Row(actions[i],()=>capture=idx,capture==i?L("키를 누르세요","Press a key"):prefs.bindings[i]);
            }
            if(capture>=0 && Keyboard.current!=null) foreach(var key in Keyboard.current.allKeys) {
                if(!key.wasPressedThisFrame || key.keyCode is Key.Enter or Key.Escape or Key.F3 or Key.W or Key.A or Key.S or Key.D) continue;
                int old=System.Array.IndexOf(prefs.bindings,key.name);
                if(old>=0) prefs.bindings[old]=prefs.bindings[capture];
                prefs.bindings[capture]=key.name;capture=-1;break;
            }
        }
        if(tab!=3) Row(L("저장 후 돌아가기","Save and return"),Back);
        ui.Box(642,54,564,610,Glass);
        ui.Label(680,86,486,60,L("기본 조작","Default controls"),29,Lime,MiddleLeft);
        string guide=L("이동     WASD   /   왼쪽 스틱\n조준     마우스   /   오른쪽 스틱\n칠하기     좌클릭   /   RT\n잠수·충전     우클릭·Shift   /   LT\n점프     Space   /   A\n보조     E   /   RB\n스페셜     Q   /   오른쪽 스틱 클릭\n지도     Tab   /   LB\n정면     R   /   Y\n신호     1·2   /   십자키 위·아래",
            "Walk     WASD   /   Left stick\nAim     Mouse   /   Right stick\nPaint     Left click   /   RT\nDive & refill     Right click · Shift   /   LT\nJump     Space   /   A\nSub     E   /   RB\nSpecial     Q   /   R3\nMap     Tab   /   LB\nReset     R   /   Y\nSignal     1 · 2   /   D-pad up · down");
        ui.Label(680,164,486,416,guide,21,Paper,UpperLeft).lineSpacing=1.45f;
    }
    int capture=-1;
    void Choose(Page target) {
        previous=Shown;filter=0;angle=0;
        Go(target);
    }
    void Style() {
        Panel(L("꾸미기","Style"));
        int v=prefs.look;
        Choice(L("체형","Body"),v%2==0?"A":"B",d=>prefs.look=v^1);
        Choice(L("젤리 머리","Crest"),(1+v/2%4).ToString(),d=>prefs.look=(v&~6)|(Wrap(v/2+d,4)*2));
        Choice(L("눈 색","Eyes"),(1+v/8%4).ToString(),d=>prefs.look=(v&7)|(Wrap(v/8+d,4)*8));
        if(!Online) Choice(L("팀 색","Palette"),PaletteName(prefs.palette),d=>{accent=prefs.palette=Wrap(prefs.palette+d,5);UpdateRules();});
        Choice(L("회전","Rotate"),((int)angle)+"°",d=>angle=Mathf.Repeat(angle+30*d,360));
        Row(L("저장","Save"),Back);
        TryOn();
    }
    void TryOn() {
        if(fitting==null || fitLook!=prefs.look || fitKit!=prefs.kit || fitAccent!=accent) {
            fitAccent=accent;
            if(fitting!=null) {fitting.root.gameObject.SetActive(false);Destroy(fitting.root.gameObject);}
            fitting=new Pilot(0,1,transform,Tint(1),cfg,prefs.look);
            fitting.kit=fitKit=prefs.kit;fitLook=prefs.look;
            fitting.Warp(new Vector3(0,40,0));
            fitting.body.enabled=false;
        }
        fitting.root.gameObject.SetActive(true);
        fitting.yaw=153+angle;fitting.Show(Time.deltaTime);
        cam.transform.SetPositionAndRotation(Shown==Page.Kit?new Vector3(-1.3f,40.69f,-4.7f):new Vector3(-.91f,41,-3.34f),Quaternion.Euler(Shown==Page.Kit?5:3,0,0));
        cam.fieldOfView=40;
    }
    void Kits() {
        Panel(L("장비 선택","Loadout"),66,54,515,48);
        Choice(L("계열","Class"),new[]{L("모두","All"),L("연사","Stream"),L("굴림","Wheel"),L("집중","Focus"),L("곡사","Arc"),L("회전","Spin"),L("폭발","Burst")}[filter],d=>filter=Wrap(filter+d,Mathf.Min(6,cfg.kits.Length)+1));
        for(int i=0;i<cfg.kits.Length;i++) {
            if(filter!=0 && filter!=cfg.kits[i].kind+1) continue;
            int index=i;
            Row(L(cfg.kits[i].title,cfg.kits[i].en),()=>{prefs.kit=index;if(practice) {me.kit=index;me.charge=0;me.rounds=0;me.tank=cfg.capacity;me.cooldown=0;}Save();},prefs.kit==i?"●":null);
        }
        var kit=cfg.kits[prefs.kit];
        TryOn();
        ui.Box(644,457,569,208,Glass);
        ui.Label(672,466,490,40,L(kit.title,kit.en),24,Paper,MiddleLeft);
        string hint=kit.kind switch {1=>L("누르고 이동","Hold and roll"),2=>L("모은 뒤 놓기","Charge and release"),
            3=>L("포물선","Arc"),4=>L("모은 뒤 연사","Charge for a volley"),5=>L("범위 확산","Area bursts"),_=>L("누르고 연속 칠","Hold to spray")};
        ui.Label(878,468,285,37,hint,16,Lime,MiddleRight);
        Meter(506,L("거리","Range"),kit.range/40);
        Meter(534,L("연사","Rate"),.09f/kit.period);
        Meter(562,L("면적","Paint"),kit.radius/2);
        ui.Label(672,594,534,62,L("보조 · 젤리 씨앗    던진 자리에 잉크가 터집니다.\n특수 · 소나기    칠 게이지를 모아 넓게 뿌립니다.","Sub · Seed    Toss a seed to splash a patch.\nSP · Downpour    Fill the gauge to shower a wide area."),16,Soft,MiddleLeft);
    }
    void Meter(int y,string label,float ratio) {
        ui.Label(672,y,170,30,label,18,Paper,MiddleLeft);
        ui.Box(802,y+9,365,12,Slate);
        ui.Box(802,y+9,365*Mathf.Clamp01(ratio),12,Lime);
    }
}
