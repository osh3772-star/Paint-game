using System.Collections;
using UnityEngine;

public partial class Drift {
    public IEnumerator LeagueReview(FrameGrab grab,string prefix) {
        IEnumerator Still(string id) {
            yield return null;yield return null;
            if(grab.saving) yield return new WaitUntil(()=>!grab.saving);
            grab.Grab(prefix+"-"+id+".png");
            yield return new WaitUntil(()=>!grab.saving);
        }
        Go(Page.Setup);fillSeats=true;
        yield return Still("create");
        Go(Page.Solo);rule=Rule.Courier;
        yield return Still("solo");
        Time.captureDeltaTime=1f/36;
        Application.targetFrameRate=180;
        int failed=0;
        float duration=float.Parse(RunCheck.Arg("-jdDuration","65"),System.Globalization.CultureInfo.InvariantCulture);
        int start=int.Parse(RunCheck.Arg("-jdFirst","0")),stop=int.Parse(RunCheck.Arg("-jdLast","12"));
        for(int id=start;id<stop;id++) {
            int filterRule=int.Parse(RunCheck.Arg("-jdMatchFilter","-1"));
            if(filterRule!=-1 && filterRule!=id%3) continue;
            rule=(Rule)(id%3);mapIndex=id/3;
            string label=$"m{mapIndex}r{(int)rule}";
            cfg.duration=duration;cfg.countdown=1.95f;
            LocalGame();
            if(rule==Rule.Turf) yield return Still(label+"in");
            yield return new WaitUntil(()=>phase==Phase.Live);
            bool mid=false,play=false;int carried=0,maxCount=0,changes=0,last=-1;
            float span=0,maxShare=0;
            while(phase==Phase.Live && span<duration+2) {
                forced=Dummy(me);
                span+=Time.deltaTime;
                if(holder>=0) carried++;
                int owner=activeRule==Rule.Courier?holder:control;
                if(last!=owner) {changes++;last=owner;}
                maxCount=Mathf.Max(maxCount,Mathf.Max(tally[1],tally[2]));
                maxShare=Mathf.Max(maxShare,Mathf.Max(AShare,BShare));
                if(!play && span>5 && !grab.saving) {grab.Grab(prefix+"-"+label+".png");play=true;}
                if(!mid && span>12 && !grab.saving && (rule==Rule.Turf || control>0 || holder>=0)) {
                    grab.Grab(prefix+"-"+label+"mid.png");mid=true;
                }
                yield return null;
            }
            forced=null;
            yield return new WaitUntil(()=>phase==Phase.Score);
            bool valid=field.count[1]>=1000 && field.count[2]>=1000 && phase==Phase.Score && (rule==Rule.Turf || maxCount>0) && (rule!=Rule.Courier || maxCount>=100);
            if(!valid) failed++;
            Debug.Log($"DRIFT LEAGUE {label} pass={valid} dur={span:F2} faces={field.faces.Count} score={SummaryScore()} ink={field.count[1]}/{field.count[2]} controlChanges={changes} carrying={carried} most={maxShare:F2} goal={goalScore} cpu={crew.Count}");
            yield return Still(label+"out");
        }
        Leave();Go(Page.Journal);yield return Still("end");
        Debug.Log($"RESULT LEAGUE failures={failed} plays={logbook.Matches}");
        Application.Quit(failed==0?0:4);
    }
}
