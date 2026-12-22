using UnityEngine;
using static UnityEngine.TextAnchor;

// Screens rebuilt as compositions in the sheets' style. Each returns false without its art so the
// original drawing remains the fallback.
public partial class Drift {
    // Title: the logo locked up with ink — team splats behind its corners, the edition on a pink tape,
    // thick black outlines and hard shadows on the letters, and a glossy lime start pill that breathes.
    bool TitleArt(float bob,float t) {
        if(!ui.Has("splat_team") || !ui.Has("tape_pink") || !ui.Has("button_focus")) return false;
        // One black ink plate backs the whole lockup; a pink splat peeks from its top-left corner and a lime one
        // from its bottom-right, so the logo reads as a single badge on the bright sky.
        ui.Art(BigSplat,-10,130+bob,ui.Wide(BigSplat,150),150,Orchid);
        ui.Art(BigSplat,420,330+bob,ui.Wide(BigSplat,150),150,Lime);
        float plate=ui.Wide(BigSplat,450);
        ui.Art(BigSplat,300-plate/2,78+bob,plate,450,new Color32(16,16,20,255));
        string[] words={"SPLATOON","4 + RAIDERS"};
        for(int i=0;i<2;i++) {
            float x=37+17*i,y=179+i*92+bob;int size=i==0?102:83;
            ui.Stamp(x,y,520,155,words[i],size,i==0?Paper:Lime,8,7);
        }
        Tape(70,122+bob,50,"FAN  EDITION",22,Orchid);
        // The call to action is a lime tape stuck right under the lockup; it breathes.
        float pulse=.5f+.5f*Mathf.Sin(t*4.2f),py=462+bob;
        string prompt=L("아무 키나 눌러 시작","PRESS ANY KEY");
        float pw=ui.Measure(prompt,24,true)+120;
        if(ui.Has("tape_lime")) {
            float s=1+.03f*pulse;
            var shade=ui.Art("tape_lime",80+6,py+8,pw,62,Shade);
            var strip=ui.Art("tape_lime",80,py,pw,62);
            var go=ui.Title(80,py-2,pw,62,prompt,24,Ink,MiddleCenter,0,TapeTilt(pw,62));
            Scale(new Vector3(s,s,1),shade,strip,go);
        } else {
            ui.Art("button_focus",116,py,380,62,new Color(1,1,1,.86f+.14f*pulse));
            ui.Title(116,py-2,380,62,prompt,24,Navy,MiddleCenter,0);
        }
        ui.Title(700,670,516,32,L("비공식 팬 프로젝트","UNOFFICIAL FAN PROJECT")+"   /   "+Application.version,15,Paper,MiddleRight,2);
        return true;
    }
    bool RespawnArt() {
        if(!ui.Has("special_base") || !ui.Has("special_fill") || !ui.Has("tape_dark")) return false;
        var last=FindPilot(me.killer);
        float total=Mathf.Max(.01f,cfg.respawn),left=Mathf.Max(0,me.dead),age=total-left;
        string who=last!=null?Short(last.name)+L("에게 당했어요"," splatted you"):L("경기장 밖으로 떨어졌어요","Out of bounds");
        string how=last!=null?L(cfg.kits[last.kit].title,cfg.kits[last.kit].en):L("가장자리를 조심하세요","Mind the edge");
        float w=Mathf.Max(ui.Measure(who,25,true),ui.Measure(how,18,true)+30)+200,x=640-w/2,y=118-(calm?0:80*(1-OutBack(age/.3f)));
        Color foe=last!=null?ColorOf(last.team):Soft;
        ui.fade=Mathf.Clamp01(age/.12f);
        ui.Box(x+8,y+10,w,104,Shade);
        ui.Box(x,y,w,104,Charcoal);
        ui.Rect(x+128,y+90,w-150,5,foe);
        float cx=x+62,cy=y+52;
        ui.Circle(cx,cy,60,Color.black);ui.Circle(cx,cy,55,new Color32(58,58,66,255));
        var dial=ui.Circle(cx,cy,55,ColorOf(me.team));
        dial.type=UnityEngine.UI.Image.Type.Filled;dial.fillMethod=UnityEngine.UI.Image.FillMethod.Radial360;
        dial.fillOrigin=(int)UnityEngine.UI.Image.Origin360.Top;dial.fillClockwise=true;dial.fillAmount=1-left/total;
        ui.Circle(cx,cy,42,Navy);
        var n=ui.Title(cx-60,cy-44,120,86,digits[Mathf.Clamp(Mathf.CeilToInt(left),0,10)],52,Paper,MiddleCenter,3.6f);
        float beat=Beat(left,.25f);Scale(new Vector3(beat,beat,1),n);
        ui.Title(x+136,y+10,w-150,44,who,25,Paper,MiddleLeft,2.6f);
        float tx=x+136;
        if(last!=null) {
            string glyph="icon_k"+cfg.kits[last.kit].kind;
            if(ui.Art(glyph,tx,y+54,28,28)) tx+=36;
        }
        ui.Title(tx,y+52,w-150,32,how,18,last!=null?Color.Lerp(foe,Color.white,.45f):Soft,MiddleLeft,1.8f);
        ui.fade=1;
        return true;
    }
    // Arrival on an island: a ribbon in the expedition colour carries the island name, the island number
    // rides a dark tape on its tail, and the objective sits on a hazard strip under it. It drops in.
    bool IntroArt() {
        if(!ui.Has("ribbon_team") || !ui.Has("tape_dark") || !ui.Has("warning_panel")) return false;
        float fall=Drop(PhaseAge,110);
        // A light dim keeps the cyan ribbon from melting into the cyan sea.
        Scrim(.32f);
        string sash=ui.Has("ribbon_white")?"ribbon_white":"ribbon_team";
        ui.Art(sash,440+9,120-fall+11,400,76,Shade);
        if(sash=="ribbon_white") ui.Art(sash,440,120-fall,400,76,Lagoon);
        else ui.Art(sash,440,120-fall,400,76,null,Lagoon,Lagoon);
        ui.Title(440,116-fall,400,84,IslandName(chosen),44,Paper,MiddleCenter,4.5f,RibbonTilt(400,76),.18f);
        string number="ISLAND  0"+(chosen+1);
        float nw=ui.Measure(number,18,true)+70;
        ui.Art("tape_dark",344+5,88-fall+7,nw,44,Shade);
        ui.Art("tape_dark",344,88-fall,nw,44);
        ui.Title(344,88-fall,nw,44,number,18,Lagoon,MiddleCenter,1.8f,TapeTilt(nw,44));
        float rise=Drop(PhaseAge-.2f,-40);
        string aim=AimText(chosen);
        float aw=Mathf.Max(420,ui.Measure(aim,20)+120);
        Sheet(640-aw/2,262-rise,aw,58,Glass,"warning_panel");
        ui.Title(640-aw/2,262-rise,aw,58,aim,20,Paper,MiddleCenter,2);
        return true;
    }
    // Hub tab with its icon drawn over the pill after the tile; the tile keeps its own hit area.
    readonly (string key,float x,float y,float w,float h)[] tabIcons=new (string,float,float,float,float)[6];
    bool TabWithIcon(int i,string text) {
        // Leading spaces move the centred label clear of the icon.
        bool fire=Tile(i+2,68+i*192,567,184,57,tabIcons[i].key!=null?"        "+text:text,20);
        var icon=tabIcons[i];
        if(icon.key!=null) {
            var g=ui.Art(icon.key,icon.x,icon.y-2,icon.w+4,icon.h+4);
            if(g && focus==i+2) {float k=Wobble(Now-focusAt);g.rectTransform.localRotation=Quaternion.Euler(0,0,18*k);}
        }
        tabIcons[i]=default;
        return fire;
    }
    // Lineup: each player gets a plate of their own, team ink at its left, slid up from the bottom in turn.
    void LineupPlates() {
        // Two groups with a clear gap between them and a VS stamp in it.
        ui.Title(604,594,72,52,"VS",24,Paper,MiddleCenter,3,-4);
        for(int i=0;i<2;i++) {
            float x=i==0?56:690;
            int idx=0,count=0;
            foreach(var p in crew) if(p.team==i+1) count++;
            // The team tape is pinned over the group's first plate.
            TeamTape(x+86,538,i+1,18);
            float gap=10,w=(534-gap*(Mathf.Max(1,count)-1))/Mathf.Max(1,count);
            foreach(var p in crew) if(p.team==i+1) {
                // One baseline and one tilt for every plate; they still rise in one after another.
                float px=x+(w+gap)*idx,rise=Drop(PhaseAge-.08f*idx-.1f*i,-60),py=590+rise;
                const float tilt=-2;
                Color team=ColorOf(i+1);
                ui.Box(px+5,py+7,w,58,Shade).rectTransform.localRotation=Quaternion.Euler(0,0,tilt);
                // My plate wears a lime rim, like the focused row in the menus.
                if(p==me) ui.Box(px-5,py-5,w+10,68,Lime).rectTransform.localRotation=Quaternion.Euler(0,0,tilt);
                ui.Box(px,py,w,58,Charcoal).rectTransform.localRotation=Quaternion.Euler(0,0,tilt);
                ui.Box(px,py+50,w,8,team).rectTransform.localRotation=Quaternion.Euler(0,0,tilt);
                float s=26;
                ui.Art("splat_team",px+5,py+12,ui.Wide("splat_team",s),s,team);
                var name=ui.Title(px+32,py+9,w-38,32,Short(p.name),19,p==me?Lime:Paper,MiddleCenter,1.8f,tilt);
                Fit(name,12);
                idx++;
            }
        }
    }
    // Controls reference as a table: the action, its keys on keycaps, and the pad button on a dark pill.
    // Each guide line reads "action     keys   /   pad".
    bool ControlsTable(string guide) {
        if(!ui.Has("box")) return false;
        string[] lines=guide.Split('\n');
        float y=150,step=47;
        ui.Label(822,116,180,26,L("키보드","KEYBOARD"),13,Soft,MiddleLeft);
        ui.Label(1012,116,150,26,L("패드","PAD"),13,Soft,MiddleLeft);
        for(int i=0;i<lines.Length;i++) {
            string line=lines[i];
            int cut=line.IndexOf("     ");
            if(cut<0) continue;
            string action=line.Substring(0,cut).Trim();
            string[] sides=line.Substring(cut).Split(new[]{"   /   "},System.StringSplitOptions.None);
            string keys=sides[0].Trim(),pad=sides.Length>1?sides[1].Trim():"";
            if(i>0) ui.Rect(672,y-5,508,1,new Color(1,1,1,.07f));
            ui.Title(676,y,140,38,action,17,Paper,MiddleLeft,1.6f);
            float x=822;
            foreach(var part in keys.Split(new[]{"·"," · "},System.StringSplitOptions.RemoveEmptyEntries)) {
                string cap=part.Trim();
                float cw=Mathf.Max(56,ui.Measure(cap,14,true)+22);
                ui.Box(x+3,y+6,cw,34,Shade);
                ui.Box(x,y+3,cw,34,new Color32(70,70,80,255));
                ui.Title(x,y+2,cw,34,cap,14,Paper,MiddleCenter,0);
                x+=cw+6;
            }
            if(pad!="") {
                float pw=Mathf.Clamp(ui.Measure(pad,14,true)+26,56,178);
                ui.Box(1012,y+3,pw,34,new Color32(16,16,20,255));
                var t=ui.Title(1012,y+2,pw,34,pad,14,Lagoon,MiddleCenter,0);
                Fit(t,10);
            }
            y+=step;
        }
        return true;
    }
    // Display and audio tabs: a caption in the left panel explains the focused option; no controls list on the right.
    bool SettingHelp() {
        if(!ui.Has("box") || !ui.Has("tape_cyan")) return false;
        string[][] names={null,
            new[]{L("분류","Page"),L("해상도","Resolution"),L("전체 화면","Fullscreen"),L("그래픽","Graphics"),L("렌더링 해상도","Render scale"),L("초당 프레임","Frame limit"),L("저사양 추천 설정","Low power preset"),L("저장 후 돌아가기","Save and return")},
            new[]{L("분류","Page"),L("효과음","Effects"),L("음악","Music"),L("메뉴 소리","Interface"),L("언어","Language"),L("저장 후 돌아가기","Save and return")}};
        string[][] notes={null,
            new[]{L("← → 로 조작 · 화면 · 소리 · 키 탭을\n오갑니다.","Use ← → to switch between\nthe settings tabs."),
                L("창 크기와 전체 화면 해상도입니다.\n모니터에 맞는 값을 고르세요.","Window and fullscreen size.\nPick the one that fits your monitor."),
                L("켜면 모니터 전체를 씁니다.\n끄면 창 모드로 실행합니다.","On fills the monitor.\nOff runs in a window."),
                L("고화질은 더 선명한 그래픽,\n내장 그래픽은 노트북 내장 GPU에\n맞춘 가벼운 설정입니다.","High looks sharper. Integrated is\na lighter setting for laptop GPUs."),
                L("3D 장면을 그리는 해상도 비율입니다.\n낮추면 프레임이 오르고,\n글자와 메뉴는 그대로 선명합니다.","How sharply the 3D scene is drawn.\nLower is faster; text and menus\nstay sharp."),
                L("프레임 상한입니다.\n낮추면 발열과 소음이 줄어듭니다.","The frame rate cap.\nLower runs cooler and quieter."),
                L("해상도 · 그래픽 · 프레임 · 렌더링\n해상도를 가벼운 값으로\n한 번에 맞춥니다.","Sets resolution, graphics, frame cap\nand render scale to light values\nin one go."),
                L("바꾼 설정을 저장하고\n이전 화면으로 돌아갑니다.","Saves your changes and\ngoes back.")},
            new[]{L("← → 로 조작 · 화면 · 소리 · 키 탭을\n오갑니다.","Use ← → to switch between\nthe settings tabs."),
                L("발사 · 착지 · 칠하기 같은\n게임 소리의 크기입니다.","Volume of shots, landings\nand painting."),
                L("경기와 메뉴의\n배경 음악 크기입니다.","Volume of the match\nand menu music."),
                L("메뉴를 움직이고 고를 때\n나는 소리의 크기입니다.","Volume of menu moves\nand selections."),
                L("메뉴와 안내 문구의 언어입니다.","Language of menus and hints."),
                L("바꾼 설정을 저장하고\n이전 화면으로 돌아갑니다.","Saves your changes and\ngoes back.")}};
        int i=Mathf.Clamp(focus,0,names[tab].Length-1);
        // A caption block in the left panel's free lower part, under a thin cyan rule; the scene stays open on the right.
        float pop=Mathf.LerpUnclamped(14,0,OutCubic((Now-focusAt)/.22f));
        ui.Rect(92,536,482,2,new Color(1,1,1,.12f));
        ui.Rect(92,535,64,5,Lagoon);
        ui.Title(92+pop,546,482,36,names[tab][i],20,Lagoon,MiddleLeft,1.8f);
        ui.Label(92,584,482,70,notes[tab][i],16,Paper,UpperLeft).lineSpacing=1.2f;
        return true;
    }
}
