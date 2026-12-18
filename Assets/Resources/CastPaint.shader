Shader "Drift/CastPaint" {
 Properties {
    _MainTex("Source",2D)="white"{}
    _Team("Team",Color)=(1,1,1,1)
    _Pigment("Painted mesh",Float)=0
    _SkinGain("Skin correction",Vector)=(1,1,1,1)
 }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 Cull Off
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
 TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
 CBUFFER_START(UnityPerMaterial)
 float4 _Team, _SkinGain;
 float _Pigment;
 CBUFFER_END
 float _Night;
 struct V {float4 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD0;float2 flags:TEXCOORD1;half4 col:COLOR;};
 struct F {float4 p:SV_POSITION;half3 n:TEXCOORD0;float3 w:TEXCOORD1;float4 uv:TEXCOORD2;half3 base:TEXCOORD3;};
 F vert(V i) {
    F o;o.w=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.w);
    o.n=TransformObjectToWorldNormal(i.n);
    o.uv=float4(i.uv,i.flags*_Pigment);
    if(o.uv.w<-.5 && frac(_Time.y*.257)<.027) o.uv.y-=.5;
    half3 pigment=lerp(half3(1,1,1),i.col.rgb,_Pigment);
    #if !defined(UNITY_COLORSPACE_GAMMA)
    pigment=SRGBToLinear(pigment);
    #endif
    o.base=pigment;
    return o;
 }
 half4 frag(F i):SV_Target {
    half4 atlas=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv.xy);
    // UV2.x is negative on skin and positive on team-dyed parts.
    // The face alpha is a tint mask including the second, blinking expression.
    half3 tex=atlas.rgb*i.base*lerp(half3(1,1,1),_SkinGain.rgb,saturate(-i.uv.z)*atlas.a);
    float3 n=normalize(i.n),v=normalize(_WorldSpaceCameraPos-i.w);
    n*=dot(n,v)<0?-1:1;
    float d=dot(n,normalize(float3(-.48,1,-.29)+.35*v));
    half3 hue=_Team.rgb*(.19+dot(tex,half3(.28,.53,.19)));
    half3 paint=lerp(tex,hue,saturate(i.uv.z)*_Team.a);
    half3 c=paint*lerp(half3(.56,.55,.71),half3(1.05,1.02,.99),smoothstep(-.21,.13,d));
    c*=lerp(.956,1.164,smoothstep(.37,.83,d));
    float rim=pow(1-saturate(dot(n,v)),4);
    float gloss=dot(n,normalize(float3(-.4,.69,.08)+v));
    c+=rim*(paint*.21+.032)+saturate(i.uv.w)*smoothstep(.886,.986,gloss)*.258;
    if(i.w.y>39.97 && i.w.y<40.046)c*=.46+.54*smoothstep(.11,.568,length(i.w.xz));
    return half4(lerp(c,lerp(float3(.49,.87,1),float3(.14,.203,.56),_Night),.94*smoothstep(25,111,distance(_WorldSpaceCameraPos,i.w))),1);
 }
 ENDHLSL
 }
 }
}
