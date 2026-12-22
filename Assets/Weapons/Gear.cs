using System.Collections.Generic;
using UnityEngine;
using static UnityEngine.Mathf;

// Moving parts, ink chamber and warmth of one held tool. Everything here is picture: it reads the
// pilot and never writes to it. Part names come from Tools/Arms/arms.py.
public sealed class Gear {
    static readonly int inkID=Shader.PropertyToID("_Ink"),heatID=Shader.PropertyToID("_Heat");
    static readonly HashSet<string> tools=new() {"InkGun","shooter","roller","charger","bucket","gatling","bow","umbrella-shield",
        "dual-pistols","second-pistol","brush","sword","bomb","bounce-bomb","sticky-bomb","mine","smoke-canister","Smallfry"};
    // Shown where no team is known yet, such as the fitting room.
    public static readonly Color Sample=new(1,.40f,.27f,1);
    public static bool Is(string id)=>tools.Contains(id);

    sealed class Piece {
        public readonly Transform t;
        public readonly Vector3 at;
        public Piece(Transform t) {this.t=t;at=t.localPosition;}
        public void Slide(float metres)=>t.localPosition=at+Vector3.forward*metres;
    }
    readonly Dictionary<string,Piece> pieces=new();
    readonly Transform root;
    readonly string id;
    readonly Renderer[] all;
    readonly Renderer chamber;
    readonly MaterialPropertyBlock wet=new(),warm=new();
    Piece this[string name]=>pieces.TryGetValue(name,out var p)?p:null;

    float level=-1,stir,heat,shown=-1,spin,speed,wheel,wheelGoal,flex,pack,since=9;
    Vector2 slope,slopeSpeed,sway,swaySpeed;
    Vector3 last,velocity;
    bool started;
    public float Heat=>heat;
    // Counts the clicks of a turning ratchet, and how fast it turns.
    public int Clicks {get;private set;}
    public float Pace=>speed*.0008f;

    public Gear(string id,Transform model) {
        this.id=id;root=model;
        foreach(var t in model.GetComponentsInChildren<Transform>())
            if(t!=model) pieces[t.name]=new Piece(t);
        all=model.GetComponentsInChildren<Renderer>();
        var glass=this["Vial"];
        chamber=glass!=null?glass.t.GetComponent<Renderer>():null;
        if(id=="bucket") {
            var pot=this["Pot"].t;
            foreach(var name in new[]{"Vial","Ink"}) {
                this[name].t.SetParent(pot,true);
                pieces[name]=new Piece(this[name].t);
            }
        }
    }

    public void Fire() {
        heat=Min(1,heat+id switch {"InkGun"=>.055f,"shooter"=>.055f,"gatling"=>.05f,"charger"=>.8f,"bow"=>.5f,"umbrella-shield"=>.3f,"dual-pistols" or "second-pistol"=>.07f,_=>0});
        wheelGoal+=45;stir=1;since=0;
        slopeSpeed+=new Vector2(-root.forward.x,-root.forward.z)*(id is "charger" or "umbrella-shield" or "shooter"?5.5f:2.4f);
    }

    public struct Beat {
        public float tank,charge,kick,pump,travel,spread,swing,draw,sweep,pour,press;
        public bool firing,volley;
        public Vector3 hand;
    }

