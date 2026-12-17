using UnityEngine;
using UnityEngine.UI;

// Entrance and feedback motion for the skinned UI. Every effect is a pure function of real time since
// an event (page shown, focus moved, phase changed, value toggled), so it runs through pauses and
// slow motion and always ends exactly at rest. Nothing here touches gameplay state.
public partial class Drift {
    static float Now=>Time.unscaledTime;
    static float OutBack(float t) {t=Mathf.Clamp01(t);const float c1=1.70158f,c3=c1+1;float u=t-1;return 1+c3*u*u*u+c1*u*u;}
    static float OutCubic(float t) {t=Mathf.Clamp01(t);float u=1-t;return 1-u*u*u;}
    // Damped wobble: 1 at the event, about 0 after a quarter second.
    static float Wobble(float t)=>t<0 || t>.45f?0:Mathf.Exp(-t*12)*Mathf.Cos(t*30);

    float pageAt,focusAt,phaseAt,readyAt,noticeAt,flipAt,stepAt,ringAt,pinAt;
    int seenFocus=-1,flipId=-1,stepId=-1,stepDir,seenRescues=-1,pinIsland=-1;
    Page seenPage=Page.None;
    Phase seenPhase;
    bool seenReady;
    string seenNotice;
    float spShown;
    readonly bool[] squidAlive=new bool[16];
    readonly float[] squidAt=new float[16];
    float PageAge=>Now-pageAt;
    float PhaseAge=>Now-phaseAt;

    // Once per frame, before anything is drawn: note which events happened.
    void Motion() {
        if(Shown!=seenPage) {seenPage=Shown;pageAt=Now;flipId=stepId=-1;}
        if(focus!=seenFocus) {seenFocus=focus;focusAt=Now;}
        if(phase!=seenPhase) {seenPhase=phase;phaseAt=Now;}
        if(notice!=seenNotice) {seenNotice=notice;noticeAt=Now;}
        if(me==null) return;
        bool ready=me.meter>=1;
        if(ready!=seenReady) {seenReady=ready;readyAt=Now;}
        spShown=Mathf.Lerp(spShown,me.meter,1-Mathf.Exp(-14*Time.unscaledDeltaTime));
        if(Mathf.Abs(spShown-me.meter)<.002f) spShown=me.meter;
        for(int i=0;i<crew.Count && i<squidAlive.Length;i++) {
            bool alive=crew[i].Alive && !crew[i].left;
            if(alive!=squidAlive[i]) {squidAlive[i]=alive;squidAt[i]=Now;}
        }
        if(AtSea && seaCfg!=null) {
            if(seenRescues>=0 && rescuesLeft<seenRescues) ringAt=Now;
            seenRescues=rescuesLeft;
        } else seenRescues=-1;
    }
    void Flip(int id) {flipId=id;flipAt=Now;}
    void Step(int id,int d) {stepId=id;stepAt=Now;stepDir=d==0?1:d;}
    // Scale a group of graphics about their own centers.
    static void Scale(Vector3 s,params Graphic[] parts) {foreach(var g in parts) if(g) g.rectTransform.localScale=s;}
    // Pop in from a smaller size with overshoot, for notices and plates.
    static void PopIn(float age,params Graphic[] parts) {
        if(age>=.3f) return;
        float s=Mathf.LerpUnclamped(.82f,1,OutBack(age/.28f));
        Scale(new Vector3(s,s,1),parts);
    }
    // Vertical offset of something dropping into place.
    static float Drop(float age,float height=70)=>height*(1-OutBack(age/.36f));
}
