Shader "Drift/CastPaint" {
 Properties {
    _MainTex("Source",2D)="white"{}
    _Team("Team",Color)=(1,1,1,1)
    _Trim("Haircut",Float)=0
    _Lining("Underlayer",Color)=(0,0,0,0)
 }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 Cull Off
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
 CBUFFER_START(UnityPerMaterial)
 float4 _Team, _Lining;
 float _Trim;
 CBUFFER_END
 float _Night;
 struct V {float4 p:POSITION;float3 n:NORMAL;float2 uv:TEXCOORD0;float2 flags:TEXCOORD1;};
 struct F {float4 p:SV_POSITION;float3 n:TEXCOORD0;float3 w:TEXCOORD1;float4 uv:TEXCOORD2;};
 F vert(V i) {
    F o;o.w=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.w);
    o.n=TransformObjectToWorldNormal(i.n);o.uv=float4(i.uv,i.flags);return o;
 }
 half4 frag(F i):SV_Target {
    clip(.58-_Trim*i.uv.w);
    half3 tex=SAMPLE_TEXTURE2D(_MainTex,sampler_MainTex,i.uv.xy).rgb;
    float3 n=normalize(i.n),v=normalize(_WorldSpaceCameraPos-i.w);
    n*=dot(n,v)<0?-1:1;
    float d=dot(n,normalize(float3(-.45,1,.31)));
    half3 hue=_Team.rgb*(.18+dot(tex,half3(.28,.53,.19)));
    half lightness=dot(tex,half3(.28,.53,.19));
    half3 baseColor=lerp(tex,_Lining.rgb*(.65+lightness*.65),saturate(-i.uv.z)*_Lining.a);
    half3 locks=lerp(baseColor,half3(.012,.37,.394)*(.55+lightness),_Trim);
    half3 paint=lerp(baseColor,lerp(locks,hue,_Team.a),saturate(i.uv.z));
    half3 c=paint*lerp(half3(.76,.81,.94),half3(1.39,1.31,1.21),smoothstep(-.4,.62,d));
    float rim=pow(1-saturate(dot(n,v)),4);
    c+=rim*(paint*.21+.038);
    if(i.w.y>39.97 && i.w.y<40.046)c*=.46+.54*smoothstep(.11,.568,length(i.w.xz));
    return half4(lerp(c,lerp(float3(.49,.87,1),float3(.14,.203,.56),_Night),.94*smoothstep(25,111,distance(_WorldSpaceCameraPos,i.w))),1);
 }
 ENDHLSL
 }
 }
}
