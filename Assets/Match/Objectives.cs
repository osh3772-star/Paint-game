using System.IO;
using UnityEngine;
using static UnityEngine.Vector3;

public partial class Drift {
    public enum Rule:byte { Turf,Zone,Courier }
    Rule rule;
    Rule activeRule=>practice?Rule.Turf:rule;
    string ModeName=>RuleName(activeRule);
    string RuleName(Rule kind)=>kind switch {
        Rule.Zone=>L("거점 점령전","Zone control"),Rule.Courier=>L("부표 운반전","Buoy run"),_=>L("영역전","Turf battle")
    };
    string PlayHint()=>activeRule switch {
        Rule.Zone=>L("중앙을 60% 이상 칠해 점령하세요.\n더 오래 지킨 팀이 이깁니다.","Cover 60% of the center.\nHold it longer than the other team."),
        Rule.Courier=>L("최대 전진 거리로 득점하고 2골이면 승리합니다.\n잠수하거나 아군에게 도약하면 부표를 놓칩니다.","Advance the buoy. Two goals win.\nDiving or launching drops it."),
        _=>L("상대보다 넓게 바닥을 칠하세요.\n내 색에 잠수하면 잉크가 찹니다.","Cover more ground than the other side.\nDive in your own color to refill.")
    };
    int control,holder=-1,lastHolder=-1;
    public int[] tally=new int[3];
    int[] zoneSample;
    float zoneGap,zonePartial,dropTime,lockTime,buoyPulse;
    float AShare,BShare;
    Vector3 buoy,origin;
    Transform buoyModel,stageSigns;
    readonly float[] pickupGuard=new float[8];
    int goalScore=>activeRule==Rule.Courier?200:Mathf.Clamp(Mathf.RoundToInt(cfg.duration*.5f),20,90);
    bool SpecialRule=>activeRule!=Rule.Turf && !AtSea;
    bool ObjectiveTargetReached=>SpecialRule && (tally[1]>=goalScore || tally[2]>=goalScore);
    int RelativeScore(int team) {
        if(SpecialRule && tally[team]!=tally[3-team]) return tally[team]-tally[3-team];
        return field.count[team]-field.count[3-team];
    }
    string SummaryScore()=>SummaryScore(out _);
    string SummaryScore(out bool sameDisplay) {
        string Display(int team)=>SpecialRule?tally[team].ToString():$"{field.Percent(team):0.00}%";
        string a=Display(1),b=Display(2);
        sameDisplay=a==b;
        return $"{a}    /    {b}";
    }
    Vector3 CargoGoal(int team)=>new(0,0,team==1?19.4f:-19.4f);
    Vector3 Ground(Vector3 v) {
        var cast=new Vector3(v.x,7,v.z);
        return Physics.Raycast(cast,down,out var hit,9,1)?hit.point:v;
    }
    void PlaceObjectives() {
        if(stageSigns) {stageSigns.gameObject.SetActive(false);Destroy(stageSigns.gameObject);}
        control=0;holder=lastHolder=-1;tally[1]=tally[2]=0;
        zoneGap=zonePartial=lockTime=buoyPulse=AShare=BShare=0;dropTime=-1;
        System.Array.Clear(pickupGuard,0,pickupGuard.Length);
        origin=Ground(mapIndex==0?new Vector3(3,0,0):zero);
        buoy=origin;buoyModel=null;zoneSample=null;
        if(!SpecialRule) return;
        if(activeRule==Rule.Zone) {
            // A top-down grid samples only the highest reachable face at each point.
            var samples=new System.Collections.Generic.List<int>(1600);
            for(int z=0;z<40;z++) for(int x=0;x<40;x++) {
                Vector3 ray=new((x-19.5f)*.25f,7,(z-19.5f)*.25f);
                if(!Physics.Raycast(ray,down,out var hit,9,1)) continue;
                var face=field.Find(hit);if(face==null || !face.scores) continue;
                var q=face.Local(hit.point);
                int index=face.x+Mathf.Clamp((int)q.x,0,face.w-1)+(face.y+Mathf.Clamp((int)q.y,0,face.h-1))*InkField.Size;
                if(field.cells[index]!=255) samples.Add(index);
            }
            zoneSample=samples.ToArray();
        }
        if(splashes==null) return;
        stageSigns=new GameObject("Rule targets").transform;
        stageSigns.SetParent(court.root.transform,false);
        if(activeRule==Rule.Courier) {
            buoyModel=IslandArt.Buoy(stageSigns);
            for(int side=1;side<=2;side++) {
                var target=Ground(CargoGoal(side));
                IslandArt.Goal(stageSigns,target,ColorOf(side));
            }
        } else {
            for(int i=0;i<4;i++) {
                Vector3 at=Ground(new Vector3(i%2==0?-5:5,0,i<2?-5:5));
                if(!IslandArt.Use("ARN_Zone_A",stageSigns,at,Lime)) IslandArt.Pennant(stageSigns,at);
            }
        }
    }
    bool ObjectiveTick(float dt) {
        if(!SpecialRule) return false;
        if(activeRule==Rule.Zone) {
            zoneGap-=dt;
            if(zoneGap<=0) {
                zoneGap=.1f;
                int a=0,b=0;
                foreach(int i in zoneSample) {
                    switch(field.cells[i]) {case 1:a++;break;case 2:b++;break;}
                }
                AShare=a/(float)Mathf.Max(zoneSample.Length,1);BShare=b/(float)Mathf.Max(zoneSample.Length,1);
                int next=AShare>=.6f?1:BShare>=.6f?2:control==1 && AShare>=.42f?1:control==2 && BShare>=.42f?2:0;
                if(next!=control) {
                    control=next;zonePartial=0;
                    ControlChange();
                }
            }
            if(control!=0) {
                zonePartial+=dt;
                if(zonePartial>=1) {zonePartial-=1;tally[control]++;}
            }
        } else {
            lockTime-=dt;
            for(int j=0;j<pickupGuard.Length;j++) pickupGuard[j]-=dt;
            if(holder>=0) {
                var p=FindPilot(holder);
                if(p==null || p.left || !p.Alive || p.Diving || p.flight>0) {
                    lastHolder=holder;holder=-1;dropTime=7;lockTime=.95f;
                    buoy=Ground(buoy);if(Mathf.Abs(buoy.x)>17.6f || Mathf.Abs(buoy.z)>20.6f || buoy.y<-.6f) buoy=origin;
                    ControlChange();
                } else {
                    buoy=p.Pos;
                    var zone=CargoGoal(p.team);
                    int bank=tally[p.team]/100*100;
                    int distance=Mathf.Clamp(Mathf.FloorToInt(100*buoy.z/zone.z),0,99);
                    tally[p.team]=Mathf.Max(tally[p.team],bank+distance);
                    var d=buoy-zone;d.y=0;
                    if(d.sqrMagnitude<2.1f*2.1f && p.grounded) {
                        tally[p.team]=bank+100;holder=-1;lastHolder=-1;
                        buoy=origin;dropTime=-1;lockTime=1.5f;
                        GoalNotice(p.team);
                    }
                }
            } else {
                if(dropTime>0) {
                    dropTime-=dt;
                    if(dropTime<=0) buoy=origin;
                }
                Pilot nearest=null;float best=1.4f*1.4f;
                foreach(var p in crew) {
                    if(!p.Alive || p.left || p.Diving || p.flight>0 || !p.grounded || lockTime>0 && (lastHolder<0 || p.id==lastHolder)) continue;
                    float r=(p.Pos-buoy).sqrMagnitude;
                    if(r>=best) continue;
                    nearest=p;best=r;
                }
                if(nearest!=null) {
                    holder=nearest.id;dropTime=-1;
                    if(pickupGuard[holder]<=0) {
                        nearest.shield=Mathf.Max(nearest.shield,cfg.carryShield);
                        pickupGuard[holder]=6;
                    }
                    ControlChange();
                }
            }
        }
        return ObjectiveTargetReached;
    }
    void GoalNotice(int team) {
        Announce((team==1?"TEAM A":"TEAM B")+L("   득점!","   SCORES!"),1.4f);
        audioBank.Play(Cue.Alert);
    }
    void ControlChange() {
        string team=control==1?"A":"B";
        Announce(activeRule==Rule.Zone?(control==0?L("거점 중립","Zone neutral"):"TEAM "+team+L("  점령","  in control")):
            holder<0?L("부표 놓침","Buoy dropped"):holder==me.id?L("상대 골대로!","Head to the goal!"):L("부표 확보","Buoy taken"),1.25f);
        audioBank.Play(Cue.Clock);
    }
    void ObjectiveView(float dt) {
        Shader.SetGlobalFloat("_Zone",!AtSea && InMatch && activeRule==Rule.Zone?control+1:0);
        if(!buoyModel || AtSea || activeRule!=Rule.Courier) return;
        if(buoyModel.gameObject.activeSelf!=InMatch) buoyModel.gameObject.SetActive(InMatch);
        buoyPulse+=dt;
        var owner=holder>=0?FindPilot(holder):null;
        buoyModel.position=(owner?.Pos??buoy)+up*((owner==null?.44f:2.19f)+.14f*Mathf.Sin(buoyPulse*3.2f));
        buoyModel.localRotation=Quaternion.Euler(0,buoyPulse*90,0);
    }
    void ObjectiveHUD() {
        if(!SpecialRule || phase!=Phase.Live) return;
        string msg;
        Color c=Paper;
        if(activeRule==Rule.Zone) {
            msg=(control==0?L("중립","NEUTRAL"):"TEAM "+(control==1?"A":"B"))+"      "+$"{AShare:P0}   /   {BShare:P0}";
            c=control==0?Paper:Color.Lerp(Paper,ColorOf(control),.5f);
        } else {
            var carrier=holder>=0?FindPilot(holder):null;
            bool mine=carrier==me && !Spectating;
            msg=mine?L("골대까지 운반   /   잠수 시 놓침","Reach the goal   /   Stay above ink"):carrier==null?L("부표를 확보하세요","Pick up the buoy"):L("운반 중    ","Carrier    ")+carrier.name;
            if(!opened && me.Alive) {
                var pos=mine?CargoGoal(me.team):carrier?.Pos??buoy;
                GuideTo(pos+up*(mine?1.99f:carrier!=null?3.5f:1.59f),mine?L("골대","GOAL"):L("부표","BUOY"),Amber);
            }
            c=Amber;
        }
        float top=ClockSkinned?92:36;
        ui.Box(37,top,278,51,Glass);
        var label=ui.Label(46,top,260,51,msg,16,c);
        Fit(label,12);
    }
    void WriteObjective(BinaryWriter w) {
        if(!SpecialRule) return;
        w.Write((ushort)tally[1]);w.Write((ushort)tally[2]);w.Write((byte)control);
        w.Write((byte)(holder+1));Vec(w,buoy);w.Write(AShare);w.Write(BShare);
    }
    void ReadObjective(BinaryReader r) {
        if(!SpecialRule) return;
        int a=tally[1],b=tally[2],prev=control,carry=holder;
        tally[1]=r.ReadUInt16();tally[2]=r.ReadUInt16();control=r.ReadByte();
        holder=r.ReadByte()-1;buoy=Vec(r);AShare=r.ReadSingle();BShare=r.ReadSingle();
        if(control>2 || holder>7 || !float.IsFinite(buoy.sqrMagnitude+AShare+BShare)) throw new InvalidDataException();
        if(needsField || phase!=Phase.Live) return;
        if(activeRule==Rule.Courier && (a/100<tally[1]/100 || b/100<tally[2]/100)) GoalNotice(a/100<tally[1]/100?1:2);
        else if(prev!=control || holder!=carry) ControlChange();
    }
}

