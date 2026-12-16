Shader "Drift/Glaze" {
 Properties { _Field("Surface",2D)="black"{} _A("A",Color)=(1,.3,0,1) _B("B",Color)=(0,.3,1,1) }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_Field); SAMPLER(sampler_Field);
 CBUFFER_START(UnityPerMaterial)
 float4 _A, _B;
 CBUFFER_END
 struct V {float4 p:POSITION; float2 uv:TEXCOORD1; half4 c:COLOR; float3 n:NORMAL;};
 struct F {float4 p:SV_POSITION; float2 uv:TEXCOORD0; half4 c:COLOR; float3 n:TEXCOORD1;float3 w:TEXCOORD2;};
 F vert(V i) {
    F o;o.w=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.w);
    o.uv=i.uv;o.c=i.c;o.n=TransformObjectToWorldNormal(i.n);return o;
 }
 half4 frag(F i):SV_Target {
    half2 m=SAMPLE_TEXTURE2D(_Field,sampler_Field,i.uv).rg;
    half3 gel=lerp(_A.rgb,_B.rgb,smoothstep(-.2,.2,m.g-m.r));
    half3 base=i.c.rgb*(.72+.28*saturate(dot(i.n,normalize(float3(-.5,1,.4)))));
    return half4(lerp(base,gel,smoothstep(.35,.65,m.r+m.g)),1);
 }
 ENDHLSL
 }
 }
}
