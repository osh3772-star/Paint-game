using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.TextAnchor;
public partial class Drift {
    bool practice;
    Pilot fitting;
    Transform previewSub;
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
        Panel(L("설정","Options"),66,54,534,48,9,false);
        string[] pages={L("조작","Controls"),L("화면","Display"),L("소리·언어","Audio"),L("키","Keys")};
        if(!Segments(pages,tab,d=>{tab=Wrap(tab+d,4);focus=0;}))
            Choice(L("분류","Page"),new[]{L("조작","Controls"),L("화면","Display"),L("소리와 언어","Audio & language"),L("키 설정","Keyboard")}[tab],d=>{tab=Wrap(tab+d,4);focus=0;});
        if(tab==0) {
            Slide(L("마우스 감도","Mouse"),prefs.mouse,1,25,d=>prefs.mouse=Change(prefs.mouse,d,25));
            Slide(L("스틱 감도","Stick"),prefs.stick,1,25,d=>prefs.stick=Change(prefs.stick,d,25));
            Check(L("상하 반전","Invert Y"),prefs.invert,()=>prefs.invert=!prefs.invert);
            Check(L("자이로","Gyro"),prefs.gyro,()=>prefs.gyro=!prefs.gyro);
            Slide(L("자이로 감도","Gyro gain"),prefs.tilt,1,25,d=>prefs.tilt=Change(prefs.tilt,d,25));
        } else if(tab==2) {
            Slide(L("효과음","Effects"),prefs.fx,0,10,d=>prefs.fx=Mathf.Clamp(prefs.fx+d,0,10));
            Slide(L("음악","Music"),prefs.music,0,10,d=>prefs.music=Mathf.Clamp(prefs.music+d,0,10));
            Slide(L("메뉴 소리","Interface"),prefs.menu,0,10,d=>prefs.menu=Mathf.Clamp(prefs.menu+d,0,10));
            if(ui.Has("stepper")) Choice(L("언어","Language"),prefs.english?"English":"한국어",d=>prefs.english=!prefs.english);
            else Check("English",prefs.english,()=>prefs.english=!prefs.english);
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
                Row(actions[i],()=>capture=idx,capture==i?L("키를 누르세요","Press a key"):KeyName(prefs.bindings[i]));
            }
            if(capture>=0 && Keyboard.current!=null) foreach(var key in Keyboard.current.allKeys) {
                if(!key.wasPressedThisFrame || key.keyCode is Key.Enter or Key.Escape or Key.F3 or Key.W or Key.A or Key.S or Key.D) continue;
                int old=System.Array.IndexOf(prefs.bindings,key.name);
                if(old>=0) prefs.bindings[old]=prefs.bindings[capture];
                prefs.bindings[capture]=key.name;capture=-1;break;
            }
        }
        if(tab!=3) Row(L("저장 후 돌아가기","Save and return"),Back,null,null,true);
        if((tab==1 || tab==2) && SettingHelp()) return;
        Sheet(642,54,564,610,Glass);
        if(!Tape(620,30,60,L("기본 조작","Default controls"),28,Lagoon,420)) ui.Label(680,86,486,60,L("기본 조작","Default controls"),29,Lime,MiddleLeft);
        string guide=L("이동     WASD   /   왼쪽 스틱\n조준     마우스   /   오른쪽 스틱\n칠하기     좌클릭   /   RT\n잠수·충전     우클릭·Shift   /   LT\n점프     Space   /   A\n보조     E   /   RB\n스페셜     Q   /   오른쪽 스틱 클릭\n지도     Tab   /   LB\n정면     R   /   Y\n신호     1·2   /   십자키 위·아래",
            "Walk     WASD   /   Left stick\nAim     Mouse   /   Right stick\nPaint     Left click   /   RT\nDive & refill     Right click · Shift   /   LT\nJump     Space   /   A\nSub     E   /   RB\nSpecial     Q   /   R3\nMap     Tab   /   LB\nReset     R   /   Y\nSignal     1 · 2   /   D-pad up · down");
        if(!ControlsTable(guide)) ui.Label(680,164,486,416,guide,21,Paper,UpperLeft).lineSpacing=1.45f;
    }
    int capture=-1;
    void Choose(Page target) {
        previous=Shown;filter=0;angle=0;
        Go(target);
    }
    bool showWeapon;
    void SkinChoice(Outfit outfit) {
        int row=rowIndex;
        string value=outfit.tone==0?L("기본","Default"):outfit.tone.ToString("00");
        Choice(L("피부색","Skin tone"),value,d=>prefs.look=outfit.Cycle(11,d));
        if(rowShown<0)return;
        const float pitch=22;
        float first=rowX+127,y=rowShown+(rowStep-6)*.5f;
        bool onRow=clicked && Mathf.Abs(pointer.y-y)<(rowStep-6)*.5f;
        void Pick(int tone) {
            int delta=tone-outfit.tone;
            action=()=>{prefs.look=outfit.Cycle(11,delta);Step(row,delta<0?-1:1);};
        }
        bool original=outfit.tone==0;
        Color bg=original?Paper:Navy;
        if(ui.Has("button"))ui.Art("button",first-24,y-11,48,22,bg);
        else ui.Box(first-24,y-11,48,22,bg);
        ui.Label(first-24,y-11,48,22,L("기본","Base"),14,original?Navy:Paper);
        if(onRow && Mathf.Abs(pointer.x-first)<=24)Pick(0);
        for(int n=1;n<Outfit.ToneCount;n++) {
            float x=first+37+(n-1)*pitch;
            bool selected=n==outfit.tone;
            void Chip(float size,Color tint) {
                if(ui.Has("swatch"))ui.Art("swatch",x-size*.5f,y-size*.5f,size,size,tint);
                else ui.Box(x-size*.5f,y-size*.5f,size,size,tint);
            }
            if(selected) {Chip(26,Navy);Chip(23,Paper);}
            Chip(selected?19:17,Complexion.Swatch(outfit.body,n));
            if(onRow && Mathf.Abs(pointer.x-x)<=pitch*.5f)Pick(n);
        }
    }
    void Style() {
        Panel(L("꾸미기","Style"),66,54,520,39,12);
        var outfit=Outfit.Read(prefs.look);
        void Slot(int index,string name,string value) {
            Choice(name,value,d=>prefs.look=outfit.Cycle(index,d));
        }
        string none=L("없음","None");
        Slot(0,L("캐릭터","Character"),outfit.body switch {
            0=>L("잉클링","Inkling"),1=>L("잉클링 B","Inkling B"),_=>L("옥토링","Octoling")});
        SkinChoice(outfit);
        Slot(1,L("헤어","Hair"),outfit.hair switch {1=>L("단발","Bob"),2=>L("장발","Long"),3=>L("스파이크","Spikes"),4=>L("트윈테일","Twin tails"),_=>L("기본","Original")});
        Slot(2,L("의상","Outfit"),outfit.clothes switch {1=>L("후드","Hoodie"),2=>L("재킷","Jacket"),3=>L("세일러","Sailor"),4=>L("스포츠","Sport"),_=>L("기본","Original")});
        Slot(3,L("모자","Hat"),outfit.hat switch {1=>L("스냅백","Snapback"),2=>L("뿔 투구","Horn helm"),_=>none});
        Slot(4,L("헤드폰","Headphones"),outfit.phones switch {1=>L("핑크","Pink"),2=>"DJ",_=>none});
        Slot(5,L("안경","Eyewear"),outfit.glasses switch {1=>L("둥근 안경","Round"),2=>L("별 안경","Star"),_=>none});
        Slot(6,L("동행","Buddy"),outfit.fry==1?L("스몰프라이","Smallfry"):none);
        Choice(L("무기 표시","Show weapon"),showWeapon?L("켜기","On"):L("끄기","Off"),d=>showWeapon=!showWeapon);
        if(!Online) Choice(L("팀 색","Palette"),PaletteName(prefs.palette),d=>{accent=prefs.palette=Wrap(prefs.palette+d,5);UpdateRules();},Tint(1),Tint(2));
        Choice(L("회전","Rotate"),((int)angle)+"°",d=>angle=Mathf.Repeat(angle+30*d,360));
        Row(L("저장","Save"),Back,null,null,true);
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
            previewSub=null;
        }
        fitting.root.gameObject.SetActive(true);
        if(fitting.art is CrewPilot performer)performer.hideWeapon=Shown==Page.Style && !showWeapon;
        fitting.yaw=153+angle;fitting.Show(Time.deltaTime);
        if(Shown==Page.Kit) {
            if(!previewSub) {
                previewSub=CastRig.Load(Marker.Model(prefs.kit,fitting.subLook),fitting.root,Color.clear);
                previewSub.localScale=Vector3.one*.47f;
            }
            previewSub.position=new Vector3(1.02f,40.77f,0);
            previewSub.rotation=Quaternion.Euler(-9,148+angle,14);
        }
        if(previewSub)previewSub.gameObject.SetActive(Shown==Page.Kit);
        cam.transform.SetPositionAndRotation(Shown==Page.Kit?new Vector3(-1.3f,40.69f,-4.7f):new Vector3(-.89f,41.12f,-3.96f),Quaternion.Euler(Shown==Page.Kit?5:3,0,0));
        cam.fieldOfView=40;
    }
    void Kits() {
        Panel(L("장비 선택","Loadout"),66,54,515,39,12);
        var look=Outfit.Read(prefs.look);
        if(prefs.kit==0) Choice(L("슈터 외형","Shooter"),(look.finish&4)==0?L("잉크건","Ink gun"):L("슈터","Shooter"),d=>prefs.look=look.Cycle(9,d));
        if(prefs.kit==5) Choice(L("팡파레 외형","Fanfare"),(look.finish&1)==0?L("활","Bow"):L("우산","Shield"),d=>prefs.look=look.Cycle(7,d));
        if(prefs.kit==7) Choice(L("미니 휠 외형","Mini Wheel"),(look.finish&2)==0?L("붓","Brush"):L("검","Blade"),d=>prefs.look=look.Cycle(8,d));
        if(prefs.kit is not (0 or 5 or 7)) Choice(L("회전","Rotate"),((int)angle)+"°",d=>angle=Mathf.Repeat(angle+30*d,360));
        string sub=look.sub switch {1=>L("폭탄","Bomb"),2=>L("바운스","Bounce"),3=>L("점착","Sticky"),4=>L("지뢰","Mine"),5=>L("연막통","Smoke"),_=>L("자동","Auto")};
        Choice(L("보조 외형","Sub skin"),sub,d=>prefs.look=look.Cycle(10,d));

        Choice(L("계열","Class"),new[]{L("모두","All"),L("연사","Stream"),L("굴림","Wheel"),L("집중","Focus"),L("곡사","Arc"),L("회전","Spin"),L("폭발","Burst")}[filter],d=>filter=Wrap(filter+d,Mathf.Min(6,cfg.kits.Length)+1));
        for(int i=0;i<cfg.kits.Length;i++) {
            if(filter!=0 && filter!=cfg.kits[i].kind+1) continue;
            int index=i;
            bool radio=ui.Has("radio_on") && ui.Has("radio_off");
            rowIcon="icon_k"+cfg.kits[i].kind;
            Row(L(cfg.kits[i].title,cfg.kits[i].en),()=>{prefs.kit=index;if(practice) {me.kit=index;me.charge=0;me.rounds=0;me.tank=cfg.capacity;me.cooldown=0;}Save();},radio?null:prefs.kit==i?"●":null);
            if(radio && rowShown>=0) {float s=rowStep-18;ui.Art(prefs.kit==i?"radio_on":"radio_off",rowX+rowW-s-(rowStep-6)*.35f,rowShown+6,s,s);}
        }
        Row(L("저장 후 돌아가기","Save and return"),Back,null,null,true);
        var kit=cfg.kits[prefs.kit];
        TryOn();
        Sheet(644,457,569,208,Glass);
        if(!Tape(622,432,52,L(kit.title,kit.en),24,Lime,300)) ui.Label(672,466,490,40,L(kit.title,kit.en),24,Paper,MiddleLeft);
        string hint=kit.kind switch {1=>L("누르고 이동","Hold and roll"),2=>L("모은 뒤 놓기","Charge and release"),
            3=>L("포물선","Arc"),4=>L("모은 뒤 연사","Charge for a volley"),5=>L("범위 확산","Area bursts"),_=>L("누르고 연속 칠","Hold to spray")};
        ui.Label(878,468,285,37,hint,16,Soft,MiddleRight);
        Meter(506,L("거리","Range"),kit.range/40);
        Meter(534,L("연사","Rate"),.09f/kit.period);
        Meter(562,L("면적","Paint"),kit.radius/2);
        ui.Label(672,594,534,62,L("보조 · 젤리 씨앗    던진 자리에 잉크가 터집니다.\n특수 · 소나기    칠 게이지를 모아 넓게 뿌립니다.","Sub · Seed    Toss a seed to splash a patch.\nSP · Downpour    Fill the gauge to shower a wide area."),16,Soft,MiddleLeft);
    }
    void Meter(int y,string label,float ratio) {
        ui.Label(672,y,170,30,label,18,Paper,MiddleLeft);
        // Stats fill white: lime stays reserved for focus.
        if(Bar(802,y+4,365,22,ratio,Paper)) return;
        ui.Box(802,y+9,365,12,Slate);
        ui.Box(802,y+9,365*Mathf.Clamp01(ratio),12,Lime);
    }
}
