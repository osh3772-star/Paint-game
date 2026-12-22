Shader "Drift/TideCity" {
 SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma target 3.5
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_TideMarks); SAMPLER(sampler_TideMarks);
 TEXTURE2D(_TideMural); SAMPLER(sampler_TideMural);
 TEXTURE2D(_TideSurface); SAMPLER(sampler_TideSurface);
 TEXTURE2D(_TideSurf); SAMPLER(sampler_TideSurf);
 TEXTURE2D(_TideRelief); SAMPLER(sampler_TideRelief);
 float4 _CourtTint[8];
 float _Coast;
 #include "TideLight.hlsl"
 struct V {float4 p:POSITION;float3 n:NORMAL; half4 c:COLOR; float3 mark:TEXCOORD2;};
 struct F {float4 p:SV_POSITION;float3 w:TEXCOORD0; half3 c:COLOR; half3 n:TEXCOORD1; float3 mark:TEXCOORD2;};
 F vert(V i) {
    F o;
    if(i.mark.z>11.99 && i.mark.z<12.99) {
        float t=_Time.y*2.1+i.p.x*.55+i.p.z*.41;
        i.p.xyz+=i.n*(dot(i.n,float3(.7,.1,.71))>0?1:-1)*(i.mark.y*(.17*sin(t-3.4*i.mark.y)+.06*sin(t*2.3+5*i.mark.x)));
        i.n=normalize(i.n+float3(.0,.32,.0)*cos(t-3.4*i.mark.y)*i.mark.y);
    } else if(i.mark.z>12.99 && i.mark.z<13.99) {
        float own=frac(i.mark.y*7.13),a=_Time.y*(.035+.05*i.mark.y);
        float beat=sin(_Time.y*(6+3*own)+own*6.28)*saturate(.35+sin(_Time.y*.5+own*9));
        i.p.y+=i.mark.x*(.10+.52*beat)-i.mark.x*i.mark.x*.16+1.2*sin(_Time.y*.31+own*6.28);
        float2 r;sincos(a,r.x,r.y);
        i.p.xz=float2(i.p.x*r.y-i.p.z*r.x,i.p.x*r.x+i.p.z*r.y);
    }
    o.w=TransformObjectToWorld(i.p.xyz);
    o.p=TransformWorldToHClip(o.w);
    o.n=TransformObjectToWorldNormal(i.n);
    o.c=i.c.rgb;
    o.mark=i.mark;
    return o;
 }
 half Frame(float2 f,float2 lo,float2 hi,float2 aa) {
    float2 w=smoothstep(lo-aa,lo+aa,f)*(1-smoothstep(hi-aa,hi+aa,f));
    return w.x*w.y;
 }
 half4 frag(F i):SV_Target {
    float3 p=i.w;
    // The water is a sky ray-plane intersection and intentionally writes no depth.
    clip(p.y+1.95);
    half3 n=normalize(i.n);
    half3 eye=SafeNormalize(_WorldSpaceCameraPos-p);
    float dist=distance(_WorldSpaceCameraPos,p);
    half3 light=SunDir;
    half open=SunOpen(p,n);
    int kind=(int)(i.mark.z+.002);
    float seed=frac(i.mark.z+.002)-.002;
    float2 uv=abs(n.y)>.55?p.xz:float2(p.x+p.z,p.y);
    float2 wide=fwidth(i.mark.xy);
    half4 patch=SAMPLE_TEXTURE2D(_TideSurface,sampler_TideSurface,uv*.126);
    half3 paint=i.c;
    half thin=0;
    UNITY_BRANCH if(kind==9) {
        float2 at=abs(n.y)>.72?p.xz:abs(n.x)>abs(n.z)?p.zy:p.xy;
        half4 crack=SAMPLE_TEXTURE2D(_TideSurf,sampler_TideSurf,at*float2(.043,.027));
        half4 broad=SAMPLE_TEXTURE2D(_TideSurf,sampler_TideSurf,at.yx*.0113+.31);
        float layer=(p.y+(broad.r-.5)*3.1+(crack.g-.5)*.9)*.47;
        half strata=smoothstep(.0,.16,abs(frac(layer)-.5))*.30+.70;
        half tone=frac(floor(layer+.5)*.377);
        half3 rock=paint*(.80+.40*tone)*strata*(1.06-.34*smoothstep(.16,.60,crack.a));
        half grass=smoothstep(.40,.56,n.y+(broad.g-.5)*.62+(patch.g-.5)*.34+i.mark.x);
        half3 turf=lerp(half3(.047,.205,.083),half3(.235,.430,.082),saturate(broad.b*.62+patch.r*.42));
        half beach=(1-smoothstep(-1.35,-.75,p.y+(broad.r-.5)*.8))*step(i.mark.y,.5);
        paint=lerp(rock,turf,grass);
        paint=lerp(paint,half3(.74,.60,.375)*(.82+.32*patch.r),beach);
        paint*=1-.42*smoothstep(.24,.40,grass)*(1-smoothstep(.45,.75,grass));
        n=normalize(n+half3((crack.r-.5)*.8,(broad.g-.5)*.35,(crack.g-.5)*.8)*(1-.6*grass));
        thin=.25*grass;
    } else UNITY_BRANCH if(kind==10) {
        float2 at=abs(n.y)>.62?p.xz:abs(n.x)>abs(n.z)?p.zy:p.xy;
        half4 leaf=SAMPLE_TEXTURE2D(_TideSurf,sampler_TideSurf,at*.09+seed*3);
        half tuft=.5;
        UNITY_BRANCH if(_Economy<.5) tuft=SAMPLE_TEXTURE2D_LOD(_TideRelief,sampler_TideRelief,at*.075+leaf.rg*.05,saturate(dist*.02)*3).b;
        else tuft=leaf.b;
        half clump=saturate(.55*smoothstep(.30,.72,leaf.r)+.75*smoothstep(.36,.66,tuft)-.15);
        paint*=lerp(half3(.42,.52,.60),half3(1.30,1.22,.92),clump*.62+.38*saturate(n.y*.6+.4));
        n=normalize(n+half3(leaf.r-.5,.12+.5*(tuft-.5),leaf.g-.5)*1.3);
        thin=.5;
    } else UNITY_BRANCH if(kind==11) {
        float rib=frac(uv.x*3.1)-.5;
        half slim=1-smoothstep(.10,.42,fwidth(uv.x*3.1));
        paint*=lerp(.92,.74+.40*smoothstep(.10,.22,abs(rib)),slim*(1-smoothstep(.5,.7,abs(n.y))));
        paint*=.84+.30*patch.b;
    }
    half vertical=saturate(n.y*.5+.5);
    half diffuse=smoothstep(-.37,.69,dot(n,light)+thin*.3)*lerp(.17,1,open);
    half3 reflectDir=reflect(-eye,n);
    half rim=1-saturate(dot(n,eye));
    half bounce=1-smoothstep(-1,3,p.y);
    half grain=(patch.r-.5)*(1-smoothstep(6,31,dist));
    half3 twilight=lerp(half3(1.018,1,.966),half3(.367,.459,.863),_Night);
    half3 c=paint*twilight*lerp(half3(.34,.465,.69),half3(1.06,1.038,.985),diffuse);
    c*=.81+.28*vertical+.43*grain;
    c+=half3(.014,.103,.128)*bounce*(1-vertical)*.58;
    c+=half3(.049,.107,.152)*rim*rim*(.42+.5*diffuse)*(1-thin);
    half glint=smoothstep(.96,.996,dot(reflectDir,light));
    c+=open*glint*.146*(1-_Night*.49)*(1-thin);
    half luminous=smoothstep(.52,.95,max(paint.r,max(paint.g,paint.b)))*step(thin,.01);
    c+=paint*luminous*_Night*.255;
    // UV3 carries scenery-specific masks and the classes of the larger surfaces.
    UNITY_BRANCH if(kind>0) {
       if(kind==7) c+=paint*(.62+2.1*_Night)*(1-seed);
       else UNITY_BRANCH if(kind<5) {
           half4 symbol=SAMPLE_TEXTURE2D(_TideMarks,sampler_TideMarks,i.mark.xy);
           half print=kind==1?symbol.r:kind==2?symbol.g:kind==3?symbol.b:symbol.a;
           c=lerp(c,half3(1.04,1,.84),print*.95);
           c+=paint*.16*_Night;
       } else UNITY_BRANCH if(kind==5) {
           // Backlit windows with narrow mullions, drawn on a single plane.
           float2 grid=frac(i.mark.xy);
           half2 pane=smoothstep(.016,.09,min(grid,1-grid));
           float fill=pane.x*pane.y;
           half lit=step(.48,frac(dot(floor(i.mark.xy),float2(.381,.537))));
           half sunLine=smoothstep(.2,.31,frac(i.mark.x*.44));
           half3 glass=lerp(half3(.041,.13,.237),half3(.28,.639,.917),diffuse*.43+.34*grid.y+.15*sunLine);
           glass=lerp(glass,lerp(half3(.029,.067,.179),half3(.93,.609,.218),lit),_Night);
           c=lerp(c,glass,fill);
       } else UNITY_BRANCH if(kind==6) {
           // Contact wake, aligned with the animated water rather than a circular pedestal.
           float2 drift=float2(.017,-.022)*_Time.y;
           half foam=SAMPLE_TEXTURE2D(_TideSurf,sampler_TideSurf,p.xz*.167+drift).a;
           clip(foam+i.mark.y*1.15-.42);
           c=lerp(half3(.052,.60,.60),half3(.876,1,1),smoothstep(.28,.61,foam+i.mark.y*.39));
           c*=lerp(half3(1,1,1),half3(.145,.409,.636),_Night);
       } else UNITY_BRANCH if(kind==8) {
           float4 r=frac(seed*float4(17.13,31.7,57.31,91.9)+.13);
           float2 id=floor(i.mark.xy),f=i.mark.xy-id,aa=min(wide*.7,.45);
           half4 h=frac(dot(id,float2(.3819,.5377))*float4(1,7.3,3.1,5.7)+r.xyzw);
           float2 lo=r.x<.34?float2(.05,.30):r.x<.68?float2(.24,.24):float2(.13,.10);
           float2 hi=r.x<.34?float2(.95,.82):r.x<.68?float2(.76,.82):float2(.87,.84);
           half close=1-smoothstep(.05,.22,max(wide.x,wide.y));
           c*=1-.16*close*(1-smoothstep(.03,.05,f.y))-.10*patch.b*smoothstep(.2,.9,1-f.y)*close;
           half hole=Frame(f,lo,hi,aa),surround=Frame(f,lo-.045,hi+.05,aa);
           half3 frame=lerp(c,r.y<.5?half3(.80,.86,.84)*(.42+.62*diffuse)*lerp(1,.42,_Night):c*.52,.85);
           c=lerp(c,frame,surround*close);
           float2 g=(f-lo)/(hi-lo);
           half3 sky=lerp(half3(.055,.17,.28),half3(.32,.66,.92),saturate(g.y*.55+.32*step(.5,frac(g.x*.5+g.y*.35+h.x))*step(h.y,.6)+.12*diffuse));
           half3 room=lerp(half3(.030,.060,.17),lerp(half3(1.0,.60,.20),half3(.98,.80,.46),h.z),step(.46,h.x));
           half3 glass=lerp(sky,room,saturate(_Night*1.25));
           half blind=step(h.w,.42)*step(1-(.25+.55*h.y),g.y);
           glass=lerp(glass,lerp(half3(.70,.74,.70),paint,.35)*(.35+.6*diffuse)*lerp(1,.55,_Night),blind*.85);
           half bars=step(abs(frac(g.x*(r.x<.34?3:r.x<.68?2:1)+.5)-.5),.035+wide.x)*step(.001,g.x)*step(g.x,.999);
           glass=lerp(glass,frame,bars*.8*close);
           glass*=1-.50*smoothstep(.80,.98,g.y)*(1-_Night*.6);
           c=lerp(c,glass,hole*(1-(.38+.2*_Night)*saturate((dist-28)*.022)*step(_Coast,.5)));
           UNITY_BRANCH if(_Economy<.5) {
           half shelf=step(.68,r.x)*step(.35,h.y)*Frame(f,float2(.06,.08),float2(.94,.40),aa);
           half rails=.55+.45*step(.3,frac(f.x*9));
           c=lerp(c,lerp(paint,half3(.75,.80,.78),.5)*(.30+.62*diffuse)*lerp(1,.45,_Night),shelf*lerp(.8,rails,close));
           half awning=step(r.x,.68)*step(h.z,.30)*Frame(f,float2(lo.x-.05,.66),float2(hi.x+.05,.90),aa);
           half3 cloth=lerp(half3(.86,.85,.78),lerp(_CourtTint[7].rgb,half3(.78,.17,.12),step(.5,r.w)),step(.5,frac(f.x*5)));
           c=lerp(c,cloth*(.38+.66*diffuse)*lerp(1,.42,_Night),awning*(.6+.4*close));
           half unit=step(.80,h.w)*Frame(f,float2(.62,.07),float2(.86,.21),aa);
           c=lerp(c,half3(.52,.56,.57)*(.32+.64*diffuse)*lerp(1,.4,_Night),unit);
           }
       } else UNITY_BRANCH if(kind==12 || kind==14) {
           float2 at=i.mark.xy;
           if(kind==12) at=float2(i.mark.x,1-i.mark.y);
           half4 d=SAMPLE_TEXTURE2D(_TideMural,sampler_TideMural,float2(at.x*.125,(seed*8+clamp(at.y,.02,.98))*.125));
           half4 m=saturate((d-.5)/max(12.8*max(wide.x,wide.y),.05)+.5);
           bool flag=kind==12;
           half3 art=flag?_CourtTint[7].rgb*.92:_CourtTint[2].rgb;
           art=lerp(art,_CourtTint[3].rgb,m.a);art=lerp(art,flag?_CourtTint[6].rgb:_CourtTint[4].rgb,m.r);
           art=lerp(art,flag?_CourtTint[2].rgb:_CourtTint[5].rgb,m.g);art=lerp(art,_CourtTint[6].rgb,m.b);
           if(flag) art=lerp(art,_CourtTint[6].rgb,1-smoothstep(.035,.045,min(at.y,1-at.y)));
           half hem=kind==12?0:1-Frame(at,float2(.03,.05),float2(1e4,.95),.01);
           art=lerp(art,_CourtTint[7].rgb,hem);
           c=art*twilight*lerp(half3(.40,.50,.68),half3(1.05,1.03,.98),diffuse)*(.90+.20*patch.r)+art*_Night*.22;
       } else if(kind==13) {
           c=paint*lerp(half3(1,1,1),half3(.42,.46,.86),_Night)*lerp(half3(.70,.81,.95),half3(1.08,1.06,1.03),vertical);
       } else UNITY_BRANCH if(kind==15) {
           float2 t=uv/float2(1.9,.95);t.x+=.5*fmod(abs(floor(t.y)),2);
           float2 f=(.5-abs(frac(t)-.5))*float2(1.9,.95);
           float px=max(fwidth(uv.x),fwidth(uv.y));
           half near=1-smoothstep(.05,.24,px);
           half seam=1-smoothstep(.014,.014+px*1.2,min(f.x,f.y));
           c*=lerp(1,(.86+.26*frac(dot(floor(t),float2(.723,.319))))*(1-.42*seam),near);
           c*=.80+.40*patch.r;
           c*=lerp(1,.58,(1-smoothstep(-1.9,-1.1,p.y+.5*(patch.b-.5)))*(1-vertical));
       } else UNITY_BRANCH if(kind==16) {
           float2 f=frac(i.mark.xy),e=min(f,1-f),aa=max(wide,.004);
           half pane=smoothstep(.035-aa.x,.035+aa.x,e.x)*smoothstep(.05-aa.y,.05+aa.y,e.y);
           half leaf=SAMPLE_TEXTURE2D(_TideSurf,sampler_TideSurf,i.mark.xy*float2(.19,.13)+seed).a;
           half grow=smoothstep(.46,.60,leaf+.42*(seed*1.0+.55-i.mark.y*.32));
           half3 inside=lerp(half3(.050,.34,.36),half3(.72,1.0,.62),saturate(.92-.24*i.mark.y+.25*frac(dot(floor(i.mark.xy),float2(.381,.537)))));
           inside=lerp(inside,half3(.018,.135,.115),grow*(.86-.40*saturate((dist-28)*.022)));
           inside=lerp(lerp(half3(.12,.36,.42),half3(.55,.82,.88),diffuse),inside,_Night);
           c=lerp(c,inside*.86+SkyLow(reflectDir)*.16*rim,pane);
       }
    }
    c*=.62+.38*smoothstep(-1.98,-.41,p.y);
    // A low mist keeps the background behind the players pale and quiet.
    c=lerp(c,SkyHorizon()*lerp(half3(.86,.90,.92),half3(1.35,1.5,1.25),_Night),.34*saturate((dist-26)*.03)*(1-smoothstep(1.5,15,p.y))*step(_Coast,.5));
    return half4(Atmos(c,p,_Coast>.5?.70:.80),1);
 }
 ENDHLSL
 }
 }
}
