Shader "Drift/Ally echo" {
 Properties { _Tint("Tint",Color)=(.1,.9,1,.52) }
 SubShader {
 Tags {"RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent"}
 Pass {
    ZTest Greater ZWrite Off Cull Back
    Blend SrcAlpha OneMinusSrcAlpha
    HLSLPROGRAM
    #pragma vertex vert
    #pragma fragment frag
    #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
    CBUFFER_START(UnityPerMaterial)
    float4 _Tint;
    CBUFFER_END
    struct F { float4 p:SV_POSITION; half rim:TEXCOORD0; };
    F vert(float4 p:POSITION, float3 n:NORMAL) {
        F o;
        float3 w=TransformObjectToWorld(p.xyz);
        o.p=TransformWorldToHClip(w);
        o.rim=1-saturate(dot(TransformObjectToWorldNormal(n),normalize(_WorldSpaceCameraPos-w)));
        return o;
    }
    half4 frag(F i):SV_Target {
        half edge=smoothstep(.61,.92,i.rim);
        return half4(lerp(_Tint.rgb,1,edge*.78),_Tint.a+edge*.35);
    }
    ENDHLSL
 }
 }
}
