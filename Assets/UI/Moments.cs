using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using static UnityEngine.TextAnchor;

public partial class Drift {
    // Bots carry " · CPU" in their name.
    static string Short(string name)=>name.EndsWith(" · CPU")?name.Substring(0,name.Length-6):name;
    readonly int[] numberSeen=new int[24];
    readonly string[] numberText=new string[24];
    string Number(int slot,int value,string suffix="") {
        if(numberText[slot]==null || numberSeen[slot]!=value) {numberSeen[slot]=value;numberText[slot]=value+suffix;}
        return numberText[slot];
    }
    string Percent(int slot,float value) {
        int tenths=Mathf.RoundToInt(value*10);
        if(numberText[slot]==null || numberSeen[slot]!=tenths) {numberSeen[slot]=tenths;numberText[slot]=tenths/10+"."+tenths%10+"%";}
        return numberText[slot];
    }
    string Clock(int slot,int seconds) {
        if(numberText[slot]==null || numberSeen[slot]!=seconds) {numberSeen[slot]=seconds;numberText[slot]=$"{seconds/60}:{seconds%60:00}";}
        return numberText[slot];
    }

    readonly List<(float x,float y,float at,Color tint)> bursts=new();
    Vector2? pressed;
    void Splash(float x,float y,Color tint) {
        if(calm) return;
        if(bursts.Count>5) bursts.RemoveAt(0);
        bursts.Add((x,y,Now,tint));
    }
    void DrawBursts() {
        for(int i=bursts.Count-1;i>=0;i--) {
            var b=bursts[i];
            float age=(Now-b.at)/.42f;
            if(age>=1) {bursts.RemoveAt(i);continue;}
            var c=b.tint;c.a=1-Mathf.Clamp01((age-.45f)/.55f);
            float size=Mathf.Lerp(30,96,OutCubic(age*1.6f)),wide=ui.Wide("splat_team",size);
            var splat=ui.Art("splat_team",b.x-wide/2,b.y-size/2,wide,size,c);
            if(splat) splat.rectTransform.localRotation=Quaternion.Euler(0,0,i*80);
            for(int j=0;j<7;j++) {
                float a=j*.9f+i,far=Mathf.Lerp(16,92,OutCubic(age))*(j%2==0?1:.72f),r=(j%3+4)*(1-age*.6f);
                ui.Circle(b.x+Mathf.Cos(a)*far,b.y+Mathf.Sin(a)*far+46*age*age,r,c);
            }
        }
    }

    static readonly string[] digits={"0","1","2","3","4","5","6","7","8","9","10"};
    void BigCount(float left,float cy,Color ink,float size=1) {
        int n=Mathf.Clamp(Mathf.CeilToInt(left),0,10);
        float part=1-(left-Mathf.Floor(left)),land=OutBack(part/.26f);
        ui.fade=1-Mathf.Clamp01((part-.8f)/.2f)*.65f;
        float splash=300*size*Mathf.LerpUnclamped(.55f,1,land),wide=ui.Wide(BigSplat,splash);
        var behind=ui.Art(BigSplat,640-wide/2,cy-splash/2,wide,splash,ink);
        if(behind) behind.rectTransform.localRotation=Quaternion.Euler(0,0,n*67);
        var digit=ui.Stamp(500,cy-90,280,180,digits[n],Mathf.RoundToInt(128*size),Paper,4,6);
        float s=calm?1:Mathf.LerpUnclamped(1.8f,1,land);
        Scale(new Vector3(s,s,1),digit);
        ui.fade=1;
    }

    void Notices() {
        if(noticeTime<=0 || notice==null || notice.EndsWith("  OUT")) return;
        float age=Now-noticeAt;
        if(notice=="GO!") {
            float land=OutBack(age/.22f),size=400*Mathf.LerpUnclamped(.4f,1,land),wide=ui.Wide(BigSplat,size);
            ui.fade=Mathf.Clamp01(noticeTime/.22f);
            ui.Art(BigSplat,640-wide/2,250-size/2,wide,size,ColorOf(me.team));
            var go=ui.Stamp(390,150,500,200,"GO!",150,Paper,5,7);
            float s=calm?1:Mathf.LerpUnclamped(2.1f,1,land);
            Scale(new Vector3(s,s,1),go);
            ui.fade=1;
            return;
        }
        Color tone=notice.StartsWith("TEAM A") || notice.StartsWith("TEAM 1")?ColorOf(1):notice.StartsWith("TEAM B") || notice.StartsWith("TEAM 2")?ColorOf(2):Lime;
        const float h=50,y=124;
        float w=Mathf.Max(300,ui.Measure(notice,31,true)+110);
        float shift=calm?0:-300*(1-OutBack(age/.26f))+260*Mathf.Pow(1-Mathf.Clamp01(noticeTime/.2f),2);
        ui.fade=Mathf.Min(Mathf.Clamp01(age/.08f),Mathf.Clamp01(noticeTime/.2f));
        float x=640-w/2+shift;
        if(ui.Has("ribbon_white")) {
            ui.Art("ribbon_white",x+7,y+9,w,h,Shade);
            ui.Art("ribbon_white",x,y,w,h,tone);
        } else ui.Box(x,y,w,h,Navy);
        ui.Title(x,y-5,w,h+10,notice,31,Paper,MiddleCenter,3.6f,RibbonTilt(h/118f*610,h));
        ui.fade=1;
    }

