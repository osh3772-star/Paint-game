// See-through ink: the dome of the conch fort (0), the parasol's guard (1) and soft puffs of cloud (2).
Shader "Drift/Veil" {
 Properties { _Tint("Tint",Color)=(1,.4,.2,1) _Look("Kind, fade, hit, clock",Vector)=(0,1,0,0) [Enum(UnityEngine.Rendering.CullMode)] _Cull("Cull",Float)=0 }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
 Pass {
 Blend SrcAlpha OneMinusSrcAlpha
 ZWrite Off Cull [_Cull]
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float4 _Tint,_Look;float _Cull;
 CBUFFER_END
 struct V {float4 p:POSITION;float3 n:NORMAL;};
 struct F {float4 p:SV_POSITION;float3 world:TEXCOORD0,n:TEXCOORD1,own:TEXCOORD2;};
 F vert(V i) {
    F o;o.world=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.world);
    o.n=TransformObjectToWorldNormal(i.n);o.own=i.p.xyz;return o;
 }
 half4 frag(F i):SV_Target {
    float3 v=GetCameraPositionWS()-i.world,n=normalize(i.n);float away=length(v);v/=away;
    // Never a curtain right in front of the lens.
    float facing=abs(dot(n,v)),rim=1-facing,fade=_Look.y*smoothstep(.5,_Look.x>1.5?5.5:2,away),hit=_Look.z,clock=_Look.w;
    float3 dye=_Tint.rgb;
    if(_Look.x>1.5) {
        float soft=facing*facing*(1.6-.6*facing);
        float3 c=lerp(dye*.42,lerp(dye,1,.16),saturate(n.y*.5+.5));
        soft*=fade;
        return half4(c,saturate(soft*(1.24-.38*soft)));
    }
    float3 o=normalize(i.own);
    float around=atan2(o.z,o.x)*.15915494;
    if(_Look.x>.5) {
        float ripple=.5+.5*sin(26*acos(saturate(o.y))-clock*9);
        float a=.16+.55*rim*rim+.16*ripple*rim+.5*hit;
        return half4(lerp(dye,1,saturate(.25+.45*rim+hit)),saturate(a*fade));
    }
    // One whorl climbs the dome like the seam of a conch.
    float climb=1-saturate(o.y),turn=frac(around+climb*climb*2.6-clock*.045);
    float seam=smoothstep(.085,.02,abs(turn-.5))*smoothstep(.02,.16,climb);
    float hem=smoothstep(.13,0,o.y),edge=pow(rim,2.4);
    float a=.085+.58*edge+.30*seam+.42*hem+.45*hit*(.35+.65*rim);
    return half4(lerp(dye,1,saturate(.12+.42*edge+.55*seam+.35*hem+.6*hit)),saturate(a*fade));
 }
 ENDHLSL
 }
 }
}
