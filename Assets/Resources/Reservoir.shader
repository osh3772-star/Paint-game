Shader "Drift/Reservoir" {
 Properties {
    _ColorTeam("Pigment",Color)=(1,.37,.08,1)
    _LiquidState("Level, tilt and threshold",Vector)=(1,0,0,.46)
    [NoScaleOffset] _MainTex("Shell atlas",2D)="white" {}
    _Vessel("Shell centre",Vector)=(0,0,0,0)
    _VesselSize("Shell half size",Vector)=(1,1,1,0)
 }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma multi_compile_local _ _SHELL
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float4 _ColorTeam, _LiquidState, _Vessel, _VesselSize;
 CBUFFER_END
 #include "TideLight.hlsl"
 TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
 struct V { float4 p:POSITION; float3 n:NORMAL; float2 finish:TEXCOORD0; half4 col:COLOR;
 #if _SHELL
    float2 flags:TEXCOORD1;
 #endif
 };
 struct F {
    float4 p:SV_POSITION;
    half3 n:TEXCOORD0;
    float3 world:TEXCOORD1;
    half3 pigment:TEXCOORD2;
    float2 finish:TEXCOORD3;
    float3 lens:TEXCOORD4;
 #if _SHELL
    float2 uv:TEXCOORD5;
    float3 ray:TEXCOORD6;
 #endif
 };
 F vert(V i) {
    F o;
    o.world=TransformObjectToWorld(i.p.xyz);
    o.p=TransformWorldToHClip(o.world);
    o.n=TransformObjectToWorldNormal(i.n);
    o.pigment=i.col.rgb;
    #if !defined(UNITY_COLORSPACE_GAMMA)
    o.pigment=SRGBToLinear(o.pigment);
    #endif
    o.finish=i.finish;
    #if _SHELL
    o.finish=i.flags;
    o.uv=i.finish;
    o.lens=(i.p.xyz-_Vessel.xyz)/_VesselSize.xyz;
    o.ray=(i.p.xyz-TransformWorldToObject(_WorldSpaceCameraPos))/_VesselSize.xyz;
    #else
    o.lens=(i.p.xyz-float3(0,-.131,-.258))*float3(9.346,4.274,9.346)+float3(0,.5,0);
    #endif
    return o;
 }
 #if _SHELL
 // Clear shell with ink inside. lens and ray are in half sizes of the shell, so the ink spans y -1..1.
 half3 Nacre(F i,half3 n,half3 v,half3 hue,half shade,half glint,half rim,half3 wall) {
    float level=_LiquidState.x;
    float top=2.06*level-1.03+2*dot(i.lens.xz,_LiquidState.yz)*saturate(6*min(level,1-level));
    float gap=i.lens.y-top;
    float aa=max(.012,fwidth(i.lens.y)*.7);
    half fill=1-smoothstep(-aa,aa,gap);
    float3 d=normalize(i.ray);
    float2 far=i.lens.xz+d.xz*(gap/max(-d.y,.02));
    half pool=(1-fill)*step(d.y,-.02)*step(.004,level)*(1-smoothstep(.62,.80,length(far*float2(1,.8))));
    half crest=(1-smoothstep(0,.045+aa,abs(gap+.02)))*step(.004,level)*step(level,.996);
    half3 glass=lerp(half3(.018,.022,.062),half3(.060,.080,.155),shade)+.045*hue;
    half3 ink=hue*(.70+.46*shade+.10*i.lens.y);
    float2 cell=float2(i.lens.x*3.1,i.lens.y*2.3-_Time.y*.21);
    float2 id=floor(cell);
    float2 seed=frac(sin(float2(dot(id,float2(12.99,78.23)),dot(id,float2(39.35,11.14))))*43758.5);
    half bead=length(frac(cell)-.25-.5*seed)-(.035+.06*seed.y);
    ink+=(1-smoothstep(0,.035+aa,abs(bead)))*step(.45,seed.x)*step(gap,-.16)*(.10+.16*hue);
    half3 c=lerp(glass,ink,fill);
    c=lerp(c,hue*1.12+.10,pool*.82)+crest*(.20+.30*hue);
    c*=wall;
    half streak=1-smoothstep(.030,.095,abs(dot(n,normalize(v+half3(-.62,.30,0)))-.985));
    return c+.11*streak+.34*glint+rim*(half3(.075,.12,.19)+.16*hue)*(.55+.45*fill);
 }
 #endif
 half4 frag(F i):SV_Target {
    half3 n=normalize(i.n),v=normalize(_WorldSpaceCameraPos-i.world);
    half3 l=normalize(half3(-.43,.82,-.31)+.28*v);
    half face=saturate(dot(v,n));
    half edge=1-face;
    half rim=edge*edge;
    half shade=smoothstep(-.22,.17,dot(n,l));
    half glint=smoothstep(.918,.988,dot(n,normalize(l+v)));
    half3 c=i.pigment;
    half3 hue=_ColorTeam.rgb;
    #if _SHELL
    half3 tex=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv).rgb;
    c=i.finish.x>1.5?hue*dot(tex,half3(.3,.6,.1)):tex;
    #else
    if(i.finish.x>1.5)c=hue;
    #endif
    c*=lerp(half3(.51,.52,.72),half3(1.1,1.08,1),shade);
    c+=i.finish.y*(glint*.48+rim*.12);
    if(i.finish.x>2.5) {
        // The mechanical readiness lamp changes as soon as a sub can be fired.
        half ready=step(_LiquidState.w,_LiquidState.x);
        c=lerp(half3(1,.045,.009),half3(.72,1,.039),ready)+.27*glint;
    } else if(i.finish.x>.5 && i.finish.x<1.5) {
        #if _SHELL
        c=Nacre(i,n,v,hue,shade,glint,rim,tex);
        #else
        float2 side=i.lens.xz;
        float h=i.lens.y;
        float gap=h-_LiquidState.x-dot(side,_LiquidState.yz)*saturate(6*min(_LiquidState.x,1-_LiquidState.x));
        float aa=max(.007,fwidth(h)*.65);
        half fill=1-smoothstep(-aa,aa,gap);
        half crest=1-smoothstep(0,.027+aa,abs(gap+.012));
        half3 glass=lerp(half3(.022,.03,.072),half3(.121,.209,.268),shade);
        half3 ink=hue*(.66+.51*shade+.22*h);
        c=lerp(glass,ink,fill)+crest*(.22+.33*hue);
        // Graduations live on the moulded outer shell.
        float tick=abs(frac(h*10+.5)-.5);
        float longTick=step(abs(h-.5),.04);
        half etched=(1-smoothstep(.045,.12+aa*2,tick))*step(.34-longTick*.2,side.x)
                  *step(side.x,.68)*step(side.y,-.3);
        c=lerp(c,half3(.95,.97,.91),etched*.86);
        half streak=1-smoothstep(.036,.108,abs(dot(n,normalize(v+half3(-.77,0,0)))-.991));
        c+=.13*streak+.29*glint+rim*half3(.12,.25,.34);
        c*=.69+.31*smoothstep(.015,.09,min(h,1-h));
        #endif
    }
    c*=lerp(.42,1,smoothstep(.025,.26,face));
    c*=lerp(half3(.62,.70,.86),half3(1,1,1),SunOpen(i.world,0));
    return half4(Atmos(c,i.world,.42),1);
 }
 ENDHLSL
 }
 }
}
