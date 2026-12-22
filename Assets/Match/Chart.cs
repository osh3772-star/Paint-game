using UnityEngine;
using UnityEngine.InputSystem;
public partial class Drift {
    Texture2D chart;
    int[] sources;
    Color32[] mapPixels,hiPixels;
    byte[] cls,cls2,relief;
    float[] heights;
    Texture2D chartHi;
    const int W=144,H=216;
    float chartRefresh;
    int destination;
    bool opened;
    void BuildMap() {
        if(!chart) chart=new Texture2D(W,H,TextureFormat.RGBA32,false);
        sources=new int[W*H];mapPixels=new Color32[W*H];heights=new float[W*H];
        System.Array.Fill(heights,-9);
        foreach(var f in field.faces) {
            if(!f.scores) continue;
            for(int y=1;y<f.h;y+=3) for(int x=1;x<f.w;x+=3) {
                var v=f.Point(x,y);
                int u=Mathf.Clamp((int)((v.x+18)*4),0,W-1),w=Mathf.Clamp((int)((v.z+27)*4),0,H-1);
                int i=u+w*W;
                if(v.y<=heights[i]) continue;
                heights[i]=v.y;sources[i]=f.x+x+(f.y+y)*InkField.Size;
            }
        }
        Relief();
    }
    // Light from the upper left: raised decks are brighter with a lit rim and a cast shadow, ramps carry a rung per step.
    void Relief() {
        const int W2=W*2,H2=H*2;
        relief=new byte[W2*H2];
        float Up(int u,int w)=>heights[Mathf.Clamp(u/2,0,W-1)+Mathf.Clamp(w/2,0,H-1)*W];
        for(int w=0;w<H2;w++) for(int u=0;u<W2;u++) {
            float h=Up(u,w),s=1;
            if(h>-5) {
                s=1+.2f*Mathf.Clamp(h,-1,3);
                for(int d=1;d<=7;d++) if(Up(u-d,w+d)>h+.3f+.12f*d) {s*=.6f;break;}
                bool Drop(int x,int y)=>h-Up(x,y)>.3f && Up(x,y)>-5;
                if(Drop(u-1,w) || Drop(u-2,w) || Drop(u,w+1) || Drop(u,w+2)) s*=1.55f;
                else if(Drop(u+1,w) || Drop(u+2,w) || Drop(u,w-1) || Drop(u,w-2)) s*=.5f;
                else {
                    float dx=Mathf.Abs(Up(u+2,w)-Up(u-2,w)),dz=Mathf.Abs(Up(u,w+2)-Up(u,w-2));
                    if(Mathf.Max(dx,dz) is >.03f and <.6f && (int)(h/.26f)%2==0) s*=.8f;
                }
            }
            relief[u+w*W2]=(byte)Mathf.Clamp(s*100,0,255);
        }
    }
    void MapPanel() {
        if(sources==null) BuildMap();
        if(Time.unscaledTime>chartRefresh) {
            chartRefresh=Time.unscaledTime+.17f;
            Color32 a=field.a,b=field.b;
            bool art=ui.Has("box");
            Color32 wall=art?new Color32(206,208,216,255):(Color32)Navy,floor=art?new Color32(52,56,64,255):(Color32)Soft;
            if(art) {
                // Drawn like a printed stage plan at twice the sample grid: the class map is upscaled with EPX so ink
                // and block edges come out smooth rather than stair-stepped, then coloured: a mid-grey floor with a
                // faint grid, dark raised blocks with a black edge and a lit top lip, ink rimmed a shade darker.
                const int W2=W*2,H2=H*2;
                cls??=new byte[W*H];cls2??=new byte[W2*H2];hiPixels??=new Color32[W2*H2];
                if(!chartHi) chartHi=new Texture2D(W2,H2,TextureFormat.RGBA32,false){filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};
                for(int i=0;i<sources.Length;i++) {int v=sources[i]==0?255:field.cells[sources[i]];cls[i]=(byte)(v==255?3:v==1?1:v==2?2:0);}
                byte At(int u,int w)=>cls[Mathf.Clamp(u,0,W-1)+Mathf.Clamp(w,0,H-1)*W];
                for(int w=0;w<H;w++) for(int u=0;u<W;u++) {
                    byte P=At(u,w),A=At(u,w+1),B=At(u+1,w),C=At(u-1,w),D=At(u,w-1);
                    byte p1=P,p2=P,p3=P,p4=P;
                    if(C==A && C!=D && A!=B) p1=A;
                    if(A==B && A!=C && B!=D) p2=B;
                    if(D==C && D!=B && C!=A) p3=C;
                    if(B==D && B!=A && D!=C) p4=D;
                    int o=2*u+(2*w+1)*W2;
                    cls2[o]=p1;cls2[o+1]=p2;cls2[o-W2]=p3;cls2[o-W2+1]=p4;
                }
                Color32 ground=new(80,86,100,255),grid=new(90,96,112,255),block=new(44,47,57,255),lip=new(84,88,104,255),edge=new(12,12,16,255);
                Color32 rimA=Color32.Lerp(a,new Color32(0,0,0,255),.35f),rimB=Color32.Lerp(b,new Color32(0,0,0,255),.35f);
                for(int w=0;w<H2;w++) for(int u=0;u<W2;u++) {
                    int i=u+w*W2;byte c=cls2[i];
                    bool rim=(u+1<W2 && cls2[i+1]!=c) || (u>0 && cls2[i-1]!=c) || (w+1<H2 && cls2[i+W2]!=c) || (w>0 && cls2[i-W2]!=c);
                    if(c==3) {hiPixels[i]=rim?edge:w+3<H2 && cls2[i+3*W2]!=3?lip:block;continue;}
                    Color32 q=c==1?(rim?rimA:a):c==2?(rim?rimB:b):u%24==0 || w%24==0?grid:ground;
                    int k=c==0?relief[i]:50+relief[i]/2;
                    hiPixels[i]=new((byte)Mathf.Min(255,q.r*k/100),(byte)Mathf.Min(255,q.g*k/100),(byte)Mathf.Min(255,q.b*k/100),255);
                }
                chartHi.SetPixels32(hiPixels);chartHi.Apply(false,false);
            } else for(int i=0;i<sources.Length;i++) {
                int value=sources[i]==0?255:field.cells[sources[i]];
                mapPixels[i]=value==1?a:value==2?b:value==255?wall:floor;
            }
            chart.SetPixels32(mapPixels);chart.Apply(false,false);
        }
        Scrim(.58f);
        bool framed=MapFrame();
        if(!framed) ui.Box(333,28,614,658,Glass);
        bool taped=framed && ui.Has("tape_lime") && ui.Has("box");
        if(taped) {
            // The stage plate is outlined and casts the same hard shadow as the panels.
            ui.Rect(454+6,75+8,372,558,Shade);
            ui.Rect(454-3,75-3,378,564,Color.black);
        }
        ui.Picture(454,75,372,558,chartHi && ui.Has("box")?chartHi:chart);
        if(taped) {
            string head=L("경로 선택","Travel map");
            float hw=ui.Measure(head,22,true)+90;
            Tape(640-hw/2,14,50,head,22,Lime,hw);
        } else {
            if(framed) Backing(640,33,40,L("경로 선택","Travel map"),23);
            ui.Label(343,30,594,45,L("경로 선택","Travel map"),23,Lime);
        }
        if(activeRule==Rule.Zone) {
            for(int side=-1;side<=1;side+=2) {
                ui.Rect(588,353+side*52,104,3,Lime);
                ui.Rect(639+side*52,302,3,104,Lime);
            }
        } else if(activeRule==Rule.Courier) {
            ui.Circle(640+buoy.x*10.33f,354-buoy.z*10.33f,12,Amber);
            for(int side=1;side<=2;side++) ui.Box(616,348-CargoGoal(side).z*10.33f,48,11,ColorOf(side));
        }
        if(taped) for(int side=1;side<=2;side++) {
            float z=354+(side==1?1:-1)*cfg.spawnZ*10.33f;
            ui.Circle(640,z,17,Color.black);ui.Circle(640,z,14,ColorOf(side));ui.Circle(640,z,8,new Color32(24,24,30,255));
        }
        var point=destination==0?Pad(me):FindPilot(destination-1)?.Pos??Pad(me);
        if(taped) {
            // The chosen destination pulses in a lime ring; teammates are team-colour squids, the chosen one named on a tape.
            float px=640+point.x*10.33f,py=354-point.z*10.33f,pulse=1+.18f*Mathf.Sin(Time.unscaledTime*7);
            ui.Circle(px,py,22*pulse,Lime);
            ui.Circle(px,py,17*pulse,new Color32(16,16,20,255));
            foreach(var q in crew) if(q.team==me.team && !q.left && q.Alive) {
                float x=640+q.Pos.x*10.33f,y=354-q.Pos.z*10.33f;
                // A white disc keeps each squid readable on its own team's ink; mine has a lime rim.
                if(q==me) ui.Circle(x,y,19,Lime);
                ui.Circle(x,y,16,Paper);
                if(!ui.Art("squid",x-14,y-13,28,26,null,ColorOf(q.team))) ui.Box(x-9,y-9,18,18,q==me?Paper:Navy);
                if(q.id+1==destination) {
                    float nw=ui.Measure(q.name,14,true)+44;
                    ui.Art("tape_dark",x-nw/2,y-52,nw,32);
                    ui.Title(x-nw/2,y-52,nw,32,q.name,14,Lime,TextAnchor.MiddleCenter,1.4f,TapeTilt(nw,32));
                }
            }
        } else {
            foreach(var q in crew) if(q.team==me.team && !q.left && q.Alive) {
                float x=640+q.Pos.x*10.33f,y=354-q.Pos.z*10.33f;
                ui.Box(x-9,y-9,18,18,q==me?Paper:Navy);
                if(q.id+1==destination) ui.Label(x-60,y-37,120,27,q.name,17,Lime);
            }
            ui.Label(612+point.x*10.33f,324-point.z*10.33f,56,60,"◎",41,Lime);
        }
        if(taped) {
            bool pad=Gamepad.current!=null;
            string[] caps={"← →",pad?"A":KeyName(prefs.bindings[0]),pad?"LB":KeyName(prefs.bindings[4])};
            string[] words={L("목적지","Destination"),L("출발","Launch"),L("떼면 취소","Release to cancel")};
            float hw=HintsWidth(caps,words,34)+48;
            ui.Box(640-hw/2+6,640+8,hw,50,Shade);
            ui.Box(640-hw/2,640,hw,50,Charcoal);
            Hints(640-hw/2+24,648,34,caps,words);
        } else {
            if(framed) Backing(640,636,38,L("← →  목적지     점프  출발     지도 닫기  취소","← → Destination    Jump to launch    Release to cancel"),17);
            ui.Label(337,634,606,43,L("← →  목적지     점프  출발     지도 닫기  취소","← → Destination    Jump to launch    Release to cancel"),17,Paper);
        }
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
            int n=1,idx=0;
            foreach(var q in crew) if(q!=me && q.team==me.team && q.Alive && !q.left) {
                if(destination==q.id+1) idx=n;
                choices[n++]=q.id+1;
            }
            destination=choices[Wrap(idx+delta,n)];
            return new Orders{travel=o.jump?destination+1:0};
        }
        opened=false;
        return o;
    }
    void Travel(Pilot p,int option) {
        if(option<=0 || p.flight>0 || !p.Alive || !p.grounded) return;
        var ally=option==1?null:FindPilot(option-2);
        if(option!=1 && (ally==null || ally==p || !ally.Alive || ally.left || ally.team!=p.team || !ally.grounded)) return;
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
