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
            Check(L("컨트롤러 진동","Rumble"),prefs.rumble,()=>prefs.rumble=!prefs.rumble);
            Slide(L("화면 흔들림","Camera shake"),prefs.shake,0,10,d=>prefs.shake=Mathf.Clamp(prefs.shake+d,0,10));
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
        Row(L("피부색","Skin tone"),()=>{prefs.look=outfit.Cycle(11,1);Step(row,1);},null,d=>{prefs.look=outfit.Cycle(11,d);Step(row,d);});
        if(rowShown<0)return;
        const float pitch=30;
        float first=rowX+rowW-34-pitch*(Outfit.ToneCount-1)-20,y=rowShown+(rowStep-6)*.5f;
        bool onRow=clicked && Mathf.Abs(pointer.y-y)<(rowStep-6)*.5f;
        void Pick(int tone) {
            int delta=tone-outfit.tone;
            action=()=>{prefs.look=outfit.Cycle(11,delta);Step(row,delta<0?-1:1);};
        }
        bool original=outfit.tone==0;
        ui.Art("row",first-34,y-13,62,26,original?Paper:Navy);
        ui.Title(first-34,y-14,62,26,L("기본","Base"),15,original?Navy:Paper,MiddleCenter,0);
        if(onRow && Mathf.Abs(pointer.x-first)<=32)Pick(0);
        for(int n=1;n<Outfit.ToneCount;n++) {
            float x=first+48+(n-1)*pitch;
            bool selected=n==outfit.tone;
            void Chip(float size,Color tint) {
                if(ui.Has("swatch"))ui.Art("swatch",x-size*.5f,y-size*.5f,size,size,tint);
                else ui.Box(x-size*.5f,y-size*.5f,size,size,tint);
            }
            float pop=selected && stepId==row?1+.3f*Wobble(Now-stepAt):1;
            if(selected) {Chip(31*pop,Navy);Chip(28*pop,Paper);}
            Chip((selected?23:21)*pop,Complexion.Swatch(outfit.body,n));
            if(onRow && Mathf.Abs(pointer.x-x)<=pitch*.5f)Pick(n);
        }
    }
    string BodyName(int body)=>body switch {
        0=>L("잉클링","Inkling"),1=>L("잉클링 B","Inkling B"),3=>L("포포","Popo"),_=>L("옥토링","Octoling")};
    static int BodyCount() {
        int first=new Outfit(0,0,0,0,0,0,0,0).Code,code=first,n=0;
        do {code=Outfit.Read(code).Cycle(0,1);n++;} while(code!=first && n<8);
        return n;
    }
    int bodies;
    RenderTexture[] faces;
    Camera faceCam;
    void Faces() {
        if(bodies==0) {bodies=BodyCount();faces=new RenderTexture[bodies];}
        if(SystemInfo.graphicsDeviceType==UnityEngine.Rendering.GraphicsDeviceType.Null || PageAge<.2f || Time.frameCount%4!=0) return;
        int body=System.Array.IndexOf(faces,null);
        if(body<0) {if(faceCam) {Destroy(faceCam.gameObject);faceCam=null;}return;}
        if(!faceCam) {
            faceCam=new GameObject("Portraits",typeof(Camera)).GetComponent<Camera>();
            faceCam.transform.SetParent(transform,false);
            faceCam.enabled=false;faceCam.clearFlags=CameraClearFlags.SolidColor;
            faceCam.fieldOfView=22;faceCam.nearClipPlane=.1f;faceCam.farClipPlane=12;
        }
        var spot=new Vector3(60,40,0);
        var model=new Pilot(0,1,transform,Tint(1),cfg,new Outfit(body,0,0,0,0,0,0,0).Code);
        model.Warp(spot);model.body.enabled=false;model.grounded=true;model.yaw=163;
        if(model.art is CrewPilot actor) actor.hideWeapon=true;
        for(int i=0;i<4;i++) model.Show(.25f);
        var shot=new RenderTexture(288,192,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){antiAliasing=4,name="Portrait "+body};
        faceCam.backgroundColor=Color.Lerp(Tint(2),new Color(.1f,.1f,.14f),.3f);
        faceCam.targetTexture=shot;
        faceCam.transform.SetPositionAndRotation(spot+(body==3?new Vector3(0,1.17f,-3.2f):new Vector3(0,1.22f,-2.05f)),Quaternion.identity);
        faceCam.Render();
        faceCam.targetTexture=null;faces[body]=shot;
        model.root.gameObject.SetActive(false);Destroy(model.root.gameObject);
    }
    void Bodies(Outfit outfit) {
        Faces();
        int id=rowIndex++;optionsLast=rowIndex;
        const float tall=100,gap=9;
        float y=rowY-8,w=(rowW-gap*(bodies-1))/bodies;
        rowGap+=tall-rowStep;
        void Turn(int d) {prefs.look=outfit.Cycle(0,d);Step(id,d);}
        if(pointer.x>=rowX && pointer.x<rowX+rowW && pointer.y>=y && pointer.y<y+tall && (clicked || (pointer-lastPointer).sqrMagnitude>1)) focus=id;
        bool hot=focus==id;
        for(int i=0;i<bodies;i++) {
            int step=i-outfit.body;
            float x=rowX+i*(w+gap);
            bool on=step==0;
            float s=on && stepId==id?1+.09f*Wobble(Now-stepAt):1,cw=w*s,ch=(tall-10)*s,cx=x+(w-cw)/2,cy=y+(tall-10-ch)/2;
            if(on) ui.Box(cx-5,cy-5,cw+10,ch+10,hot?Lime:Paper);
            ui.Box(cx,cy,cw,ch,new Color32(52,52,60,255));
            if(faces[i]) {
                float fw=cw-8,fh=ch-32,high=.84f,view=high*fw/fh/1.5f;
                var face=ui.Picture(cx+4,cy+4,fw,fh,faces[i]);
                face.uvRect=new Rect((1-view)/2,1-high,view,high);
                if(!on) face.color=new Color(.66f,.68f,.74f,ui.fade);
            }
            var name=ui.Title(cx+4,cy+ch-29,cw-8,28,BodyName(i),17,on?(hot?Lime:Paper):Soft,MiddleCenter,1.8f);
            Fit(name,12);
            if(clicked && pointer.x>=x && pointer.x<x+w && pointer.y>=y && pointer.y<y+tall && !on) {action=()=>Turn(step);pressed=null;}
        }
        if(hot && dir!=0) {int d=dir;action=()=>Turn(d);}
        if(hot && accept) action=()=>Turn(1);
    }
    void Style() {
        Panel(L("꾸미기","Style"),66,54,520,36,12);
        var outfit=Outfit.Read(prefs.look);
        void Slot(int index,string name,string value) {
            Choice(name,value,d=>prefs.look=outfit.Cycle(index,d));
        }
        string none=L("없음","None");
        Bodies(outfit);
        SkinChoice(outfit);
        // Popo wears her own hair and clothes: shown, but nothing to step through.
        bool own=outfit.body==3;string hers=L("포포 전용","Popo's own");
        if(own) Row(L("헤어","Hair"),null,hers);
        else Slot(1,L("헤어","Hair"),outfit.hair switch {1=>L("단발","Bob"),2=>L("장발","Long"),3=>L("스파이크","Spikes"),4=>L("트윈테일","Twin tails"),_=>L("기본","Original")});
        if(own) Row(L("의상","Outfit"),null,hers);
        else Slot(2,L("의상","Outfit"),outfit.clothes switch {1=>L("후드","Hoodie"),2=>L("재킷","Jacket"),3=>L("세일러","Sailor"),4=>L("스포츠","Sport"),_=>L("기본","Original")});
        Slot(3,L("모자","Hat"),outfit.hat switch {1=>L("스냅백","Snapback"),2=>L("뿔 투구","Horn helm"),_=>none});
        Slot(4,L("헤드폰","Headphones"),outfit.phones switch {1=>L("핑크","Pink"),2=>"DJ",_=>none});
        Slot(5,L("안경","Eyewear"),outfit.glasses switch {1=>L("둥근 안경","Round"),2=>L("별 안경","Star"),_=>none});
        Slot(6,L("동행","Buddy"),outfit.fry==1?L("스몰프라이","Smallfry"):none);
        Choice(L("무기 표시","Show weapon"),showWeapon?L("켜기","On"):L("끄기","Off"),d=>showWeapon=!showWeapon);
        if(!Online) Choice(L("팀 색","Palette"),PaletteName(prefs.palette),d=>{accent=prefs.palette=Wrap(prefs.palette+d,5);UpdateRules();},Tint(1),Tint(2));
        Choice(L("회전","Rotate"),((int)angle)+"°",d=>angle=Mathf.Repeat(angle+30*d,360));
        Row(L("저장","Save"),Back,null,null,true);
        TryOn();
        Turntable();
    }
    float cheerUntil;
    Vector3 lensAt;
    float lensTo;
    void TryOn() {
        if(fitting==null || fitLook!=prefs.look || fitKit!=prefs.kit || fitAccent!=accent) {
            bool changed=fitting!=null && Shown is Page.Style or Page.Kit && PageAge>.1f;
            if(changed) {
                audioBank.Play(Cue.Plop,null,.5f,fitKit!=prefs.kit?.8f:1.15f);
                stageAt=Now;
                if(Shown==Page.Style && fitAccent==accent) cheerUntil=Now+1.15f;
            }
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
        if(fitting.art!=null) fitting.art.celebrate=Shown==Page.Style && !showWeapon && Now<cheerUntil;
        bool locker=Shown is Page.Style or Page.Kit;
        fitting.yaw=(locker?162:153)+angle+(locker && !calm?11*Mathf.Sin(PageAge*.7f):0);fitting.Show(Time.deltaTime);
        StageInk(Tint(2));
        if(Shown==Page.Kit) {
            if(!previewSub) {
                previewSub=CastRig.Load(Marker.Model(cfg.SubOf(fitting)),fitting.root,Tint(1));
                previewSub.localScale=Vector3.one*.47f;
            }
            previewSub.position=new Vector3(.88f,40.62f+(calm?0:.03f*Mathf.Sin(Now*1.8f)),0);
            previewSub.rotation=Quaternion.Euler(-9,148+angle,14);
        }
        if(previewSub)previewSub.gameObject.SetActive(Shown==Page.Kit);
        if(!locker) {
            cam.transform.SetPositionAndRotation(new Vector3(-.89f,41.12f,-3.96f),Quaternion.Euler(3,0,0));
            cam.fieldOfView=40;
            return;
        }
        var goal=Shown==Page.Kit?new Vector3(-1.12f,40.52f,-4.35f):focus switch {
            1 or 2 or 4 or 5 or 6=>new Vector3(-.62f,41.2f,-2.62f),
            3=>new Vector3(-.8f,40.76f,-3.4f),
            _=>new Vector3(-.93f,40.78f,-3.95f)};
        lensAt=PageAge<.05f || calm?goal:Vector3.Lerp(lensAt,goal,1-Mathf.Exp(-7*Time.unscaledDeltaTime));
        cam.transform.SetPositionAndRotation(lensAt,Quaternion.identity);
        cam.fieldOfView=34;
    }
    void Turntable() {
        var m=Mouse.current;var pad=Gamepad.current;
        float turn=0;
        if(m!=null && m.leftButton.isPressed && pointer.x>610 && pointer.y<650) turn-=m.delta.ReadValue().x*.45f;
        if(pad!=null) {float x=pad.rightStick.ReadValue().x;if(Mathf.Abs(x)>.2f) turn-=x*190*Time.unscaledDeltaTime;}
        if(turn!=0) angle=Mathf.Repeat(angle+turn,360);
        if(!ui.Has("box")) return;
        string hint=pad!=null?L("오른쪽 스틱으로 돌려보기","Right stick to turn"):L("드래그해서 돌려보기","Drag to turn");
        float w=ui.Measure(hint,16)+36;
        ui.Box(1216-w,24,w,34,new Color32(16,16,20,225));
        ui.Label(1216-w,23,w,34,hint,16,Paper);
    }
    void Kits() {
        Panel(L("장비 선택","Loadout"),66,54,515,39,12);
        var look=Outfit.Read(prefs.look);
        if(prefs.kit==0) Choice(L("슈터 외형","Shooter"),(look.finish&4)==0?L("잉크건","Ink gun"):L("슈터","Shooter"),d=>prefs.look=look.Cycle(9,d));
        if(prefs.kit==5) Choice(L("팡파레 외형","Fanfare"),(look.finish&1)==0?L("활","Bow"):L("우산","Shield"),d=>prefs.look=look.Cycle(7,d));
        if(prefs.kit==7) Choice(L("미니 휠 외형","Mini Wheel"),(look.finish&2)==0?L("붓","Brush"):L("검","Blade"),d=>prefs.look=look.Cycle(8,d));
        if(prefs.kit is not (0 or 5 or 7)) Choice(L("회전","Rotate"),((int)angle)+"°",d=>angle=Mathf.Repeat(angle+30*d,360));
        var sub=cfg.subs[look.sub==0?cfg.kits[prefs.kit].sub:look.sub-1];
        Choice(L("보조 스킬","Sub skill"),L(sub.title,sub.en)+(look.sub==0?L("  (기본)","  (default)"):""),d=>prefs.look=look.Cycle(10,d));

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
        Turntable();
        Sheet(644,398,569,268,Glass);
        if(!Tape(622,372,52,L(kit.title,kit.en),24,Lime,300)) ui.Label(672,404,490,40,L(kit.title,kit.en),24,Paper,MiddleLeft);
        string hint=kit.kind switch {1=>L("누르고 이동","Hold and roll"),2=>L("모은 뒤 놓기","Charge and release"),
            3=>L("포물선","Arc"),4=>L("모은 뒤 연사","Charge for a volley"),5=>L("범위 확산","Area bursts"),_=>L("누르고 연속 칠","Hold to spray")};
        ui.Label(878,403,315,34,hint,16,Soft,MiddleRight);
        Meter(436,L("거리","Range"),kit.range/40);
        Meter(462,L("연사","Rate"),.09f/kit.period);
        Meter(488,L("면적","Paint"),kit.radius/2);
        var trick=(prefs.kit==5 && (look.finish&1)!=0) || (prefs.kit==7 && (look.finish&2)!=0)?kit.altPerk:kit.perk;var ult=cfg.ults[kit.ult];
        void Skill(int row,string art,string tag,string name,string note,Color tone) {
            float y=520+48*row;
            ui.Circle(686,y+22,21,new Color32(14,14,18,255));ui.Art(art,668,y+4,36,36,tone);
            float w=ui.Measure(tag,14,true)+16;
            ui.Box(716,y+2,w,21,tone);ui.Title(716,y+1,w,21,tag,14,Navy,MiddleCenter,0);
            ui.Label(716+w+10,y-3,430-w,30,name,18,Paper,MiddleLeft);
            ui.Label(716,y+21,484,24,note,14,Soft,MiddleLeft);
        }
        Skill(0,"icon_k"+kit.kind,L("특화","PERK"),L(trick.title,trick.en),L(trick.note,trick.noteEn),Paper);
        Skill(1,"sub_"+cfg.SubOf(fitting),L("보조","SUB"),L(sub.title,sub.en),L(sub.note,sub.noteEn),Paper);
        Skill(2,signs[kit.ult],L("궁극기","ULTIMATE"),L(ult.title,ult.en),L(ult.note,ult.noteEn),Lime);
    }
    int meterKit=-1;
    float meterAt;
    void Meter(int y,string label,float ratio) {
        ui.Label(672,y,170,30,label,18,Paper,MiddleLeft);
        // Stats fill white: lime stays reserved for focus.
        if(meterKit!=prefs.kit) {meterKit=prefs.kit;meterAt=Now;}
        ratio*=OutCubic((Now-meterAt)/.32f);
        if(Bar(802,y+2,365,26,ratio,Paper)) return;
        ui.Box(802,y+9,365,12,Slate);
        ui.Box(802,y+9,365*Mathf.Clamp01(ratio),12,Lime);
    }
}
