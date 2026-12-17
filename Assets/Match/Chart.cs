using UnityEngine;
using UnityEngine.InputSystem;
public partial class Drift {
    Texture2D chart;
    int[] sources;
    Color32[] mapPixels;
    const int W=144,H=216;
    float chartRefresh;
    int destination;
    bool opened;
    void BuildMap() {
        if(!chart) chart=new Texture2D(W,H,TextureFormat.RGBA32,false);
        sources=new int[W*H];mapPixels=new Color32[W*H];
        foreach(var f in field.faces) {
            if(!f.scores) continue;
            for(int y=1;y<f.h;y+=3) for(int x=1;x<f.w;x+=3) {
                var v=f.Point(x,y);
                int u=Mathf.Clamp((int)((v.x+18)*4),0,W-1),w=Mathf.Clamp((int)((v.z+27)*4),0,H-1);
                sources[u+w*W]=f.x+x+(f.y+y)*InkField.Size;
            }
        }
    }
    void MapPanel() {
        if(sources==null) BuildMap();
        if(Time.unscaledTime>chartRefresh) {
            chartRefresh=Time.unscaledTime+.17f;
            Color32 a=field.a,b=field.b;
            for(int i=0;i<sources.Length;i++) {
                int value=sources[i]==0?255:field.cells[sources[i]];
                mapPixels[i]=value==1?a:value==2?b:value==255?Navy:Soft;
            }
            chart.SetPixels32(mapPixels);chart.Apply(false,false);
        }
        bool framed=MapFrame();
        if(!framed) ui.Box(333,28,614,658,Glass);
        ui.Picture(454,75,372,558,chart);
        if(framed) Backing(640,33,40,L("경로 선택","Travel map"),23);
        ui.Label(343,30,594,45,L("경로 선택","Travel map"),23,Lime);
        if(activeRule==Rule.Zone) {
            for(int side=-1;side<=1;side+=2) {
                ui.Rect(588,353+side*52,104,3,Lime);
                ui.Rect(639+side*52,302,3,104,Lime);
            }
        } else if(activeRule==Rule.Courier) {
            ui.Circle(640+buoy.x*10.33f,354-buoy.z*10.33f,12,Amber);
            for(int side=1;side<=2;side++) ui.Box(616,348-CargoGoal(side).z*10.33f,48,11,ColorOf(side));
        }
        var target=destination>0?FindPilot(destination-1):null;
        bool selected=destination==0 || LandingAlly(me,target);
        foreach(var q in crew) if(q.team==me.team && !q.left && q.Alive) {
            float x=640+q.Pos.x*10.33f,y=354-q.Pos.z*10.33f;
            ui.Box(x-9,y-9,18,18,q==me?Paper:Navy);
            if(selected && q==target) ui.Label(x-60,y-37,120,27,q.name,17,Lime);
        }
        if(selected) {
            var point=target==null?Pad(me):target.Pos;
            ui.Label(612+point.x*10.33f,324-point.z*10.33f,56,60,"◎",41,Lime);
        }
        string hint=selected?L("← →  목적지     점프  출발     지도 닫기  취소","← → Destination    Jump to launch    Release to cancel")
            :L("목적지가 사라졌습니다.  ← →  다시 선택","Destination unavailable. Use ← → to choose again.");
        if(framed) Backing(640,636,38,hint,17);
        ui.Label(337,634,606,43,hint,17,Paper);
    }
    int[] choices=new int[6];
    Orders Local() {
        if(forced.HasValue) return forced.Value;
        if(debugPanel || overlay!=Page.None) {opened=false;return default;}
        var o=controls.Sample();
        if(AtSea) {opened=o.chart;return opened?default:o;}
        if(o.chart) {
            if(!opened) destination=0;
            opened=true;
            var k=Keyboard.current;var g=Gamepad.current;
            int delta=k?.rightArrowKey.wasPressedThisFrame==true || g?.dpad.right.wasPressedThisFrame==true?1:
                k?.leftArrowKey.wasPressedThisFrame==true || g?.dpad.left.wasPressedThisFrame==true?-1:0;
            return new Orders{travel=SelectTravel(delta,o.jump)};
        }
        opened=false;
        return o;
    }
    static bool LandingAlly(Pilot p,Pilot ally)=>
        ally!=null && ally!=p && ally.team==p.team && ally.Alive && !ally.left && ally.grounded && ally.flight<=0;
    int SelectTravel(int delta,bool launch) {
        int n=1,idx=destination==0?0:-1; // slot zero is the home pad
        foreach(var ally in crew) if(LandingAlly(me,ally)) {
            if(destination==ally.id+1) idx=n;
            choices[n++]=ally.id+1;
        }
        if(idx<0) {
            // Keep a lost target unselected until the player navigates or reopens the map.
            if(destination>=0) launch=false; // never redirect a confirm on the loss frame
            destination=delta==0?-1:choices[delta>0?0:n-1];
        } else destination=choices[Wrap(idx+delta,n)];
        return launch && destination>=0?destination+1:0;
    }
    void Travel(Pilot p,int option) {
        if(option<=0 || p.flight>0 || !p.Alive || !p.grounded) return;
        var ally=option==1?null:FindPilot(option-2);
        if(option!=1 && !LandingAlly(p,ally)) return;
        p.from=p.Pos;p.to=ally==null?Pad(p):ally.Pos+Vector3.up*.4f;
        p.flight=cfg.flyTime;p.firing=false;p.charge=0;p.rounds=0;
        p.body.enabled=false;
    }
    void Fly(Pilot p,float dt) {
        p.flight=Mathf.Max(0,p.flight-dt);
        float t=1-p.flight/cfg.flyTime;
        p.root.position=Vector3.Lerp(p.from,p.to,t)+Vector3.up*(cfg.flyHeight*4*t*(1-t));
        if(p.flight==0) {p.Warp(p.to);p.correct=true;p.lastPoint=p.Pos;p.lastMove=Time.realtimeSinceStartup;}
    }
    Material allyEcho;
    void Ally(Pilot ally) {
        if(ally.art==null)return;
        if(!Physics.Linecast(cam.transform.position,ally.Eye,1)) {ally.art.SetEcho(null);return;}
        if(!allyEcho) allyEcho=new Material(Resources.Load<Shader>("Echo"));
        Color c=ColorOf(ally.team);c.a=.52f;allyEcho.SetColor("_Tint",c);
        var pars=new RenderParams(allyEcho){camera=cam,receiveShadows=false,shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off};
        ally.art.Outline(pars);
    }
    void TeamOverlay() {
        foreach(var q in crew) {
            if(q.left || !q.Alive || q==me || q.team!=me.team || q.Hidden)q.art?.SetEcho(null);
            if(q.left || !q.Alive) continue;
            if(q.flight>0) Tag(q.to,"◎",ColorOf(q.team),42);
            if(q.team!=me.team) continue;
            if(q!=me && !q.Hidden) {
                Tag(q.Pos+Vector3.up*2.06f,q.name,Paper,16);
                Ally(q);
            }
            if(q.signalTime>0) Tag(q.Pos+Vector3.up*2.56f,q.signal==1?L("이쪽!","Here!"):L("좋아!","Nice!"),Lime,21);
        }
    }
    void Tag(Vector3 point,string text,Color color,int size) {
        var v=cam.WorldToViewportPoint(point);
        if(v.z<=.2f || v.x<0 || v.x>1 || v.y<0 || v.y>1) return;
        float x=640+(v.x-.5f)*Mathf.Max(1280,720*cam.aspect);
        float y=360-(v.y-.5f)*Mathf.Max(720,1280/cam.aspect);
        ui.Label(x-75,y-16,150,36,text,size,Navy);
        ui.Label(x-75,y-18,150,36,text,size,color);
    }
    void FollowView(float dt) {
        if(AtSea) {VoyageCamera(dt);return;}
        if(phase==Phase.Score) {Podium(dt);return;}
        if(phase==Phase.Countdown) {
            foreach(var p in crew) p.Show(dt);
            if(remaining>1.64f) {
                Vector3 center=new Vector3(0,1.05f,(me.team==1?-1:1)*cfg.spawnZ);
                var eye=center+me.Facing*new Vector3(.2f,.6f,4.5f+remaining*.28f);
                cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(center-eye));cam.fieldOfView=48;
                return;
            }
        }
        Pilot watch=me;
        if(!me.Alive && me.killer>=0) {
            var last=FindPilot(me.killer);
            if(last!=null && last.Alive && !last.left) watch=last;
        }
        shoulder.Follow(cam,watch,dt);
    }
}