    public void Pose(in Beat b,float dt) {
        if(dt<=0) return;
        Slosh(b,dt);
        since+=dt;
        float stroke=Max(b.kick,b.pump),turned=spin;
        switch(id) {
            case "InkGun": this["Pump"].Slide(-.030f*stroke);break;
            case "shooter":
                float squeeze=.052f*stroke-.004f*Sin(Time.time*2.4f);
                this["Pump"].Slide(-squeeze);
                this["Bellows"].t.localScale=new Vector3(1+1.4f*squeeze,1+1.4f*squeeze,1-squeeze/.105f);
                break;
            case "roller":
                speed=b.sweep>.02f?1100:Lerp(speed,b.travel/(.165f*root.lossyScale.x)*Rad2Deg,1-Exp(-14*dt));
                spin=Repeat(spin+speed*dt,360);
                this["Drum"].t.localRotation=Quaternion.Euler(spin,0,0);
                break;
            case "charger":
                speed=Lerp(speed,b.charge>0?90+760*b.charge:0,1-Exp(-(b.charge>0?9:2.6f)*dt));
                spin=Repeat(spin+speed*dt,360);
                if((int)(spin/60)!=(int)(turned/60)) Clicks++;
                this["Spin"].t.localRotation=Quaternion.Euler(0,0,spin);
                this["Pump"].Slide(.022f*b.charge-.045f*stroke);
                break;
            case "gatling":
                speed=Lerp(speed,b.volley?1250:b.charge>0?120+980*b.charge:0,1-Exp(-(b.volley || b.charge>0?8:1.7f)*dt));
                spin=Repeat(spin+speed*dt,360);
                if(!b.volley && speed>40 && (int)(spin/60)!=(int)(turned/60)) Clicks++;
                this["Spin"].t.localRotation=Quaternion.Euler(0,0,spin);
                break;
            case "bow":
                flex=Lerp(flex,b.charge,1-Exp(-(b.charge<flex?90:20)*dt));
                // Limbs and string snap straight and ring out. The hand is far behind the string by then.
                float ring=Exp(-8.5f*since)*Cos(74*since),bend=11*flex-6*ring;
                this["LimbT"].t.localRotation=Quaternion.Euler(-bend,0,0);
                this["LimbB"].t.localRotation=Quaternion.Euler(bend,0,0);
                var top=this["StringT"].at;
                var nock=Vector3.Lerp(b.hand,root.TransformPoint(new Vector3(0,(top.y+this["StringB"].at.y)*.5f,top.z+.045f*ring)),b.draw*3);
                Cord("StringT","LimbT",1,nock);Cord("StringB","LimbB",-1,nock);
                break;
            case "umbrella-shield":
                this["Canopy"].t.localScale=new Vector3(b.spread,b.spread,Lerp(1.75f,1,Clamp01(b.spread*1.2f-.2f)));
                spin=Lerp(spin,wheelGoal*.5f,1-Exp(-13*dt));
                this["Canopy"].t.localRotation=Quaternion.Euler(0,0,spin);
                break;
            case "dual-pistols": case "second-pistol":
                wheel=Lerp(wheel,wheelGoal,1-Exp(-26*dt));
                if(wheel>3600) {wheel-=3600;wheelGoal-=3600;}
                this["Wheel"].t.localRotation=Quaternion.Euler(wheel,0,0);
                // The pistols are modelled facing the other way.
                this["Pump"].Slide(.024f*stroke);
                this["Hammer"].t.localRotation=Quaternion.Euler(38*stroke,0,0);
                break;
            case "brush":
                flex=Lerp(flex,b.swing,1-Exp(-15*dt));
                float whip=Clamp(flex-b.swing,-1.1f,1.1f);
                this["Bristles"].t.localRotation=Quaternion.Euler(-7*Abs(whip)-24*b.press,30*whip,0);
                this["Bristles"].t.localScale=new Vector3(1+.22f*b.press,1,1-.13f*b.press);
                break;
        }
        heat=Max(0,heat-dt*(b.firing?.16f:.62f));
        float glow=Max(Clamp01((heat-.30f)*1.45f),id is "charger" or "gatling" or "bow"?b.charge*b.charge*.9f:0);
        if(Abs(glow-shown)<.012f && (glow>0 || shown==0)) return;
        shown=glow;
        warm.SetFloat(heatID,glow);
        foreach(var r in all) if(r!=chamber) r.SetPropertyBlock(glow>0?warm:null);
    }

    void Cord(string cord,string limb,int side,Vector3 hand) {
        var line=this[cord];var arm=this[limb];
        var tip=arm.at+arm.t.localRotation*(line.at-arm.at);
        var toward=root.InverseTransformPoint(hand)-tip;
        line.t.localPosition=tip;
        line.t.localRotation=Quaternion.FromToRotation(Vector3.down*side,toward);
        line.t.localScale=new Vector3(1,toward.magnitude/.44f,1);
    }

    void Slosh(in Beat b,float dt) {
        float h=Min(dt,.033f);
        var at=root.position;
        var now=(at-last)/dt;
        if(!started || (at-last).sqrMagnitude>1) {now=velocity=Vector3.zero;started=true;}
        var push=Vector3.ClampMagnitude((now-velocity)/dt,60);
        last=at;velocity=now;
        for(int i=0;i<2;i++) {
            float s=h*.5f;
            slopeSpeed+=(-new Vector2(push.x,push.z)*3.2f-slope*210-slopeSpeed*5.2f)*s;
            slope=Vector2.ClampMagnitude(slope+slopeSpeed*s,.62f);
            var pull=root.InverseTransformDirection(push);
            swaySpeed+=(new Vector2(pull.z,-pull.x)*46-sway*120-swaySpeed*6)*s;
            sway=Vector2.ClampMagnitude(sway+swaySpeed*s,24);
        }
        stir=Clamp01(stir-dt*1.9f+push.magnitude*dt*.09f);
        float goal=Lerp(.055f,.86f,b.tank);
        level=level<0?goal:Lerp(level,goal,1-Exp(-9*dt));
        if(id=="bucket") {
            var pot=this["Pot"];var pool=this["Ink"];
            pot.t.localRotation=Quaternion.Euler(sway.x+58*b.pour,0,sway.y);
            float full=Lerp(-.075f,.036f,b.tank);
            pack=Lerp(pack,full,1-Exp(-9*dt));
            pool.t.localPosition=pool.at+Vector3.up*pack;
            var flat=Quaternion.FromToRotation(Vector3.up,new Vector3(-slope.x,1,-slope.y).normalized);
            pool.t.rotation=Quaternion.Slerp(root.rotation*pot.t.localRotation,flat*Quaternion.Euler(0,root.eulerAngles.y,0),.34f);
        }
        if(!chamber) return;
        wet.SetVector(inkID,new Vector4(level,slope.x,slope.y,stir));
        chamber.SetPropertyBlock(wet);
    }
}
