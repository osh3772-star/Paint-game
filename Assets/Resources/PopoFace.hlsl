#ifndef POPO_FACE
#define POPO_FACE
// Drawn from distances so that lids, gaze and mouth move without extra bones. Tools/Popo/face.py is the same drawing.
half3 Dye(float r,float g,float b) {return SRGBToLinear(half3(r,g,b)/255);}
float Dome(float u,float a,float b) {return pow(saturate(1-pow(max(abs(u),1e-4),a)),b);}
struct Lid {float close,mood;};
float Upper(Lid l,float u,float h) {
    return lerp((.0555+h)*Dome(u,2.5,.435)*(1-.05*u),
        l.mood*.0555*(1-min(u*u,1))-.0111+h*Dome(u,2,.5),l.close);
}
// gaze.xy metres, gaze.zw lids. mood: smile, resolve, worry, brow. Returns the paint with its cover in a.
half4 PopoFace(float2 p,float2 depth,float4 gaze,float4 mood,float jaw,float cheer,out half wet) {
    float px=max(length(fwidth(p))*.72,1e-5);
    #define ON(d_) saturate(.5-(d_)/clamp(fwidth(d_),px*.5,px*2.5))
    half4 c=0;
    #define PUT(hue_,cover_) {half k_=(cover_);c.rgb=lerp(c.rgb,(hue_),k_);c.a=1-(1-c.a)*(1-k_);}
    float smile=mood.x,resolve=mood.y,worry=mood.z,brow=mood.w;
    float s=p.x<0?-1:1,ax=abs(p.x),y=p.y;
    float2 cheek=float2((ax-.150)/.041,(y+.080)/.025);
    PUT(Dye(255,132,112),exp(-dot(cheek,cheek)*1.05)*(.60+.14*smile))
    const float A=.0525,B=.0555;
    float ex=ax-.128,u=ex/A;
    float squeeze=resolve*(.17-.20*u)+worry*(.08+.15*u),shut=p.x<0?gaze.z:gaze.w;
    Lid lid;lid.close=saturate(shut+(1-shut)*clamp(squeeze,0,.5));lid.mood=-.30+.74*saturate(cheer+smile*.12);
    float top=Upper(lid,u,0),bot=-B*.92*Dome(u,2.4,.455),low=lerp(bot,top,smoothstep(.6,1,lid.close));
    float hole=max(max(y-top,low-y),(abs(u)-1)*A);
    half open=ON(hole)*(1-smoothstep(.9,1,lid.close));
    PUT(lerp(Dye(255,253,248),Dye(211,188,184),(1-smoothstep(-.004,.022,top-y))*.85),open)
    float k=1-.06*resolve-.05*worry+.04*smile;
    float2 look=float2(gaze.x*s,gaze.y)+float2(depth.x*s,depth.y)*.0085;
    float2 i=float2(ex+.0060,y+.0015)-look;
    float r=length(i/(float2(.0405,.0470)*k));
    half iris=open*ON((r-1)*.04);
    float t=1-smoothstep(-.042,.038,i.y);
    half3 body=lerp(Dye(91,36,16),Dye(247,154,30),pow(max(t,1e-3),1.1));
    float2 glow=(i+float2(0,.028))/float2(.021,.0125);
    body=lerp(body,Dye(255,206,87),exp(-dot(glow,glow))*.85);
    body=lerp(body,Dye(74,28,16),smoothstep(.86,1,r));
    PUT(body,iris)
    PUT(Dye(42,15,13),iris*ON((length((i-float2(0,.003))/float2(.0205,.0250))-1)*.022)*.96)
    PUT(Dye(42,15,13),iris*(1-smoothstep(-.002,.030,top-y))*.5)
    // The catch light stays with the sun on both eyes, so it is not mirrored.
    float2 g=float2(p.x-s*.122,y+.0015)-gaze.xy-depth*.0035;
    PUT(half3(1,1,1),open*ON(length((g-float2(.0135,.0215))*float2(1,.89))-.0108))
    PUT(Dye(255,247,230),open*ON(length(g+float2(.0160,.0205))-.0050)*.92)
    float uo=ex/(A+.0062),thick=.0125*(1-.22*lid.close);
    float over=Upper(lid,uo,thick)+.0060*smoothstep(.55,1,uo)*Dome(uo,8,.5);
    half lash=ON(max(max(y-over,top-y),(abs(uo)-1)*A));
    PUT(Dye(67,32,28),lash)
    PUT(Dye(169,112,90),ON(abs(y-bot+.0008)-.0010)*(1-smoothstep(.60,.92,abs(u)))*(1-smoothstep(.1,.5,lid.close))*.7)
    PUT(Dye(213,143,110),ON(abs(y-top-.0195)-.0009)*(1-smoothstep(.45,.8,abs(u)))*(1-lid.close)*.5)
    float sn,cs;sincos(-.06+.42*worry-.46*resolve,sn,cs);
    float2 b=float2(ax-.118+.007*resolve,y-(.0945+.011*brow-.015*resolve+.006*worry));
    b=float2(b.x*cs+b.y*sn,b.y*cs-b.x*sn);b.y+=5.5*b.x*b.x;
    PUT(Dye(168,80,44),ON(length(float2(max(abs(b.x)-.0140,0),b.y))-.0082-.0012*clamp(-b.x/.014,-1,1)))
    float happy=clamp(smile-1.7*worry,-1,1),my=y+.0760-.004*resolve;
    float W=(.0215+.0125*saturate(happy))*(1-.25*resolve)*(1-.22*worry),m=clamp(p.x/W,-1,1),side=abs(p.x)-W;
    float seam=.0120*happy*(1-.45*saturate(jaw))*(m*m-.5),deep=(.0025+.034*jaw)*Dome(m,2,.55);
    float inside=max(max(my-seam,seam-deep-my),side);
    half gate=smoothstep(.05,.16,jaw);
    half mouth=ON(inside)*gate;
    PUT(Dye(125,29,36),mouth)
    PUT(Dye(255,127,120),ON(max(inside+.0008,(length(float2(p.x/(W*.62),(my-seam+deep*1.02)/(deep*.52+1e-4)))-1)*.012))*gate)
    PUT(Dye(255,248,239),ON(max(inside+.0006,seam-my-.0042*smoothstep(.35,.8,jaw)))*gate*smoothstep(.4,.7,jaw))
    PUT(Dye(138,58,44),ON(length(float2(max(side,0),my-seam))-.0019))
    PUT(Dye(138,58,44),ON(max(abs(seam-deep-my)-.0011,side))*gate)
    wet=max(open,max(lash*.8,mouth*.6));
    #undef ON
    #undef PUT
    return c;
}
#endif
