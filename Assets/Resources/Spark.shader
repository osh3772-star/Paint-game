// A short star of light for impacts. Vertex colour carries the falloff, so it needs no texture.
Shader "Drift/Spark" {
 Properties { _Glow("Glow",Color)=(1,.98,.9,1) }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Transparent" "Queue"="Transparent" }
 Pass {
 Blend SrcAlpha One
 ZWrite Off Cull Off
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma multi_compile_instancing
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 half4 _Glow;
 CBUFFER_END
 struct V {float4 p:POSITION;half4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
 struct F {float4 p:SV_POSITION;half4 c:COLOR; };
 F vert(V i) {UNITY_SETUP_INSTANCE_ID(i);F o;o.p=TransformObjectToHClip(i.p.xyz);o.c=i.c;return o;}
 half4 frag(F i):SV_Target {return half4(_Glow.rgb,i.c.a*i.c.a*_Glow.a);}
 ENDHLSL
 }
 }
}
