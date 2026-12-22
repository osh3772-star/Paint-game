Shader "Drift/Panorama" {
 SubShader {
 Tags {"Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" "RenderPipeline"="UniversalPipeline"}
 Cull Off ZWrite Off
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma target 3.5
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_TideSurf); SAMPLER(sampler_TideSurf);
 #include "TideLight.hlsl"
 float _Coast;
 struct v2f { float4 p:SV_POSITION;float3 dir:TEXCOORD0; };
 v2f vert(float3 v:POSITION) {v2f o;o.p=TransformObjectToHClip(v);o.dir=v;return o;}
 half3 Vault(float3 dir) {
     float height=saturate(dir.y);
     float sunset=4*_Night*(1-_Night);
     half3 zenith=lerp(half3(.018,.258,.87),half3(.012,.024,.137),_Night);
     half3 mid=lerp(half3(.064,.536,.99),half3(.087,.087,.382),_Night);
     half3 sky=lerp(SkyHorizon(),mid,smoothstep(-.08,.30,height));
     sky=lerp(sky,zenith,smoothstep(.15,.69,height));
     float2 sphere=float2(atan2(dir.x,dir.z)/6.283185+.5,height*1.39);
     // The derivatives of atan2 jump at the wrap. Use the actual length of the
     // tangent in screen space so the cloud belt stays continuous in every direction.
     float2 dx=float2(length(ddx(dir.xz))*.16,ddx(sphere.y));
     float2 dy=float2(length(ddy(dir.xz))*.16,ddy(sphere.y));
     half4 bank=SAMPLE_TEXTURE2D_GRAD(_TideSky,sampler_TideSky,sphere+float2(.00074*_Time.y,0),dx,dy);
     float3 sun=normalize(float3(-.69,1-.57*sunset,.385));
     half axis=saturate(dot(dir,sun));
     half3 aureole=lerp(half3(1,.75,.37),half3(.426,.714,1),_Night);
     sky+=aureole*(pow(axis,17)*.23+pow(axis,130)*.58+smoothstep(.997,.9978,axis)*2.2);
     half twilight=smoothstep(.62,1,_Night);
     sky+=bank.b*twilight*smoothstep(.08,.21,height);
     half3 shade=lerp(half3(.228,.523,.96),half3(.092,.098,.33),_Night);
     half3 light=lerp(half3(1.08,1.035,1.008),half3(.317,.297,.774),_Night);
     light=lerp(light,half3(1.18,.635,.46),sunset*.68);
     half3 cloud=lerp(shade,light,saturate(.062+bank.g*.62+bank.a*.35));
     cloud+=aureole*pow(axis,4)*.23;
     half cover=bank.r*(1-smoothstep(.58,.86,height));
     sky=lerp(sky,cloud,cover*smoothstep(.004,.084,height)*.94);
     UNITY_BRANCH if(height<.12) {
         half near=SAMPLE_TEXTURE2D_LOD(_TideSurf,sampler_TideSurf,float2(sphere.x*3,.37),2).r;
         half fine=SAMPLE_TEXTURE2D_LOD(_TideSurf,sampler_TideSurf,float2(sphere.x*7,.81),1).g;
         half back=SAMPLE_TEXTURE2D_LOD(_TideSurf,sampler_TideSurf,float2(sphere.x*4,.13),2).g;
         float aa=max(fwidth(dir.y),.0006);
         float high=.020+.130*max(0,back-.42)+.014*(fine-.5),low=.004+.105*max(0,near-.50)+.020*(fine-.5);
         half3 mist=lerp(SkyHorizon(),mid,.30);
         sky=lerp(sky,lerp(mist,half3(.30,.58,.80)*lerp(1,.34,_Night),.34),smoothstep(-aa,aa,high-dir.y));
         sky=lerp(sky,lerp(mist,half3(.13,.40,.55)*lerp(1,.30,_Night),.62),smoothstep(-aa,aa,low-dir.y));
     }
     return sky;
 }
 half3 Lagoon(float3 dir,float travel) {
     float2 uv=_WorldSpaceCameraPos.xz+dir.xz*travel;
     float time=_Time.y;
     float2 f=uv*.045;
     half4 a=SAMPLE_TEXTURE2D(_TideSurf,sampler_TideSurf,f+time*float2(.015,-.032));
     half4 b=SAMPLE_TEXTURE2D(_TideSurf,sampler_TideSurf,float2(f.y,-f.x)*1.59+time*float2(-.018,.034)+a.rg*.057);
     half2 ripple=((a.rg-.5)+half2(-b.g+.5,b.r-.5)*.52);
     half3 normal=normalize(half3(ripple.x*.45,1,ripple.y*.49));
     half horizon=1-saturate(dot(-dir,normal));
     half fresnel=horizon*horizon;
     half3 shallows=lerp(half3(.014,.683,.572),half3(.015,.326,.467),_Night);
     half3 deep=lerp(half3(.007,.124,.37),half3(.006,.045,.207),_Night);
     half body=saturate(.13+.71*dir.y*-1+.42*(a.g-.5)+.23*(b.b-.5));
     half3 sea=lerp(deep,shallows,body);
     half3 reflection=reflect(dir,normal);
     half roll=smoothstep(.42,.68,reflection.y);
     sea=lerp(sea,SkyLow(reflection),(.05+.42*fresnel)*(1-_Night*.25)*(1-roll*.35));
     half far=1-smoothstep(21,73,travel);
     // A much larger pattern breaks up the visible repeat.
     half drift=SAMPLE_TEXTURE2D(_TideSurf,sampler_TideSurf,uv*.0067).b;
     half whitecap=(.25+drift)*smoothstep(.806,.962,a.b*.50+b.g*.55+.19*a.a);
     half sun=saturate(dot(reflection,normalize(half3(-.69,lerp(.61,.43,4*_Night*(1-_Night)),.385))));
     half streak=smoothstep(.79,.93,a.g*.72+b.r*.47);
     half gleam=smoothstep(.915,.984,sun)*.33+smoothstep(.989,.996,sun);
     sea+=half3(.13,.33,.26)*b.a*a.a*far;
     sea+=lerp(half3(.83,1,1),half3(.24,.72,.92),_Night)*(gleam+far*(.41*whitecap+.30*streak));
     // The pier shades the water beside it, and small waves lap at its hull.
     sea*=lerp(half3(.34,.46,.60),1,SunOpen(float3(uv.x,-1.95,uv.y),0));
     UNITY_BRANCH if(_Coast<.5) {
         float e=length(max(abs(uv)-float2(18,27),0));
         sea*=lerp(.52,1,smoothstep(.1,4.2,e));
         half lap=.5+.5*sin(e*5.2-time*1.6+a.b*4);
         half foam=(1-smoothstep(.15,1.3+.6*a.b,e))*smoothstep(.40,.74,b.b*.55+a.b*.35+lap*.22);
         sea=lerp(sea,half3(.86,.97,1)*(1-.55*_Night),foam*.85);
     }
     half3 offing=lerp(SkyHorizon(),lerp(half3(.10,.50,.72),half3(.050,.075,.27),_Night),.46);
     return lerp(sea,offing,smoothstep(25,117,travel)*.91);
 }
 half4 frag(v2f i):SV_Target {
    float3 dir=normalize(i.dir);
    UNITY_BRANCH if(dir.y<-.001 && _WorldSpaceCameraPos.y>-1.94)
        return half4(Lagoon(dir,(-1.95-_WorldSpaceCameraPos.y)/dir.y),1);
    return half4(Vault(dir),1);
 }
 ENDHLSL
 }
 }
}
