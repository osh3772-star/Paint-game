using UnityEngine;
using System.Collections.Generic;
using static UnityEngine.Vector3;
using Unit=Passage.Unit;

[System.Serializable] public sealed class VoyageSettings {
    [System.Serializable] public class PatrolStats {public float hp,range,period,tell,power,radius,speed;}
    public PatrolStats[] units;
    public int rescues;
    public float restore,defend,respawn,gadgetRange,chargeRing,defenseRing,rescueShield;
}
public partial class Drift {
    enum SiteType { Relay, Star, Vault, Exit, Health }
    sealed class Site {
        public SiteType kind;
        public Vector3 pos;
        public Transform art,arm,ring,tick;
        public bool taken;
        public float charge;
    }
    VoyageSettings seaCfg;
    readonly List<Site> sites=new();
    readonly List<Watch> sentries=new();
    readonly List<Warning> warnings=new();
    Pilot buddy;
    Site escape;
    Watch guardian;
    Vector3 refuge;
    float elapsed,support,burstTime,guardClock,finishTime;
    bool complete,escaped,tookVault;
    int activated,collected,partsWon,gradeEarned,patrolWave;
    int rescuesLeft=>Mathf.Max(0,seaCfg.rescues-me.downs);
    void RaidReset() {
        buddy=null;escape=null;guardian=null;
        sites.Clear();sentries.Clear();warnings.Clear();
        complete=escaped=tookVault=false;
        elapsed=support=burstTime=guardClock=finishTime=0;
        activated=collected=partsWon=gradeEarned=patrolWave=0;
    }
    void StartVoyage() {curtain.Go(Embark);}
    void Embark() {
        practice=soloTest=false;
        seaCfg??=JsonUtility.FromJson<VoyageSettings>(Resources.Load<TextAsset>("Voyage").text);
        var passage=new Passage(chosen);
        ChangeStage(passage);
        page=Page.Play;overlay=Page.None;focus=0;optionsLast=0;
        TidyMarkers(true);
        me=AddPilot(0,1);me.localView=true;me.name=nick;me.kit=prefs.kit;
        refuge=passage.home;
        Rescue();
        buddy=new Pilot(0,1,court.root.transform,ColorOf(1),cfg,2,true);
        buddy.root.localScale=one*.5f;
        buddy.body.enabled=false;buddy.grounded=true;
        buddy.root.position=me.Pos+new Vector3(-1.2f,1.14f,.2f);
        if(buddy.art is Pico pico) pico.accessory=logbook.gadget==0?"KIT_Sonar_A":logbook.gadget==1?"KIT_Shield_A":"KIT_Pulse_A";
        foreach(var node in passage.relays) NewSite(SiteType.Relay,node,"OBJ_Relay_A");
        foreach(var star in passage.stars) NewSite(SiteType.Star,star,"COL_Star_A");
        foreach(var heal in passage.heals) NewSite(SiteType.Health,heal,"OBJ_Cell_A");
        NewSite(SiteType.Vault,passage.vault,"OBJ_Coffer_A");
        escape=NewSite(SiteType.Exit,passage.exit,"OBJ_Exit_A");
        foreach(var slot in passage.patrol) Guard(slot.kind,slot.at);
        Physics.SyncTransforms();
        shoulder.Follow(cam,me,1);
        phase=Phase.Countdown;remaining=2;
        audioBank.Play(Cue.Clock);
    }
    void ReturnToSea() {
        if(curtain.Busy) return;
        curtain.Go(()=>{
            bool next=escaped && chosen<Logbook.Count-1;
            ChangeStage(null);
            if(next) chosen++;
            overlay=Page.None;page=Page.Chart;Go(Page.Chart);
        });
    }
    void Rescue() {
        Respawn(me);me.Warp(refuge+up*.09f);
        me.shield=seaCfg.rescueShield;
        me.yaw=0;me.pitch=12;me.flight=0;me.held=false;
        FloorSplash(me,refuge,1.51f);
    }
    Site NewSite(SiteType kind,Vector3 pos,string id) {
        var s=new Site {kind=kind,pos=pos};
        if(splashes!=null) {
            var offset=kind==SiteType.Relay?forward*1.05f:zero;
            s.art=IslandArt.Fixture(id,court.root.transform,pos+offset,ColorOf(1));
            s.arm=s.art.Find(kind==SiteType.Vault?"Lid":"Rotor");
            float r=kind==SiteType.Exit?1.62f:kind==SiteType.Relay?(chosen==3?seaCfg.defenseRing:seaCfg.chargeRing):0;
            if(r>0) {
                s.ring=IslandArt.Ring(court.root.transform,pos,r,0xd4ff52,6,.16f);
                s.tick=IslandArt.Ring(court.root.transform,pos,r-.16f,0x2af9ef,0,.093f);
                s.tick.gameObject.SetActive(false);
                if(kind==SiteType.Exit) s.ring.gameObject.SetActive(false);
            }
        }
        sites.Add(s);return s;
    }
    void VoyageOut(Pilot p) {
        if(p!=me) {p.dead=9999;p.firing=false;return;}
        opened=false;me.dead=seaCfg.respawn;
        if(!easy && me.downs>seaCfg.rescues) EndVoyage(false);
    }
    void EndVoyage(bool success) {
        if(phase!=Phase.Live) return;
        escaped=success;
        if(success) {
            gradeEarned=(collected==3 && tookVault && me.downs==0)?3:(collected>=2 && me.downs<=1)?2:1;
            partsWon=logbook.Record(chosen,collected,Mathf.CeilToInt(elapsed),gradeEarned,tookVault);
            StoreJournal();
        }
        phase=Phase.End;remaining=1.45f;opened=false;finishTime=elapsed;
        me.firing=false;focus=0;noticeTime=0;
        if(buddy.art!=null) {buddy.art.celebrate=success;buddy.art.defeat=!success;}
        if(me.art!=null) me.art.celebrate=success;
        audioBank.Play(Cue.End);
    }
    void VoyageCamera(float dt) {
        if(phase==Phase.Score || phase==Phase.End) {
            if(escaped && me.Alive) {
                var pivot=me.Pos+up*1.14f;
                var pos=pivot+me.Facing*new Vector3(1.53f,.42f,3.6f);
                cam.transform.SetPositionAndRotation(pos,Quaternion.LookRotation(pivot-pos));
                cam.fieldOfView=49;
                me.Show(dt);buddy.Show(dt);
            }
            return;
        }
        if(phase==Phase.Countdown) {
            float x=remaining/2;
            var center=me.Pos+up*1.1f;
            var eye=center+new Vector3(3*x,1.1f+6*x,-4-5*x);
            cam.transform.SetPositionAndRotation(eye,Quaternion.LookRotation(center+forward*(2+10*x)-eye));
            cam.fieldOfView=64;return;
        }
        if(!me.Alive) return;
        shoulder.Follow(cam,me,dt);
    }
    void VoyageTick(float dt) {
        if(dt<=0) return;
        noticeTime-=dt;
        if(phase==Phase.Score) return;
        if(phase==Phase.End || phase==Phase.Countdown) {
            remaining-=dt;
            if(phase==Phase.Countdown) {AnimateSites(dt);me.Show(dt);FollowBuddy(dt);}
            if(remaining<=0) {
                if(phase==Phase.End) {phase=Phase.Score;return;}
                phase=Phase.Live;remaining=9999;
                Announce(AimText(chosen),2.5f);
            }
            return;
        }
        elapsed+=dt;remaining-=dt;support=Mathf.Max(0,support-dt);
        if(!me.Alive) {
            me.dead-=dt;
            if(me.dead<=0) {Rescue();audioBank.Play(Cue.Heal);Announce(L("피코가 구조했습니다","Rescued by Pico"));}
        } else {
            var input=Local();
            if(input.ping==1 && support<=0) TriggerGadget();
            input.ping=0;input.travel=0;
            TickPilot(me,input,dt);
            if(phase!=Phase.Live) return;
            if(me.Alive) {FollowBuddy(dt);Explore(dt);}
        }
        if(phase!=Phase.Live) return;
        foreach(var guard in sentries) if(guard.p.Alive) {
            Patrol(guard,dt);
            if(phase!=Phase.Live) return;
        }
        WarningsTick(dt);
        Resolve(dt);
        AnimateSites(dt);
        if(phase==Phase.Live) EvaluateMission();
    }
    void Explore(float dt) {
        if(!me.grounded && me.Pos.y<-.1f) return;
        foreach(var s in sites) {
            if(s.taken) continue;
            float r=(me.Pos-s.pos).sqrMagnitude;
            switch(s.kind) {
                case SiteType.Star:
                    if(r<1.28f) {collected++;Take(s,L("항로 조각  ","Star  ")+collected+" / 3");}break;
                case SiteType.Health:
                    if(r<1.37f && (me.hp<85 || me.tank<cfg.capacity*.45f)) {
                        me.hp=100;me.tank=cfg.capacity;Take(s,L("체력과 잉크 회복","Health and ink restored"));
                    }
                    break;
                case SiteType.Vault:
                    if(r<2.25f && (chosen!=4 || activated==2)) {tookVault=true;Take(s,L("금고 회수","Vault recovered"));}
                    else if(chosen==4 && activated<2 && r<3 && noticeTime<=0) Announce(L("두 신호기를 먼저 켜세요","Light both relays first"));
                    break;
                case SiteType.Exit:
                    if(r<2.12f && complete) {EndVoyage(true);return;}break;
                case SiteType.Relay:
                    float radius=chosen==3?seaCfg.defenseRing:seaCfg.chargeRing;
                    if(r>radius*radius || !me.grounded) break;
                    if(me.ground!=1) {
                        if(noticeTime<=0) Announce(L("발밑을 칠하세요","Paint underfoot"),1.1f);
                        break;
                    }
                    s.charge+=dt/(chosen==3?seaCfg.defend:seaCfg.restore);
                    if(chosen==3) guardClock=s.charge*seaCfg.defend;
                    if(s.charge>=1) {
                        activated++;refuge=s.pos+back*.4f;
                        FloorSplash(me,s.pos,radius);
                        Take(s,L("신호 복구  ","Signal  ")+activated+" / "+court.island.relays.Count);
                    }
                    break;
            }
        }
    }
    void Take(Site s,string msg) {
        s.taken=true;
        if(s.art && s.kind is SiteType.Star or SiteType.Health) s.art.gameObject.SetActive(false);
        if(s.ring) {s.ring.gameObject.SetActive(false);s.tick.gameObject.SetActive(true);}
        audioBank.Play(s.kind==SiteType.Health?Cue.Heal:s.kind==SiteType.Vault?Cue.Vault:Cue.Pickup);Announce(msg);
        splashes?.Splash(s.pos+up*.46f,1,14,2.5f);
    }
    void AnimateSites(float dt) {
        foreach(var s in sites) {
            if(!s.art) continue;
            if(s.kind==SiteType.Star) {
                s.art.localPosition=s.pos+up*(.82f+.12f*Mathf.Sin(elapsed*3.7f+s.pos.z));
                s.art.localRotation=Quaternion.Euler(6,elapsed*134,7);
            }
            if(s.arm) {
                if(s.kind==SiteType.Vault) {
                    if(s.taken) s.arm.localRotation=Quaternion.RotateTowards(s.arm.localRotation,Quaternion.Euler(s.arm.localPosition.z<0?-105:105,0,0),dt*158);
                } else s.arm.Rotate(up*(dt*(s.taken?24:117)),Space.Self);
            }
            if(s.ring && s.ring.gameObject.activeSelf) s.ring.Rotate(up*dt*23);
        }
    }
    void EvaluateMission() {
        if(complete) return;
        if(chosen==3 && patrolWave<2 && guardClock>=7+patrolWave*10) {
            var p=court.island;
            foreach(var s in sentries) {
                if(!s.p.Alive && s.type!=Unit.Ray) Revive(s,p.Point(3+(patrolWave&1)));
            }
            patrolWave++;
        }
        bool ready=chosen==1?Threats()==0:activated==court.island.relays.Count;
        if(chosen==4) ready&=tookVault;
        if(chosen==5) ready&=!guardian.p.Alive;
        if(!ready) return;
        complete=true;
        if(escape.ring) escape.ring.gameObject.SetActive(true);
        Announce(L("탈출 발판으로 이동하세요","Reach the exit pad"),3);
        audioBank.Play(Cue.Exit);
    }
    int Threats() {int count=0;foreach(var s in sentries) if(s.p.Alive) count++;return count;}
}