    void KillTags() {
        for(int i=tags.Count-1,row=0;i>=0;i--,row++) {
            var t=tags[i];
            float age=Now-t.at;
            if(age>2.4f) {tags.RemoveAt(i);continue;}
            string text=t.assist?L("도움!","Assist!"):Short(t.who.name)+L("  처치!","  splatted!");
            Color tone=t.assist?ColorOf(me.team):ColorOf(t.who.team);
            const float h=44;
            float w=ui.Measure(text,21,true)+88,x=640-w/2,y=616-row*50+(calm?0:36*(1-OutBack(age/.24f)));
            ui.fade=Mathf.Min(Mathf.Clamp01(age/.07f),1-Mathf.Clamp01((age-2.05f)/.35f));
            ui.Box(x+4,y+6,w,h,Shade);
            var plate=ui.Box(x,y,w,h,tone);
            var word=ui.Title(x+52,y-1,w-62,h,text,21,Paper,MiddleLeft,2.6f);
            float iw=ui.Wide("squid_out",40);
            var icon=ui.Art(t.assist?"medal":"squid_out",x+8,y+1,t.assist?ui.Wide("medal",40):iw,40,null,Color.Lerp(tone,Color.white,.45f));
            if(age<.3f && !calm) {float s=Mathf.LerpUnclamped(1.35f,1,OutBack(age/.26f));Scale(new Vector3(s,s,1),plate,word,icon);}
        }
        ui.fade=1;
    }

    void Wounds() {
        float hit=Now-woundAt;
        bool up=me.Alive;
        if(up && me.hp>=100 && hit>.3f) return;
        Color c=ColorOf(3-me.team);
        float gone=Mathf.Clamp01((Now-fallAt-.15f)/.65f),k=up?(100-me.hp)/100f:Mathf.Lerp(calm?.3f:1.3f,.3f,gone*gone*(3-2*gone));
        float s=(230+280*k)*(up && me.hp<35?Beat(1-Mathf.Repeat(Now*1.7f,1),.05f):1),jolt=hit<.3f && !calm?1-OutCubic(hit/.3f):0;
        s*=1+.4f*jolt;
        c.a=Mathf.Min(.95f,.32f+.45f*k+.3f*jolt);
        float w=ui.Wide(BigSplat,s),l=ui.Left,r=ui.Right,t=ui.Top,b=ui.Bottom;
        ui.Art(BigSplat,l-w*.5f,t-s*.46f,w,s,c);ui.Art(BigSplat,r-w*.5f,t-s*.48f,w,s,c);
        ui.Art(BigSplat,l-w*.48f,b-s*.54f,w,s,c);ui.Art(BigSplat,r-w*.54f,b-s*.52f,w,s,c);
    }

    Transform stageInk;
    readonly SpriteRenderer[] stageArt=new SpriteRenderer[3];
    int stageFrame=-9;
    float stageAt=-9;
    void StageInk(Color ink) {
        if(!stageInk) {
            var face=ui.Face(BigSplat);
            if(!face) return;
            stageInk=new GameObject("Stage ink").transform;stageInk.SetParent(transform,false);
            for(int i=0;i<3;i++) {
                var g=new GameObject("Splat").AddComponent<SpriteRenderer>();
                g.transform.SetParent(stageInk,false);g.sprite=face;g.sortingOrder=i-20;
                stageArt[i]=g;
            }
            stageAt=Now;
        }
        stageFrame=Time.frameCount;
        if(!stageInk.gameObject.activeSelf) {stageInk.gameObject.SetActive(true);stageAt=Now;}
        float land=OutBack((Now-stageAt)/.38f),unit=1/stageArt[0].sprite.bounds.size.y;
        for(int i=0;i<3;i++) {
            var t=stageArt[i].transform;
            float size=(i==1?1.5f:i==0?3.1f:3)*Mathf.LerpUnclamped(.72f,1,land)*unit;
            t.position=i==1?new Vector3(.98f,41.75f,1.62f):new Vector3(i==0?.07f:0,i==0?40.86f:40.95f,i==0?1.7f:1.6f);
            t.rotation=Quaternion.Euler(0,0,(i==1?-50:14)+(calm?0:3*Mathf.Sin(Now*.5f+i/2)));
            t.localScale=Vector3.one*size;
            stageArt[i].color=i==0?new Color(.05f,.05f,.08f,.32f):i==1?Color.Lerp(ink,Color.white,.4f):ink;
        }
    }
    void RestStage() {
        if(stageInk && stageInk.gameObject.activeSelf && stageFrame<Time.frameCount-2) stageInk.gameObject.SetActive(false);
    }
}
