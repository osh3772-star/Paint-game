using UnityEngine;
using static UnityEngine.TextAnchor;

public partial class Drift {
    static readonly string[] islandKO={"바람개비 여울","철새 부두","진주 산호초","파도 관측소","잠든 조선소","종소리 등대"};
    static readonly string[] islandEN={"Pinwheel Shoal","Tern Wharf","Pearl Reef","Wave Observatory","Sleeping Shipyard","Bell Tower"};
    string IslandName(int i)=>(prefs.english?islandEN:islandKO)[i];
    static readonly string[] equipmentKO={"청음기","조개 방패","파동 드럼"};
    static readonly string[] equipmentEN={"Sonar","Shell shield","Pulse drum"};
    string Gadget(int i)=>(prefs.english?equipmentEN:equipmentKO)[i];
    string Benefit(int i)=>i switch {
        0=>L("적을 포착해 피코가 추적 사격합니다.","Pico locks on and fires a guided burst."),
        1=>L("방어막을 펼치고 체력을 회복합니다.","Deploy a shield and restore health."),
        _=>L("가까운 적을 밀어내고 넓게 칠합니다.","Repel enemies and coat the ground.")
    };
    string AimText(int n)=>n switch {
        0=>L("신호기 2곳을 켜고 탈출","Light 2 relays and extract"),
        1=>L("부두의 경비대 전원 격파","Clear the patrol at the wharf"),
        2=>L("산호초의 신호기 3곳 복구","Restore 3 reef relays"),
        3=>L("중앙 수신기 25초간 방어","Guard the receiver for 25s"),
        4=>L("금고를 열고 신호기 2곳 복구","Open the vault and light 2 relays"),
        _=>L("신호기 2곳 복구 후 수호자 격파","Light 2 relays and defeat the guardian")
    };
    string MissionStory(int n)=>n switch {
        0=>L("정전 이후 첫 신호야. 바닥에 우리 색을 칠하고\n빛나는 고리 안에 서 봐. 길이 열릴 거야.","Our first signal since the blackout. Paint the ground\nand stand inside each ring to open the route."),
        1=>L("부두 기계가 우리를 침입자로 보고 있어.\n포구가 번쩍이면 옆으로 피하는 게 좋아.","The machines think we are intruders. Dodge sideways\nwhen a turret flashes."),
        2=>L("물길 너머 신호가 셋이야. 발밑을 잘 봐!\n가오리는 손상된 경비 기계를 수리해.","Three signals across the channels. Watch your step!\nRays repair damaged machines."),
        3=>L("파도 기록을 내려받는 중이야. 중앙 원을 칠하고\n안에서 버텨. 밖에 나가면 전송이 멈춰.","Keep the middle painted and stay in the ring.\nThe download pauses if you step outside."),
        4=>L("조선소 금고 속에 마지막 항해 기록이 있어.\n두 신호기를 켠 뒤 금고도 꼭 찾아 줘.","The final log is in the shipyard vault. Restore the\ntwo relays and search the wreck for the coffer."),
        _=>L("수호자가 종소리를 가로막고 있어. 양쪽 장치를\n켜면 갑옷이 열려. 경고 원에서 벗어나!","Power up both sides to open the guardian's shell.\nKeep clear of the strike circles!")
    };
    static readonly Vector2[] islands={new(163,441),new(323,353),new(226,235),new(445,205),new(505,403),new(659,273)};
    int gearCursor;
    bool easy;
    void Itinerary() {
        optionsLast=5;
        Backdrop(Lagoon);
        Headline(L("사라진 항로","The Lost Passage"),"SPLATOON RAIDERS    /    "+L("항해 지도","SEA CHART"),Lagoon);
        ui.Label(771,52,426,47,L("조각  ","Stars  ")+logbook.Stars+"/18       "+L("부품  ","Parts  ")+logbook.parts,20,Amber,MiddleRight);
        Color grid=new Color32(43,93,107,120);
        bool sheet=ui.Art("blueprint",68,137,698,389);
        if(!sheet) {
            ui.Box(68,137,698,389,new Color32(17,62,79,255));
            for(int j=1;j<13;j++) ui.Rect(69+j*53,138,1,387,grid);
            for(int j=1;j<8;j++) ui.Rect(69,137+j*48,696,1,grid);
        }
        var rose=ui.Art("compass",700,152,54,54);
        if(rose) rose.rectTransform.localRotation=Quaternion.Euler(0,0,9*Mathf.Sin(Now*.8f));
        if(!sheet) ui.Label(85,146,245,34,"N  ↑      34°  16′   /   129°  48′",15,Soft,MiddleLeft);
        if(dir!=0) {chosen=Wrap(chosen+dir,6);focus=0;}
        if(chosen!=pinIsland) {pinIsland=chosen;pinAt=Now;}
        for(int i=1;i<6;i++) {
            Vector2 d=islands[i]-islands[i-1];
            int dots=Mathf.CeilToInt(d.magnitude/17);
            for(int j=1;j<dots;j++) {
                var v=Vector2.Lerp(islands[i-1],islands[i],(float)j/dots);
                ui.Circle(v.x,v.y,3.2f,i<=logbook.cleared?Lagoon:Soft);
            }
        }
        for(int i=0;i<6;i++) {
            Vector2 p=islands[i];
            bool over=Mathf.Abs(p.x-pointer.x)<51 && Mathf.Abs(p.y-pointer.y)<47;
            if(clicked && over) {chosen=i;focus=0;}
            bool current=chosen==i,open=i<=logbook.cleared;
            if(ui.Has("ring_open")) {
                // Island nodes from the sheets' ring sockets: locked, open, cleared and selected.
                // A locked island never wears the glowing selected ring; focus on it is a pale rim instead.
                // The next island to sail to breathes in a cyan halo.
                string ring=current && open?"ring_selected":i<logbook.cleared?"ring_cleared":open?"ring_open":"ring_locked";
                float rs=current && open?98+3*Mathf.Sin(Now*3):i<logbook.cleared?88:80;
                if(current && !open) ui.Circle(p.x,p.y,rs*.56f,Soft);
                if(open && i==logbook.cleared && !current) {var halo=Lagoon;halo.a=.28f+.14f*Mathf.Sin(Now*3.4f);ui.Circle(p.x,p.y,rs*.62f,halo);}
                ui.Art(ring,p.x-rs/2+5,p.y-rs/2+7,rs,rs,new Color(0,0,0,.85f));
                ui.Art(ring,p.x-rs/2,p.y-rs/2,rs,rs);
                ui.Title(p.x-35,p.y-23,70,44,(i+1).ToString("00"),24,current && open?Lime:open?Paper:Soft,MiddleCenter,3);
                if(i<logbook.cleared && !Icons("star",p.x-25,p.y+30,16,logbook.stars[i],3,1))
                    for(int j=0;j<3;j++) ui.Circle(p.x+13*j-13,p.y+32,5.1f,logbook.stars[i]>j?Amber:Navy);
                var badge=open || current?null:ui.Art("mystery",p.x+18,p.y-50,26,28);
                if(badge) badge.rectTransform.localRotation=Quaternion.Euler(0,0,7*Mathf.Sin(Now*2.2f+i));
                if(current) {
                    float hop=Drop(Now-pinAt,40),bob=3.5f*Mathf.Sin(Now*3.1f);
                    ui.Art("pin_anchor",p.x+24,p.y-78-hop+bob,34,44);
                }
                continue;
            }
            ui.Circle(p.x,p.y,current?49+Mathf.Sin(Time.unscaledTime*3)*2:43,current?Amber:grid);
            for(int k=0;k<4;k++) {
                float a=k*1.63f+i*1.18f;
                ui.Circle(p.x+Mathf.Cos(a)*18,p.y+Mathf.Sin(a)*16,21+3*Mathf.Cos(i+k),open?Lagoon:Soft);
            }
            ui.Circle(p.x,p.y,26,Ink);
            ui.Stamp(p.x-35,p.y-21,70,40,(i+1).ToString("00"),26,current?Amber:open?Paper:Soft);
            if(i<logbook.cleared) {
                if(!Icons("star",p.x-25,p.y+24,16,logbook.stars[i],3,1))
                    for(int j=0;j<3;j++) ui.Circle(p.x+13*j-13,p.y+32,5.1f,logbook.stars[i]>j?Amber:Navy);
            }
            var locked=open?null:ui.Art("mystery",p.x+14,p.y-46,26,28);
            if(locked) locked.rectTransform.localRotation=Quaternion.Euler(0,0,7*Mathf.Sin(Now*2.2f+i));
            // The pin hops onto a newly chosen island, then bobs.
            if(current) {
                float hop=Drop(Now-pinAt,40),bob=3.5f*Mathf.Sin(Now*3.1f);
                ui.Art("pin_anchor",p.x-17,p.y-96-hop+bob,34,44);
            }
        }
        bool allowed=chosen<=logbook.cleared;
        Sheet(790,137,422,389,Navy,"rivet_panel");
        ui.Label(819,150,375,41,"ISLAND   "+(chosen+1).ToString("00")+"    /    "+(chosen<logbook.cleared?"CLEAR":allowed?"OPEN":"LOCKED"),17,allowed?Lagoon:Soft,MiddleLeft);
        if(ui.Has("box")) ui.Title(818,187,374,53,IslandName(chosen),28,allowed?Paper:Soft,MiddleLeft,2.4f);
        else ui.Label(818,187,374,53,IslandName(chosen),29,Paper,MiddleLeft);
        ui.Label(818,242,375,52,AimText(chosen),17,Soft,MiddleLeft);
        ui.Rect(818,303,365,2,Slate);
        ui.Label(818,314,375,41,L("동료 장비    ","Buddy    ")+Gadget(logbook.gadget)+"    Lv."+(logbook.tuning[logbook.gadget]+1),18,Paper,MiddleLeft);
        ui.Label(818,354,375,42,L("최고 기록    ","Best    ")+(logbook.grade[chosen]==0?"—":Rank(logbook.grade[chosen])+"   "+ClockText(logbook.times[chosen])),18,Paper,MiddleLeft);
        bool loot=(logbook.loot&(1<<chosen))!=0;
        ui.Label(818,394,374,39,L("조각    ","Stars    ")+logbook.stars[chosen]+" / 3      "+(loot?L("금고 회수","Vault cleared"):L("금고 미회수","Vault hidden")),17,Amber,MiddleLeft);
        if(Tile(0,810,448,382,58,allowed?L("출항 준비","Prepare to sail"):L("이전 섬을 먼저 완료하세요","Clear the previous island"),19,false,!allowed))
            action=()=>{if(allowed) Go(Page.Brief);};
        if(Tile(1,68,548,342,70,L("피코의 작업대","Pico's workshop"),20)) action=()=>{gearCursor=logbook.gadget;Go(Page.Workshop);};
        if(Tile(2,424,548,342,70,L("장비 선택","Loadout"),20)) action=()=>Choose(Page.Kit);
        if(Tile(3,790,548,204,70,L("탐사 안내","Field guide"),19)) action=OpenGuide;
        if(Tile(4,1008,548,204,70,L("모드 선택","Switch game"),19)) action=Back;
        if(saveHealth!="") Footer(SaveMessage());
        else if(ui.Has("box")) Footer(null,L("섬 선택","Island"));
        else Footer(L("←  →   섬 선택       ↑  ↓   메뉴 이동       ENTER · A   선택       ESC · B   뒤로","←  →   Island       ↑  ↓   Menu       ENTER · A   Select       ESC · B   Back"));
    }
    void Briefing() {
        optionsLast=4;
        Backdrop(Lagoon);
        Headline(IslandName(chosen),"ISLAND    0"+(chosen+1)+"   /   06",Lagoon);
        Sheet(68,142,653,476,Navy,"rivet_panel");
        // The transmission still has a black keyline, and its bottom breaks into the panel with an ink wave.
        if(ui.Has("box")) ui.Rect(76,150,637,287,Color.black);
        var pic=ui.Picture(80,154,629,279,CardArt(2));pic.uvRect=new Rect(.01f,.24f,.98f,.697f);
        if(ui.Has("wave_white")) {
            ui.Art("wave_white",80,394,629,46,Lagoon);
            ui.Art("wave_white",80,402,629,42,new Color32(24,44,52,255));
        }
        if(!Plate(98,446,38,L("피코의 통신","Message from Pico"),19)) ui.Label(98,444,580,42,L("피코의 통신","Message from Pico"),19,Lagoon,MiddleLeft);
        ui.Label(98,493,596,91,MissionStory(chosen),20,Paper,UpperLeft).lineSpacing=1.32f;
        Sheet(744,142,468,476,Navy,"rivet_panel");
        var kit=cfg.kits[prefs.kit];
        string rule=easy?L("느긋하게  ·  받는 피해 절반, 무제한 구조","Relaxed  ·  Half damage, unlimited rescue"):L("보통  ·  피코가 두 번까지 구조","Normal  ·  Pico rescues you twice");
        bool tagged=ui.Has("tape_pink") && ui.Has("box");
        if(tagged) {
            // The objective is the panel's headline, under a pink tag; the difficulty rule sits with it, not in the footer.
            Tape(728,122,44,L("목표","Objective"),20,Orchid,160);
            ui.Title(771,168,404,52,AimText(chosen),24,Paper,MiddleLeft,2.2f);
            ui.Label(771,220,413,32,L("동료 장비    ","Pico    ")+Gadget(logbook.gadget),17,Lagoon,MiddleLeft);
            ui.Label(771,250,413,32,L("메인 장비    ","Loadout    ")+L(kit.title,kit.en),17,Soft,MiddleLeft);
            ui.Label(771,282,413,32,rule,15,Amber,MiddleLeft);
        } else {
            ui.Label(771,171,404,52,AimText(chosen),21,Paper,MiddleLeft);
            ui.Label(771,228,413,46,L("동료 장비    ","Pico    ")+Gadget(logbook.gadget),18,Lagoon,MiddleLeft);
            ui.Label(771,270,413,44,L("메인 장비    ","Loadout    ")+L(kit.title,kit.en),18,Soft,MiddleLeft);
        }
        if(Tile(0,771,330,414,61,L("출항","Set sail"),22)) action=StartVoyage;
        if(Tile(1,771,404,414,53,easy?L("난이도    ‹  느긋하게  ›","Difficulty    ‹  Relaxed  ›"):L("난이도    ‹  보통  ›","Difficulty    ‹  Normal  ›"),19)) action=()=>easy=!easy;
        if(focus==1 && dir!=0) action=()=>easy=!easy;
        if(Tile(2,771,468,414,53,L("장비 선택","Loadout"),19)) action=()=>Choose(Page.Kit);
        if(Tile(3,771,532,414,53,L("돌아가기","Back"),19)) action=Back;
        Footer(tagged?null:rule);
    }
    readonly Texture2D[] gearArt=new Texture2D[3];
    void WorkshopMenu() {
        Backdrop(Lagoon);
        Headline(L("피코의 작업대","Pico's workshop"),"WORKSHOP   /   "+L("보유 부품   ","PARTS   ")+logbook.parts,Lagoon);
        optionsLast=6;
        if(focus<3) gearCursor=focus;
        if(dir!=0) focus=gearCursor=Wrap(gearCursor+dir,3);
        for(int i=0;i<3;i++) {
            int id=i;float x=68+i*389;
            bool fitted=logbook.gadget==i;
            // The fitted gadget's card is the sheet's own glowing variant.
            Sheet(x,140,366,300,Navy,fitted?"rivet_glow":"rivet_panel");
            if(fitted) Tape(x+214,122,34,L("장착 중","Equipped"),14,Lime,150);
            ui.Title(x+22,160,190,46,"0"+(i+1)+"  /  Lv."+(1+logbook.tuning[i]),21,Lagoon,MiddleLeft,1.8f);
            ui.Title(x+22,221,194,54,Gadget(i),26,Paper,MiddleLeft,2.2f);
            if(!gearArt[i]) gearArt[i]=Resources.Load<Texture2D>("Covers/Gear"+i);
            if(gearArt[i]) {
                ui.Box(x+216,154,132,132,Slate);
                ui.Picture(x+220,158,124,124,gearArt[i]);
            }
            for(int k=0;k<4;k++) ui.Box(x+22+k*81,296,74,10,k<=logbook.tuning[i]?Amber:Slate);
            if(Tile(i,x+20,343,326,65,logbook.gadget==i?L("장착 중","Equipped"):L("장착","Equip"),20)) action=()=>{logbook.gadget=gearCursor=id;StoreJournal();};
        }
        int g=gearCursor,cost=logbook.Cost(g);
        string rewards=L("섬 최초 완료 +3     새 항로 조각 +1     금고 최초 회수 +2","First clear +3     New star +1     First vault +2");
        bool art=ui.Has("box");
        if(art) {
            // Aligned to the cards' edges; the cooldown change is set in display numerals with a lime arrow,
            // and the ways to earn parts sit on the right instead of in the footer.
            // The same riveted plate as the cards above, so the whole workshop is one family.
            Sheet(68,450,1144,88,Navy,"rivet_panel");
            ui.Title(104,452,780,46,Gadget(g)+"    /    "+Benefit(g),19,Paper,MiddleLeft,1.6f);
            ui.Label(104,494,150,36,L("사용 대기시간","Cooldown"),16,Soft,MiddleLeft);
            ui.Title(244,492,90,40,GadgetDelay(g).ToString("0.0")+" s",19,Paper,MiddleLeft,1.8f);
            if(cost!=0) {
                ui.Title(328,492,50,40,"→",20,Lime,MiddleCenter,1.8f);
                ui.Title(378,492,90,40,(GadgetDelay(g)-1).ToString("0.0")+" s",19,Lime,MiddleLeft,1.8f);
            }
            ui.Label(560,494,616,36,rewards,14,Amber,MiddleRight);
        } else {
            ui.Label(75,454,1132,48,Gadget(g)+"    /    "+Benefit(g),20,Paper,MiddleLeft);
            ui.Label(75,492,1132,38,L("사용 대기시간   ","Cooldown   ")+GadgetDelay(g).ToString("0.0")+" s"+(cost==0?"":"       →       "+(GadgetDelay(g)-1).ToString("0.0")+" s"),17,Soft,MiddleLeft);
        }
        string pay=cost==0?L("최대 레벨","Maximum level"):L("강화    부품 ","Upgrade    Parts ")+cost+(cost>logbook.parts?L("   부족","   needed"):"");
        if(Tile(3,68,555,475,61,pay,19,false,cost==0 || cost>logbook.parts)) action=()=>{if(logbook.Upgrade(g)) {StoreJournal();audioBank.Play(Cue.Upgrade);}};
        if(Tile(4,562,555,315,61,L("조작 안내","Field guide"),19)) action=OpenGuide;
        if(Tile(5,896,555,316,61,L("돌아가기","Back"),19)) action=Back;
        Footer(saveHealth!=""?SaveMessage():art?null:rewards);
    }
    float GadgetDelay(int i)=>(i==0?7:i==1?13:9)-logbook.tuning[i];
    Page guideBefore;
    void OpenGuide() {guideBefore=Shown;Go(Page.HowTo);}
    void Guide() {
        Backdrop(Lagoon);
        Headline(L("탐사 안내","Field guide"),"PICO    /    FIELD NOTES",Lagoon);
        var keys=prefs.bindings;
        string[] h={L("바닷길","Paint"),L("잠수","Dive"),L("신호기","Relays"),L("피코","Pico"),L("회수","Salvage"),L("항해 지도","Chart"),L("귀환","Extract")};
        string[] lines={
            L("좌클릭 · RT로 바닥을 칠하세요. 물에 빠지면 구조가 필요합니다.","Paint with left click or RT. Falling into the sea costs one rescue."),
            KeyName(keys[1])+" · LT    "+L("내 색에서 빠르게 이동하고 잉크를 채웁니다.","Move faster and refill inside your own color."),
            L("주변 바닥을 칠하고 고리 안에 서면 신호기가 켜집니다.","Paint the ground and stand inside each ring to power it up."),
            KeyName(keys[6])+" · ↑    "+L("동료 장비 사용. 적이 모이면 파동 드럼을 써 보세요.","Use your gadget. Try a pulse drum against groups."),
            L("항로 조각, 금고와 회복 캡슐에 다가가세요. 귀환하면 부품을 받습니다.","Approach stars, vaults and healing pods. Extract to keep salvage."),
            KeyName(keys[4])+" · LB    "+L("길게 눌러 내 위치와 남은 목표를 확인합니다.","Hold to show the route and remaining objectives."),
            L("목표를 달성한 뒤 반대편의 빛나는 발판으로 이동하세요.","After completing the mission, reach the glowing pad at the far end.")
        };
        Sheet(68,142,1144,412,Navy,"rivet_panel");
        for(int i=0;i<h.Length;i++) {
            string[] marks={"splat_team","squid","ring_open","drone","chest","compass","pin_anchor"};
            bool mark=ui.Has(marks[i]);
            if(mark) {
                // Every icon sits on the same dark disc with a cyan rim, so the set reads as one family.
                float my=158+i*54;
                if(i%2==0) ui.Rect(84,my-4,1112,52,new Color(1,1,1,.022f));
                ui.Circle(106,my+22,24,Lagoon);
                ui.Circle(106,my+22,21,Charcoal);
                float ms=i==2?30:28,mw=ui.Wide(marks[i],ms);
                ui.Art(marks[i],106-mw/2,my+22-ms/2,mw,ms,i==0?Lime:Color.white,Lagoon);
            }
            ui.Title(mark?134:91,156+i*54,186,46,h[i],20,Lagoon,MiddleLeft,mark?1.6f:0);
            ui.Label(300,156+i*54,880,46,lines[i],18,Paper,MiddleLeft);
        }
        optionsLast=1;
        if(Tile(0,ui.Has("box")?1212-287:68,574,287,53,L("돌아가기","Back"),18)) action=Back;
        Footer();
    }
}
