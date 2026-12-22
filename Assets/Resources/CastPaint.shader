Shader "Drift/CastPaint" {
 Properties {
    _MainTex("Source",2D)="white"{}
    _Team("Team",Color)=(1,1,1,1)
    _Hair("Flexible locks",Float)=0
    _Fabric("Woven fabric",Float)=0
    _Gaze("Eye offset and lids",Vector)=(0,0,0,0)
    _Jaw("Lip opening",Float)=0
    _Swing("Motion",Vector)=(0,0,0,0)
    _Pigment("Painted mesh",Float)=0
    _SkinGain("Skin correction",Vector)=(1,1,1,1)
    _Gear("Hand tool",Float)=0
    _Heat("Warm parts",Float)=0
    _Ink("Chamber level, slope and stir",Vector)=(.78,0,0,0)
    _Mood("Smile, resolve, worry, brow",Vector)=(.8,0,0,0)
    _Cheer("Happy lids",Float)=0
    _Feel("Feeler lag",Vector)=(0,0,0,0)
    _Curl("Top curl lag",Vector)=(0,0,0,0)
    _Perk("Feeler reach",Float)=0
 }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 Cull Off
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma multi_compile_local _ _CREW
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
 TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
 CBUFFER_START(UnityPerMaterial)
 float4 _Team, _SkinGain;
 float4 _Swing,_Gaze;
 float _Pigment,_Hair,_Jaw,_Fabric;
 float4 _Ink;
 float _Gear,_Heat;
 float4 _Mood,_Feel,_Curl;
 float _Cheer,_Perk;
 CBUFFER_END
 #include "TideLight.hlsl"
 struct V {float4 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD0;float2 flags:TEXCOORD1;half4 col:COLOR;
 #if _CREW
    float2 extra:TEXCOORD2;
 #endif
 };
 struct F {float4 p:SV_POSITION;half3 n:TEXCOORD0;float3 w:TEXCOORD1;float4 uv:TEXCOORD2;half3 base:TEXCOORD3;
 #if _CREW
    float2 extra:TEXCOORD4;
 #endif
 };
 #if _CREW
 #include "PopoFace.hlsl"
 // Petals trail, feelers and curl bend from the root. extra: petal freedom, then feeler (+) or curl (-) length.
 float3 Trail(float3 w,float3 at,float2 k) {
    float feel=max(k.y,0),curl=max(-k.y,0),side=at.x<0?-1:1;
    float wave=sin(2.9*_Time.y+_Swing.w+8*at.x-6*at.y);
    w+=k.x*(_Swing.xyz+float3(.006,.008,.004)*wave);
    float3 up=TransformObjectToWorldDir(float3(side*.30,1,0),false);
    float twitch=pow(saturate(sin(1.31*_Time.y+_Swing.w+side*1.9)),24)*sin(31*_Time.y)*.014;
    float3 lean=_Feel.xyz+TransformObjectToWorldDir(float3(side*.012*wave+twitch,0,twitch),false);
    feel*=feel;curl*=curl;
    w+=feel*(lean+up*(_Perk-2.6*dot(lean,lean)))+curl*(_Curl.xyz-up*2*dot(_Curl.xyz,_Curl.xyz));
    return w;
 }
 #endif
 F vert(V i) {
    F o;o.w=TransformObjectToWorld(i.p.xyz);
    #if _CREW
    if(_Hair>.5) o.w=Trail(o.w,i.p.xyz,i.extra);
    else if(_Fabric>.5) o.w+=i.extra.x*i.extra.x*_Swing.xyz;
    o.extra=i.extra;
    #else
    if(_Hair>.5) {
        float3 r=o.w-TransformObjectToWorld(float3(0,0,0));
        float loose=smoothstep(.229,.494,length(r))*(1-smoothstep(-.04,.26,dot(r,TransformObjectToWorldDir(float3(0,1,0)))));
        float wave=sin(3.62*_Time.y+_Swing.w+9*r.x-6*r.y);
        o.w+=loose*(_Swing.xyz+float3(.009,.011,.005)*wave);
    }
    #endif
    o.p=TransformWorldToHClip(o.w);
    o.n=TransformObjectToWorldNormal(i.n);
    o.uv=float4(i.uv,i.flags*_Pigment);
    if(o.uv.w < -1.5 && o.uv.w > -3.5) {
        float lid=o.uv.w > -2.5?_Gaze.z:_Gaze.w;
        o.uv.xy+=float2(-_Gaze.x*.75/196,((o.uv.z-1)*100*lid-_Gaze.y)/392);
        o.uv.z=0;
    }
    half3 pigment=lerp(half3(1,1,1),i.col.rgb,_Pigment);
    #if !defined(UNITY_COLORSPACE_GAMMA)
    pigment=SRGBToLinear(pigment);
    #endif
    o.base=pigment;
    return o;
 }
 #include "Gear.hlsl"
 half4 frag(F i):SV_Target {
    UNITY_BRANCH if(_Gear>.5) return GearPaint(i);
    half4 atlas=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv.xy);
    // UV2.x is negative on skin and positive on team-dyed parts.
    // The face alpha controls tint. The eyelid and lip geometry has its own atlas charts.
    if(i.uv.w < -4.5) atlas.rgb=lerp(half3(.083,.012,.031),atlas.rgb,smoothstep(.05,.42,_Jaw));
    half3 tex=atlas.rgb*i.base*lerp(half3(1,1,1),_SkinGain.rgb,saturate(-i.uv.z)*atlas.a);
    float3 n=normalize(i.n),v=normalize(_WorldSpaceCameraPos-i.w);
    n*=dot(n,v)<0?-1:1;
    half3 sun=normalize(float3(-.69,1,.385)+.6*v);
    half d=dot(n,sun);
    half skin=saturate(-i.uv.z)*atlas.a;
    half eye=step(i.uv.w,-.5)*max(1-atlas.a,step(i.uv.w,-1.5));
    #if _CREW
    if(_Hair+_Fabric<.5) {
        float3 dx=ddx(i.w),dy=ddy(i.w);float2 ex=ddx(i.extra),ey=ddy(i.extra);
        float3 right=(dx*ey.y-dy*ex.y)*sign(ex.x*ey.y-ey.x*ex.y),up=cross(n,right)*-1;
        up*=dot(up,(dy*ex.x-dx*ey.x)*sign(ex.x*ey.y-ey.x*ex.y))<0?-1:1;
        float2 depth=float2(dot(normalize(right+1e-6),v),dot(normalize(up+1e-6),v))/max(dot(n,v),.45);
        half wet;
        half4 art=PopoFace(i.extra,clamp(depth,-1.2,1.2),_Gaze,_Mood,_Jaw,_Cheer,wet);
        half here=step(-.19,i.extra.y)*step(abs(i.extra.x),.24)*saturate(-i.uv.z);
        tex=lerp(tex,art.rgb*i.base,art.a*here);
        eye=wet*here;
    }
    #endif
    half3 hue=_Team.rgb*(.19+dot(tex,half3(.28,.53,.19)));
    #if _CREW
    // Light bleeds through the thin tips where the dye runs out.
    half dye=saturate(i.uv.z)*atlas.a;
    half3 paint=lerp(tex,hue,dye);
    paint*=lerp(half3(1,1,1),_Team.rgb/max(max(_Team.r,_Team.g),max(_Team.b,.01)),1.3*dye*(1-dye));
    #else
    half3 paint=lerp(tex,hue,saturate(i.uv.z)*_Team.a*lerp(1,.34,_Hair));
    #endif
    half3 shade=lerp(half3(.47,.46,.68),half3(.77,.52,.48),skin);
    half3 diffuse=lerp(shade,half3(1.04,1.025,.995),smoothstep(-.32,.16,d));
    diffuse*=lerp(.95,1.14,smoothstep(.19,.83,d));
    // Broad warm skin transition and cooler edges on the sides of the cheeks.
    half wrap=saturate(.57+.55*d);
    half3 flesh=lerp(half3(.69,.39,.40),half3(1.12,1.04,.98),wrap);
    flesh+=half3(.05,.024,.013)*smoothstep(.45,.68,d);
    diffuse=lerp(diffuse,flesh,skin);
    half3 c=paint*lerp(diffuse,half3(1,1,1),eye*.91);
    // The shade of a block climbs the body from the feet. Never darker than this, so
    // that a rival waiting behind cover stays readable.
    half open=SunOpen(i.w,0);
    c*=lerp(half3(.62,.70,.86),half3(1,1,1),open);
    half rim=1-saturate(dot(n,v));rim*=rim;rim*=rim;
    half shine=saturate(dot(n,normalize(sun+v)));
    half lacquer=saturate(i.uv.w);
    half3 glint=lerp(half3(.95,.90,.89),half3(.60,.87,1),_Night);
    half band=smoothstep(.967,.99,shine)+.42*smoothstep(.993,.999,shine);
    c+=glint*lacquer*((.104-.058*_Hair)*band+.024*smoothstep(.825,.96,shine));
    c+=rim*(paint*.127+glint*(.012+lacquer*.051));
    if(i.uv.w < -1.5 && i.uv.w > -3.5) {
        float2 q=(i.uv.xy-float2(.375,.5))*float2(196/.75,392)/float2(34,42);
        float3 dome=normalize(n+float3(q.x,q.y,0)*.545);
        float gloss=saturate(dot(dome,normalize(v+sun)));
        c+=glint*(.26*pow(gloss,96)+.074*pow(gloss,12))*(1-smoothstep(.6,1.2,dot(q,q)));
    }
    if(i.uv.w<-.5)c+=skin*half3(.028,.014,.011)*pow(shine,29);
    if(_Fabric>.5) {
        // Fade fine threads before they alias at gameplay distance.
        float2 thread=i.uv.xy*float2(186,208);
        float2 freq=fwidth(thread);
        float resolved=1-smoothstep(.18,.48,max(freq.x,freq.y));
        float2 yarn=sin(thread*6.2831853);
        c*=1+resolved*.029*(yarn.x+.57*yarn.y);
        half edge=1-saturate(dot(n,v));
        c+=glint*(.021+.029*saturate(d))*edge*edge;
    }
    if(_Hair>.5) {
        half sheen=smoothstep(.42,.59,n.y)*(1-smoothstep(.61,.72,n.y));
        half facing=smoothstep(.26,.83,dot(n,v));
        c+=facing*sheen*(.027*glint+.055*paint);
        c+=paint*.12*smoothstep(.46,.86,-n.y);
        c*=.92+.08*smoothstep(-.25,.04,n.y);
        c+=.021*glint*smoothstep(.95,.996,shine);
    }
    half contour=1-smoothstep(.05,.29,saturate(dot(n,v)));
    c*=1-contour*(.24+.13*_Hair)*(1-eye);
    c=lerp(c,c*half3(.63,.73,1.03)+rim*half3(.128,.078,.187),_Night*.79);
    if(i.w.y>39.97 && i.w.y<40.046)c*=.46+.54*smoothstep(.11,.568,length(i.w.xz));
    return half4(Atmos(c,i.w,.42),1);
 }
 ENDHLSL
 }
 }
}
