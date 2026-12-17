using System.Collections;
using UnityEngine;
using static UnityEngine.Vector3;

// This driver supplies the same movement, fire and gadget orders as a player, without teleporting or changing damage.
public partial class Drift {
    public IEnumerator VoyageReview(FrameGrab grab,string prefix,bool play) {
        IEnumerator Shot(string label) {
            yield return null;yield return null;
            grab.Grab(prefix+"-"+label+".png");
            yield return new WaitUntil(()=>!grab.saving);
        }
        Go(Page.Hub);yield return Shot("hub");
        Go(Page.Chart);yield return Shot("chart");
        Go(Page.Workshop);yield return Shot("gear");
        Go(Page.HowTo);yield return Shot("guide");
        Go(Page.Brief);yield return Shot("brief");
        Go(Page.Journal);yield return Shot("log");
        Go(Page.Credits);yield return Shot("credits");
        Go(Page.Chart);
        bool ok=true;
        Application.targetFrameRate=120;
        Time.captureDeltaTime=play?1f/40:1f/30;
        for(int i=0;i<Logbook.Count;i++) {
            chosen=i;
            Embark();
            var route=new Footpaths();
            var home=court.island.home;
            foreach(var node in sites) {
                bool clear=route.Find(home,node.pos,out var _) && (route.Nearest(node.pos)-node.pos).magnitude<.8f;
                if(!clear) {Debug.LogError($"DRIFT no path island={i} kind={node.kind} target={node.pos} closest={route.Nearest(node.pos)}");ok=false;}
            }
            foreach(var g in sentries) if(!route.Find(home,g.p.Pos,out var _)) {Debug.LogError("DRIFT unreachable "+g.p.name);ok=false;}
            Debug.Log($"DRIFT sea={i+1} deckCells={route.validCount} sites={sites.Count} patrol={sentries.Count} inkFaces={field.faces.Count} open={ok}");
            yield return Shot("approach"+i);
            yield return new WaitUntil(()=>phase==Phase.Live);
            if(i==0 || i==2) {
                opened=true;forced=new Orders{chart=true};
                yield return Shot("chart"+i);
                opened=false;
            }
            if(!play) {
                forced=new Orders {move=Vector2.up,shoot=true};
                yield return new WaitForSeconds(2.37f);
                yield return Shot("pier"+i);
                forced=null;continue;
            }
            float refresh=-1,nextTick=8;
            Vector3 next=home,where=home;
            bool fired=false,waiting=false,taken=false,boss=false,gem=false;
            while(phase==Phase.Live && elapsed<149) {
                var goal=CurrentGoal();
                var enemy=NearestTarget(18);
                Vector3 dest=goal?.pos??escape.pos;
                if(goal==null) {
                    float near=float.PositiveInfinity;
                    foreach(var w in sentries) if(w.p.Alive && EnemyVulnerable(w.p)) {
                        float d=(w.p.Pos-me.Pos).sqrMagnitude;
                        if(d<near) {near=d;dest=w.p.Pos;}
                    }
                }
                float best=float.MaxValue;
                if(goal==null || goal==escape || chosen!=3 || activated!=0 || guardClock<.01f) foreach(var s in sites) {
                    if(s.taken || s.kind!=SiteType.Star && (s.kind!=SiteType.Vault || chosen==4 && activated<2)) continue;
                    float d=(s.pos-me.Pos).sqrMagnitude;
                    if(goal!=escape && (goal==null || d>(me.Pos-dest).sqrMagnitude+.5f)) continue;
                    if(d<best) {best=d;dest=s.pos;}
                }
                if(refresh<elapsed || (dest-where).sqrMagnitude>.6f) {
                    where=dest;refresh=elapsed+.17f;
                    if(!route.Find(me.Pos,dest,out next)) {Debug.LogError("DRIFT lost path "+me.Pos+" to "+dest);ok=false;break;}
                }
                Vector3 delta=next-me.Pos;delta.y=0;
                bool inRing=goal!=null && goal.kind==SiteType.Relay && (me.Pos-goal.pos).sqrMagnitude<1.9f;
                if(inRing) delta=zero;
                if(enemy!=null && goal==null && (enemy.p.Pos-me.Pos).sqrMagnitude<26) delta=zero;
                float yaw=me.yaw,pitch=32;
                if(enemy!=null) {
                    var diff=enemy.p.Eye-me.Pos;
                    float len=Mathf.Max(.82f,new Vector2(diff.x,diff.z).magnitude);
                    yaw=Mathf.Atan2(diff.x,diff.z)*Mathf.Rad2Deg-Mathf.Asin(.68f/len)*Mathf.Rad2Deg;
                    pitch=Mathf.Atan2(1.718f-diff.y,Mathf.Sqrt(len*len-.4624f))*Mathf.Rad2Deg;
                } else if(delta.sqrMagnitude>.022f) yaw=Mathf.Atan2(delta.x,delta.z)*Mathf.Rad2Deg;
                var local=Quaternion.Euler(0,-yaw,0)*ClampMagnitude(delta*3,1);
                if(me.tank<9) waiting=true;
                if(me.tank>84) waiting=false;
                forced=new Orders{move=new Vector2(local.x,local.z),
                    look=new Vector2(Mathf.DeltaAngle(me.yaw,yaw),me.pitch-pitch),
                    shoot=!waiting && (enemy!=null || me.ground!=1),dive=waiting,
                    special=enemy!=null && me.meter>=1,ping=enemy!=null && support==0?1:0};
                string capture=null;
                if(elapsed>2.66f && !fired) {capture="pier"+i;fired=true;}
                else if(!taken && warnings.Count>0) {capture="alert"+i;taken=true;}
                else if(!gem && collected>0 && activated>0) {capture="mid"+i;gem=true;}
                else if(!boss && i==5 && activated==2 && guardian.p.hp<1050) {capture="boss";boss=true;}
                if(capture!=null && !grab.saving) grab.Grab(prefix+"-"+capture+".png");
                if(elapsed>=nextTick) {
                    Debug.Log($"DRIFT step={i+1}/{elapsed:F1} pos={me.Pos} next={next} dest={dest} hp={me.hp:F0} tank={me.tank:F0} relay={activated} defend={guardClock:F1} stars={collected} box={tookVault} enemies={Threats()} target={enemy?.type} boss={guardian?.p.hp}");
                    nextTick+=8;
                }
                yield return null;
            }
            forced=null;
            if(phase==Phase.End) yield return new WaitUntil(()=>phase==Phase.Score);
            if(grab.saving) yield return new WaitUntil(()=>!grab.saving);
            yield return Shot("score"+i);
            Debug.Log($"DRIFT island={i+1} success={escaped} elapsed={elapsed:F1} found={collected} vault={tookVault} rank={gradeEarned} deaths={me.downs} parts={partsWon} total={logbook.parts}");
            if(!escaped || collected!=3 || !tookVault) {ok=false;break;}
            if(logbook.Upgrade(0)) Debug.Log("DRIFT tuned="+logbook.tuning[0]);
            ReturnToSea();yield return new WaitUntil(()=>!curtain.Busy);
            yield return Shot("unlocked"+i);
        }
        if(!AtSea) Go(Page.Journal);
        yield return Shot("end");
        Debug.Log($"RESULT VOYAGE played={play} pass={ok} completed={logbook.cleared} stars={logbook.Stars} parts={logbook.parts}");
        Application.Quit(ok?0:1);
    }
}

