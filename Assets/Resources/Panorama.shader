Shader "Drift/Panorama" {
 SubShader {
 Tags {"Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" "RenderPipeline"="UniversalPipeline"}
 Cull Off ZWrite Off
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 float _Night;
 struct v2f { float4 p:SV_POSITION;float3 dir:TEXCOORD0; };
 v2f vert(float3 v:POSITION) {v2f o;o.p=TransformObjectToHClip(v);o.dir=v;return o;}
 float noise(float2 v) {return frac(sin(dot(v,float2(23.22,72.15)))*5437.123);}
 half4 frag(v2f i):SV_Target {
    float3 dir=normalize(i.dir);
    float y=saturate(dir.y*1.75);
    float3 sky=lerp(lerp(float3(.6,.93,1.1),float3(.025,.4,1.05),sqrt(y)),lerp(float3(.34,.18,.64),float3(.019,.033,.145),sqrt(y)),_Night);
    float2 p=dir.xz/max(.09,dir.y);
    float2 f=p*_SinTime.w*.04+p*.3;
    float c=sin(f.x*3+2*f.y)+cos(f.y*7)+sin(f.x*5.9-f.y*11)*.33+sin(f.x*19)*.17;
    sky+=smoothstep(1.1,1.18,c)*smoothstep(.05,.28,dir.y)*lerp(.56,.065,_Night);
    float3 sun=normalize(float3(-.44,.54,.83));
    float dotS=saturate(dot(sun,dir));sky+=pow(dotS,64)*.22+smoothstep(.993,.994,dotS)*.85;
    float2 grid=p*22;
    sky+=_Night*step(.87,noise(floor(grid)))*(1-smoothstep(.02,.076,length(frac(grid)-.5)))*.84;
    if(dir.y<-.001 && _WorldSpaceCameraPos.y>-1.9) {
        float t=(-1.95-_WorldSpaceCameraPos.y)/dir.y;
        float2 uv=_WorldSpaceCameraPos.xz+t*dir.xz;
        float k=_Time.y;
        float rip=sin(uv.x*1.62+uv.y*2.2+k)+cos(uv.y*3.1+.77*k)+sin(uv.x*3.95-k);
        float3 sea=lerp(float3(.008,.59,.72),float3(.012,.132,.31),_Night);
        sea*=.85+rip*.053;
        sea+=smoothstep(2.13,2.31,rip)*float3(.32,.56,.6);
        sky=lerp(sea,sky,smoothstep(36,135,t));
    }
    return half4(sky,1);
 }
 ENDHLSL
 }
 }
}
