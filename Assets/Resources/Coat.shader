Shader "Drift/Coat" {
 Properties { _BaseColor("Base",Color)=(1,1,1,1) }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float4 _BaseColor;
 CBUFFER_END
 struct V {float4 p:POSITION;float3 n:NORMAL;};
 struct F {float4 p:SV_POSITION;float3 n:TEXCOORD0;float3 w:TEXCOORD1;};
 F vert(V i) {F o;o.w=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.w);o.n=TransformObjectToWorldNormal(i.n);return o;}
 half4 frag(F i):SV_Target {
    float3 n=normalize(i.n), l=normalize(float3(-.56,1,.27)), v=normalize(_WorldSpaceCameraPos-i.w);
    float d=dot(n,l), rim=pow(1-saturate(dot(v,n)),3);
    float3 c=_BaseColor.rgb*lerp(float3(.48,.53,.69),float3(1.05,1,.94),smoothstep(-.25,.25,d));
    return half4(c+rim*.1+pow(saturate(dot(n,normalize(l+v))),48)*.24,1);
 }
 ENDHLSL
 }
 }
}
