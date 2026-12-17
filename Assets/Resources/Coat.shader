Shader "Drift/Coat" {
 Properties { _BaseColor("Base",Color)=(1,1,1,1) }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma multi_compile_instancing
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 CBUFFER_START(UnityPerMaterial)
 float4 _BaseColor;
 CBUFFER_END
 float _Night;
 struct V {float4 p:POSITION;float3 n:NORMAL;float4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
 struct F {float4 p:SV_POSITION;float3 n:TEXCOORD0;float3 w:TEXCOORD1;float4 c:COLOR; };
 F vert(V i) {UNITY_SETUP_INSTANCE_ID(i);F o;o.w=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.w);o.n=TransformObjectToWorldNormal(i.n);o.c=i.c;return o;}
 half4 frag(F i):SV_Target {
    float3 n=normalize(i.n), l=normalize(float3(-.56,1,.27)), v=normalize(_WorldSpaceCameraPos-i.w);
    float d=dot(n,l), rim=pow(1-saturate(dot(v,n)),3);
    float3 paint=i.c.rgb*_BaseColor.rgb;
    float3 c=paint*lerp(float3(.42,.56,.79),float3(1.12,1.08,1.02),smoothstep(-.21,.23,d));
    c+=paint*(rim*.46+.15*saturate(n.y))+float3(.5,.73,.97)*rim*.105;
    c+=pow(saturate(dot(n,normalize(l+v))),60)*.43;
    c+=pow(saturate(dot(n,normalize(float3(.25,.47,-.78)+v))),35)*.11;
    if(i.w.y>39.97 && i.w.y<40.046) c*=.46+.54*smoothstep(.11,.568,length(i.w.xz));
    float fog=smoothstep(25,111,distance(i.w,_WorldSpaceCameraPos));
    if(_WorldSpaceCameraPos.y>37 && i.w.y>23) fog=max(fog,smoothstep(6,24,distance(i.w,_WorldSpaceCameraPos))*.94);
    c=lerp(c,lerp(float3(.49,.87,1),float3(.14,.203,.56),_Night),.93*fog);
    return half4(c,1);
 }
 ENDHLSL
 }
 }
}
