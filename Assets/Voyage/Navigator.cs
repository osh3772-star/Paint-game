using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.TextAnchor;

public partial class Drift {
    string MissionCounter() {
        if(complete) return L("탈출 발판으로","Reach the pad");
        if(chosen==1) return L("남은 경비대   ","Patrols left   ")+Threats();
        if(chosen==3) return L("수신기 방어   ","Hold the ring   ")+Mathf.Min(25,(int)guardClock)+" / 25 s";
        if(chosen==4 && activated==2) return L("금고를 찾아 회수","Recover the vault");
        if(chosen==5 && activated==2) return L("수호자 카리용 격파","Defeat Carillon");
        return L("신호 복구   ","Relays   ")+activated+" / "+court.island.relays.Count;
    }
    Site CurrentGoal() {
        if(complete) return escape;
        Site best=null;float dist=float.MaxValue;
        foreach(var s in sites) {
            if(s.taken || s.kind!=SiteType.Relay && (chosen!=4 || activated<2 || s.kind!=SiteType.Vault)) continue;
            float r=(s.pos-me.Pos).sqrMagnitude;
            if(r<dist) {dist=r;best=s;}
        }
        return best;
    }
    void VoyageHud() {
        if(phase==Phase.End || phase==Phase.Score) {VoyageResult();return;}
        if(phase==Phase.Countdown) {
            if(IntroArt()) return;
            Sheet(344,416,592,155,Glass,"panel_soft");
            ui.Label(352,424,576,36,"ISLAND   /   0"+(chosen+1),17,Lagoon);
            ui.Label(352,461,576,62,IslandName(chosen),36,Paper);
            ui.Label(352,520,576,40,AimText(chosen),19,Soft);
            return;
        }
        if(opened && me.Alive) {SeaMap();return;}
        if(ui.Has("tape_cyan") && ui.Has("box")) {
            // The island's name rides a cyan tape across the top of the mission box.
            Sheet(39,44,329,80,Glass);
            string isle="0"+(chosen+1)+"   "+IslandName(chosen);
            float iw=Mathf.Min(300,ui.Measure(isle,15,true)+64);
            ui.Art("tape_cyan",26+5,22+6,iw,38,Shade);
            ui.Art("tape_cyan",26,22,iw,38);
            ui.Title(26,22,iw,38,isle,15,Ink,MiddleCenter,0,TapeTilt(iw,38));
            ui.Title(57,66,294,46,MissionCounter(),23,Lagoon,MiddleLeft,2.2f);
        } else {
            Sheet(39,32,329,91,Glass);
            ui.Label(57,39,294,35,"0"+(chosen+1)+"     "+IslandName(chosen),17,Soft,MiddleLeft);
            ui.Title(57,70,294,42,MissionCounter(),21,Lagoon,MiddleLeft,2);
        }
        Sheet(976,32,265,91,Glass);
        if(ui.Has("star") && ui.Has("chest")) {
            ui.Label(992,39,90,36,L("조각","Stars"),18,Amber,MiddleLeft);
            Icons("star",992+ui.Measure(L("조각","Stars"),18)+10,44,26,collected,3,2);
            ui.Art("chest",1188,40,ui.Wide("chest",32),32,tookVault?Color.white:new Color(.25f,.27f,.33f,.9f));
        } else {
            ui.Label(992,39,231,36,L("조각   ","Stars   ")+collected+" / 3",18,Amber,MiddleLeft);
            ui.Label(992,39,231,36,tookVault?L("금고 획득","VAULT ✓"):L("금고  —","VAULT —"),17,tookVault?Amber:Soft,MiddleRight);
        }
        if(easy || !Rings(992,77,35)) ui.Label(992,77,231,35,L("구조   ","Rescue   ")+(easy?"∞":rescuesLeft.ToString()),17,Soft,MiddleLeft);
        ui.Label(992,77,231,35,ClockText((int)elapsed),18,Paper,MiddleRight);
        if(guardian!=null && guardian.p.Alive) {
            Sheet(420,29,440,64,Glass,"warning_panel");
            bool open=EnemyVulnerable(guardian.p),taped=ui.Has("tape_lime");
            string who=open?guardian.p.name:L("카리용  ·  방어막","Carillon  ·  Shielded");
            float barY=taped?51:62;
            if(taped) {float w=ui.Measure(who,17,true)+76;Tape(640-w/2,84,38,who,17,open?Lime:Lagoon,w);}
            else ui.Label(436,31,407,32,who,17,Paper);
            if(!Bar(442,barY,396,20,guardian.p.hp/guardian.profile.hp,open?field.b:Lagoon)) {
                ui.Box(442,barY+5,396,12,Slate);
                ui.Box(442,barY+5,396*guardian.p.hp/guardian.profile.hp,12,open?field.b:Lagoon);
            }
        }
        if(!me.Alive) {
            Sheet(403,278,474,118,Glass,"panel_soft");
            bool buoy=ui.Art("buoy_base",418,291,90,90);
            if(buoy) ui.Gauge("buoy_fill",418,291,90,90,1-me.dead/Mathf.Max(.01f,seaCfg.respawn),UnityEngine.UI.Image.FillMethod.Radial360,null,null,null,(int)UnityEngine.UI.Image.Origin360.Top);
            ui.Label(buoy?470:410,284,buoy?400:460,104,L("피코가 구조 중   ","Pico to the rescue   ")+me.dead.ToString("0.0"),26,Lagoon);
            return;
        }
        Tanks();Reticle();
        if(me.flash>0 || me.hp<35) {
            var v=ColorOf(2);v.a=.85f;
            float d=me.hp<35?12:6;
            ui.Rect(0,0,d,720,v);ui.Rect(1280-d,0,d,720,v);ui.Rect(0,0,1280,d,v);ui.Rect(0,720-d,1280,d,v);
        }
        var target=CurrentGoal();
        if(target!=null) GuideTo(target.pos+Vector3.up*2.48f,complete?L("탈출","EXIT"):target.kind==SiteType.Vault?L("금고","VAULT"):L("신호","RELAY"),Lagoon);
        if(target?.kind==SiteType.Relay && (me.Pos-target.pos).sqrMagnitude<14) {
            if(!Bar(495,486,290,28,target.charge,Lagoon)) {
                ui.Box(495,489,290,24,Navy);
                ui.Box(500,494,280*Mathf.Clamp01(target.charge),14,Lagoon);
            }
        }
        foreach(var s in sites) {
            if(s.taken || target==s || (me.Pos-s.pos).sqrMagnitude>190) continue;
            if(s.kind==SiteType.Star && !WorldIcon(s.pos+Vector3.up*1.54f,"star",30)) Tag(s.pos+Vector3.up*1.54f,"★",Amber,20);
            if(s.kind==SiteType.Vault && !WorldIcon(s.pos+Vector3.up*1.84f,"chest",34)) Tag(s.pos+Vector3.up*1.84f,L("금고","VAULT"),Amber,17);
        }
        Watch closest=null;float nearest=9999;
        foreach(var w in sentries) if(w.p.Alive) {
            float d=(w.p.Pos-me.Pos).sqrMagnitude;
            if(d<nearest) {closest=w;nearest=d;}
            if(w==guardian || d>380 || Physics.Linecast(cam.transform.position,w.p.Eye,1)) continue;
            var p=cam.WorldToViewportPoint(w.p.Eye+Vector3.up*.98f);
            if(p.z<.4f || p.x<0 || p.x>1 || p.y<.16f || p.y>.81f) continue;
            float x=640+(p.x-.5f)*Mathf.Max(1280,720*cam.aspect),y=360-(p.y-.5f)*Mathf.Max(720,1280/cam.aspect);
            ui.Rect(x-28,y-4,56,9,Navy);
            ui.Rect(x-26,y-2,52*w.p.hp/w.profile.hp,5,w.p.showingWarning?Amber:field.b);
            if(w.p.showingWarning && !ui.Art("danger",x-17,y-44,34,34)) ui.Label(x-25,y-38,50,34,"!",25,Amber);
        }
        if(chosen==1 && closest!=null && !complete && nearest>70) GuideTo(closest.p.Eye+Vector3.up*1.53f,L("경비대","TARGET"),Amber);
        if(chosen==5 && activated>=2 && !complete && (guardian.p.Pos-me.Pos).sqrMagnitude>260) GuideTo(guardian.p.Eye+Vector3.up*2.5f,L("수호자","BOSS"),Amber);
        if(noticeTime>0) {
            bool art=ui.Has("box");
            float nx=art?410:364,ny=art?128:111,nw=art?460:552;
            var plate=Sheet(nx,ny,nw,51,Glass,"panel_soft");
            var line=ui.Title(nx+3,ny,nw-6,51,notice,20,Lime,MiddleCenter,2);
            if(plate) PopIn(Now-noticeAt,plate,line);
        }
        string shield=L("방어막    ","Shield    ")+me.shield.ToString("0.0")+" s";
        bool pad=Gamepad.current!=null;
        string key=pad?"↑":KeyName(prefs.bindings[6]);
        string status=support>0?support.ToString("0.0")+" s":L("사용 가능","READY");
        if(ui.Has("tape_cyan") && ui.Has("box")) {
            // Shield time on a cyan tape rising off the ink tank; the gadget docks above the special ring.
            if(me.shield>.05f) {
                float sw=ui.Measure(shield,17,true)+80;
                ui.Art("tape_cyan",40+5,526+7,sw,50,Shade);
                ui.Art("tape_cyan",40,526,sw,50);
                ui.Title(40,526,sw,50,shield,17,Ink,MiddleCenter,0,TapeTilt(sw,50));
            }
            Sheet(930,514,290,62,Glass);
            int g=logbook.gadget;
            if(!gearArt[g]) gearArt[g]=Resources.Load<Texture2D>("Covers/Gear"+g);
            if(gearArt[g]) {ui.Box(938,518,54,54,Slate);ui.Picture(941,521,48,48,gearArt[g]);}
            ui.Title(1002,516,210,32,Gadget(g),17,Paper,MiddleLeft,1.6f);
            ui.Title(1002,544,210,28,key+"   /   "+status,14,support>0?Soft:Lagoon,MiddleLeft,1.4f);
            // The chart key on a keycap under the mission box.
            string mapKey=pad?"LB":KeyName(prefs.bindings[4]);
            float kw=Mathf.Max(40,ui.Measure(mapKey,13,true)+20);
            ui.Box(44+3,136+4,kw,28,Shade);
            ui.Box(44,136,kw,28,new Color32(70,70,80,255));
            ui.Title(44,135,kw,28,mapKey,13,Paper,MiddleCenter,0);
            ui.Title(44+kw+8,135,200,28,L("지도 보기","View chart"),14,Paper,MiddleLeft,1.6f);
            return;
        }
        if(me.shield>.05f) {
            Sheet(42,556,262,39,Navy,"panel_soft");
            ui.Label(43,556,260,39,shield,17,Lagoon);
        }
        Sheet(429,613,422,69,Glass);
        ui.Label(437,616,406,32,key+"    "+Gadget(logbook.gadget)+"     /     "+status,17,support>0?Soft:Lagoon);
        ui.Label(437,645,406,32,(pad?"LB":KeyName(prefs.bindings[4]))+L("    지도 보기","    View chart"),15,Paper);
    }
    void GuideTo(Vector3 dest,string name,Color c) {
        var v=dest-me.Pos;int meters=Mathf.RoundToInt(new Vector2(v.x,v.z).magnitude);
        if(meters<=2) return;
        var p=cam.WorldToViewportPoint(dest);
        float x=640+(p.x-.5f)*Mathf.Max(1280,720*cam.aspect),y=360-(p.y-.5f)*Mathf.Max(720,1280/cam.aspect);
        if(p.z<.4f) {
            x=Vector3.Dot(v,cam.transform.right)<0?0:1280;y=332;
        }
        string msg=(x<125?"←  ":"")+name+"   "+meters+" m"+(x>1155?"  →":"");
        x=Mathf.Clamp(x,125,1155);y=Mathf.Clamp(y,189,545);
        if(Mathf.Abs(x-640)<108 && Mathf.Abs(y-360)<75) y=279;
        if(ui.Has("tape_dark")) {
            // A dark tape label with a pin dot under it pointing at the target.
            float tw=ui.Measure(msg,15,true)+50;
            ui.Art("tape_dark",x-tw/2+4,y-19+6,tw,38,Shade);
            ui.Art("tape_dark",x-tw/2,y-19,tw,38);
            ui.Title(x-tw/2,y-20,tw,38,msg,15,c,MiddleCenter,1.6f,TapeTilt(tw,38));
            ui.Circle(x,y+27,7,Color.black);
            ui.Circle(x,y+27,5,c);
        } else {
            ui.Box(x-80,y-19,160,38,Glass);
            ui.Label(x-80,y-20,160,38,msg,16,c);
            ui.Circle(x,y+23,5,c);
        }
    }
    void SeaMap() {
        // The bright sea is dimmed so the chart reads on its own.
        Scrim(.58f);
        Sheet(252,42,776,636,Glass,"blueprint");
        if(ui.Has("tape_cyan")) Tape(716,74,46,IslandName(chosen),22,Lagoon,290);
        else ui.Label(728,87,265,45,IslandName(chosen),24,Lagoon,MiddleLeft);
        ui.Label(728,137,263,42,MissionCounter(),18,Paper,MiddleLeft);
        const int wx=492,wy=361;
        Vector2 ScreenPoint(Vector3 p)=>new(wx+10.6f*p.x,wy-10.6f*p.z);
        var sea=court.island;
        // Decks as outlined teal slabs, markers as the sheets' icons, when the art is mapped.
        bool deck=ui.Has("box") && ui.Has("star") && ui.Has("chest");
        Color floor=new Color32(124,200,208,255);
        var slabs=new System.Collections.Generic.List<Rect>();
        foreach(var lane in sea.lanes) {
            var ends=sea.DeckEnds(lane.a,lane.b);
            Vector2 a=ScreenPoint(ends.a),b=ScreenPoint(ends.b);
            float w=Mathf.Max(40,Mathf.Abs(b.x-a.x)+1),d=Mathf.Max(40,Mathf.Abs(b.y-a.y)+1);
            slabs.Add(new Rect((a.x+b.x-w)*.5f,(a.y+b.y-d)*.5f,w,d));
        }
        foreach(var tile in sea.piers) {
            var p=ScreenPoint(tile.at);
            slabs.Add(new Rect(p.x-tile.w*5.3f,p.y-tile.d*5.3f,tile.w*10.6f,tile.d*10.6f));
        }
        // All decks cast one hard shadow first, then the lighter teal slabs go on top, so joined decks read as one island.
        if(deck) foreach(var r in slabs) ui.Box(r.x+6,r.y+8,r.width,r.height,Shade);
        foreach(var r in slabs) {
            if(deck) ui.Box(r.x,r.y,r.width,r.height,floor);
            else ui.Rect(r.x,r.y,r.width,r.height,Soft);
        }
        Color Icon(SiteType kind)=>kind switch {SiteType.Relay=>Lagoon,SiteType.Health=>Lime,SiteType.Exit=>Paper,SiteType.Vault=>Orchid,_=>Amber};
        string Mark(SiteType kind)=>kind switch {SiteType.Relay=>"ring_open",SiteType.Health=>"ring",SiteType.Exit=>"pin_anchor",SiteType.Vault=>"chest",_=>"star"};
        foreach(var s in sites) if(!s.taken) {
            var p=ScreenPoint(s.pos);
            string key=Mark(s.kind);
            if(deck && s.kind==SiteType.Relay) {ui.Circle(p.x,p.y,15,Color.black);ui.Circle(p.x,p.y,12,Lagoon);ui.Circle(p.x,p.y,5,Paper);}
            else if(deck && ui.Has(key)) {float h=s.kind==SiteType.Exit?40:34,w2=ui.Wide(key,h);ui.Art(key,p.x-w2/2,p.y-h/2-(s.kind==SiteType.Exit?12:0),w2,h);}
            else {ui.Circle(p.x,p.y,10,Navy);ui.Circle(p.x,p.y,7,Icon(s.kind));}
        }
        foreach(var w in sentries) if(w.p.Alive) {
            var p=ScreenPoint(w.p.Pos);
            if(deck && ui.Has("danger")) {ui.Circle(p.x,p.y,16,Paper);ui.Art("danger",p.x-14,p.y-14,28,28);}
            else ui.Circle(p.x,p.y,6,field.b);
        }
        var m=ScreenPoint(me.Pos);
        if(deck && ui.Has("squid")) {ui.Circle(m.x,m.y,17,Lime);ui.Art("squid",m.x-14,m.y-13,28,26,null,field.a);}
        else {
            ui.Circle(m.x,m.y,12,Navy);ui.Circle(m.x,m.y,9,field.a);
            ui.Label(m.x-12,m.y-13,24,26,"▲",14,Navy).rectTransform.localRotation=Quaternion.Euler(0,0,-me.yaw);
        }
        string[] legends={L("나","Player"),L("적","Patrol"),L("신호","Relay"),L("항로 조각","Star"),L("금고","Vault"),L("회복","Health"),L("탈출","Exit")};
        Color[] inks={field.a,field.b,Lagoon,Amber,Orchid,Lime,Paper};
        string[] marks={"squid","danger","ring_open","star","chest","ring","pin_anchor"};
        for(int i=0;i<7;i++) {
            // The legend draws each marker exactly as the map does.
            if(deck && i==2) {ui.Circle(744,228+i*49,15,Color.black);ui.Circle(744,228+i*49,12,Lagoon);ui.Circle(744,228+i*49,5,Paper);}
            else if(deck && i==1 && ui.Has("danger")) {ui.Circle(744,228+i*49,16,Paper);ui.Art("danger",730,214+i*49,28,28);}
            else if(deck && ui.Has(marks[i])) {float w2=ui.Wide(marks[i],30);ui.Art(marks[i],744-w2/2,213+i*49,w2,30,null,i==0?field.a:(Color?)null);}
            else ui.Circle(744,228+i*49,8,inks[i]);
            ui.Label(776,209+i*49,196,39,legends[i],18,Paper,MiddleLeft);
        }
        ui.Label(723,586,283,44,L("지도 키를 놓으면 닫힙니다.","Release map to close."),16,Soft,MiddleLeft);
    }
    void VoyageResult() {
        if(phase==Phase.End) {
            bool art=ui.Has(escaped?"ribbon_win":"ribbon_lose") && ui.Has("box");
            if(art) Scrim(.25f); else Sheet(337,271,606,151,Glass,"panel_soft");
            float drop=art?Drop(PhaseAge):0;
            if(art && escaped) for(int k=0;k<4;k++) {
                float t=PhaseAge-.3f-.07f*k;
                if(t<0) continue;
                float s=Mathf.LerpUnclamped(0,1,OutBack(t/.26f))*(46+14*(k%2));
                float px=k==0?330:k==1?950:k==2?400:880,py=k==0?250:k==1?262:k==2?420:410;
                ui.Art("splat_team",px-s/2,py-s/2,ui.Wide("splat_team",s),s,k%2==0?Lime:Lagoon);
            }
            // Upper third, so the character stays clear below; the run's time and stars on a tape under it.
            bool ribbon=Ribbon(escaped,380,150-drop,520,86);
            ui.Stamp(320,116-drop,640,154,escaped?"ALL ABOARD!":"SIGNAL LOST",ribbon?64:68,ribbon?Paper:escaped?Lime:Amber,ribbon?RibbonTilt(520,86):3,ribbon?5:0);
            if(ribbon && ui.Has("tape_dark")) {
                string run=ClockText(Mathf.CeilToInt(finishTime))+"   ·   "+L("조각  ","Stars  ")+collected+" / 3";
                // Pinned under the ribbon's right tail, clear of the character's face.
                float tw=ui.Measure(run,18,true)+90,rise=Drop(PhaseAge-.25f,-30),tx=380+520-tw+70,ty=150+86+10-drop-rise;
                ui.Art("tape_dark",tx+5,ty+7,tw,48,Shade);
                ui.Art("tape_dark",tx,ty,tw,48);
                ui.Title(tx,ty,tw,48,run,18,Lime,MiddleCenter,1.8f,TapeTilt(tw,48));
            }
            return;
        }
        bool last=chosen==Logbook.Count-1 && escaped;
        Backdrop(escaped?Lagoon:Amber);
        string verdict=escaped?(last?L("항로를 되찾았습니다","Passage restored"):L("탐사 완료","Mission complete")):L("구조 신호 끊김","Signal lost");
        string where="ISLAND    0"+(chosen+1)+"    /    "+IslandName(chosen);
        bool banner=escaped && ui.Has("ribbon_win") && ui.Has("tape_dark");
        if(!banner) Headline(verdict,where,escaped?Lagoon:Amber);
        Sheet(68,139,524,385,Navy,"rivet_panel");
        Sheet(621,139,591,385,Navy,"rivet_panel");
        if(banner) {
            // A clear gets the celebration ribbon across the top, in front of the panels' top edges and fully on screen;
            // the island rides a dark tape off its right tail.
            const float rh=60,rw=rh/118f*610,rx=640-rw/2,ry=52;
            float fall=Drop(PhaseAge,80);
            Ribbon(true,rx,ry-fall,rw,rh);
            ui.Title(rx-30,ry-5-fall,rw+60,rh+10,verdict+"!",last?28:40,Paper,MiddleCenter,4.5f,RibbonTilt(rw,rh),.18f);
            float tw=ui.Measure(where,15,true)+70;
            ui.Art("tape_dark",rx+rw+30+5,ry+40-fall+7,tw,40,Shade);
            ui.Art("tape_dark",rx+rw+30,ry+40-fall,tw,40);
            ui.Title(rx+rw+30,ry+40-fall,tw,40,where,15,Lagoon,MiddleCenter,1.6f,TapeTilt(tw,40));
        }
        if(!escaped || !Emblem(Rank(gradeEarned),331,236,248))
            ui.Stamp(94,160,474,237,escaped?Rank(gradeEarned):"RETRY",escaped?175:89,escaped?Amber:Soft,5);
        ui.Title(88,402,484,57,escaped?L("부품 획득  +","Parts  +")+partsWon:L("귀환하면 보상이 저장됩니다.","Extract to save your rewards."),22,escaped?Amber:Paper,MiddleCenter,escaped?2.5f:0);
        ui.Label(88,460,484,39,L("보유 부품   ","Balance   ")+logbook.parts,17,Soft);
        string[] captions={L("소요 시간","Time"),L("항로 조각","Stars"),L("금고","Vault"),L("격파","Tags"),L("다운","Downs")};
        string[] values={ClockText(Mathf.CeilToInt(finishTime)),collected+" / 3",tookVault?L("회수","Recovered"):"—",me.outs.ToString(),me.downs.ToString()};
        for(int i=0;i<5;i++) {
            ui.Label(650,167+i*51,525,46,captions[i],20,Soft,MiddleLeft);
            ui.Title(650,167+i*51,525,46,values[i],21,Paper,MiddleRight,2);
        }
        ui.Label(650,435,528,72,last?L("피코의 무전    여섯 불빛이 다시 이어졌어!\n이제 길 잃은 배들도 집에 돌아올 수 있어.","Pico    All six lights are shining!\nThe lost fleet can sail home."):
            escaped?L("S 등급    조각 3개 · 금고 회수 · 다운 없음","S rank    3 stars, vault, no downs"):L("피코의 방패를 장착하고 다시 도전해 보세요.","Try equipping Pico's shield."),17,Lagoon,MiddleLeft);
        Footer(saveHealth==""?null:SaveMessage());
    }
    void VoyageActions() {
        optionsLast=2;
        if(Tile(0,68,553,551,67,escaped?L("항해 지도로","Return to chart"):L("다시 도전","Retry"),21)) action=escaped?ReturnToSea:StartVoyage;
        if(Tile(1,643,553,569,67,escaped?L("같은 섬 다시 탐사","Replay island"):L("항해 지도로","Return to chart"),21)) action=escaped?StartVoyage:ReturnToSea;
    }
}
