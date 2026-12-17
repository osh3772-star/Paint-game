Shader "Drift/Glaze" {
 Properties { _Field("Surface",2D)="black"{} _Contact("Contact",2D)="black"{} _A("A",Color)=(1,.3,0,1) _B("B",Color)=(0,.3,1,1) }
 SubShader {
 Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" }
 Pass {
 HLSLPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma target 3.5
 #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
 TEXTURE2D(_Field); SAMPLER(sampler_Field);
 TEXTURE2D(_Contact); SAMPLER(sampler_Contact);
 CBUFFER_START(UnityPerMaterial)
 float4 _A, _B;
 CBUFFER_END
 float _Night, _Economy, _Coast, _Zone;
 float4 _Riders[8];
 struct V {float4 p:POSITION; float2 uv:TEXCOORD1; half4 c:COLOR; float3 n:NORMAL;};
 struct F {float4 p:SV_POSITION; float2 uv:TEXCOORD0; half4 c:COLOR; float3 n:TEXCOORD1;float3 w:TEXCOORD2;};
 F vert(V i) {
    F o;o.w=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.w);
    o.uv=i.uv;o.c=i.c;o.n=TransformObjectToWorldNormal(i.n);return o;
 }
 half4 frag(F i):SV_Target {
    float3 p=i.w;
    float2 uv=abs(i.n.y)>.5?p.xz:float2(p.x+p.z,p.y);
    float3 view=normalize(_WorldSpaceCameraPos-p);
    float fade=1-smoothstep(8,34,distance(_WorldSpaceCameraPos,p));
    float sun=saturate(dot(i.n,normalize(float3(-.48,1,.22))));
    float2 panelUV=abs(frac(uv*.5+.5)-.5);
    float seam=1-smoothstep(.004,.013,min(panelUV.x,panelUV.y));
    float stud=1-smoothstep(.009,.018,length(panelUV-.047));
    float3 base=i.c.rgb*lerp(float3(1,1,1),float3(.33,.4,.64),_Night)*(.75+.25*sun);
    float2 tile=floor(uv*.5+.5);
    float alternate=frac((tile.x+tile.y)*.5);
    base*=1-(seam*.32+stud*.47)*fade-.09*alternate;
    float3 guide=lerp(float3(.076,.3,.38),float3(.075,.61,.71),_Night);
    float3 enamel=lerp(float3(.92,.99,.96),float3(.68,.80,.99),_Night);
    if(i.n.y>.5 && _Coast>.5) {
        float2 h=abs(frac(uv/4)-.5);
        float grating=smoothstep(.32,.34,h.x)*step(.52,frac(uv.y*3));
        base=lerp(base*float3(.79,1.04,1),guide,.34*grating);
        float lip=(1-smoothstep(.022,.037,min(h.x,h.y)))*fade;
        base=lerp(base,guide,lip*.53);
        if(p.y>.15) base*=float3(1.08,1,.92);
        if(abs(i.n.y)<.997) {
            float z=abs(i.n.x)>.06?p.x:p.z;
            if(abs(frac(z*1.4)-.5)>.34) base=lerp(guide,enamel,.55);
        }
    } else if(i.n.y>.5) {
        float z=abs(p.z);
        float side=min(18-abs(p.x),27-z);
        float3 accent=p.z<0?_A.rgb:_B.rgb;
        float u=abs(p.x);
        // Printed edge markers and non-scoring line graphics on the ceramic.
        if(side<1.08) base=lerp(base,guide,.68);
        if(side<.62) base=enamel;
        if(side<.42) base=lerp(float3(.02,.055,.095),float3(1,.61,.05),step(.5,frac((p.x+p.z)*1.4)));
        if(abs(z-21)<.105 || abs(length(float2(p.x,p.z-sign(p.z)*23.4))-2.22)<.11) base=accent*1.18;
        if(abs(z-21)<.035) base=1;
        if(z>21 && side>.45) base=lerp(base,accent,.23);
        if(z<.075) base=lerp(guide,enamel,step(.5,frac(p.x*.55)));
        if(abs(length(p.xz)-4.8)<.075) base=guide;
        if(abs(length(p.xz)-4.56)<.036) base=enamel;
        if(abs(u-15.42)<.092 && z<19.8) base=guide;
        if(u>14.67 && u<15.35 && frac(z)<.12 && z<19.8) base=enamel;
        if(abs(i.n.y)<.992) {
            float band=abs(u-(u>4?10:0));
            float edge=band-(u>4?2.11:2.62);
            if(edge>0) base=lerp(guide,enamel,.28*step(.5,frac(2.6*z+.5*u)));
            if(abs(edge)<.074) base=enamel;
            if(edge<-.07 && edge>-.52) base*=.57+.41*step(.32,frac(z*3+.7*u));
            if(band<1.04 && abs(frac((z-band*.62)*.59)-.52)<.094) base=enamel;
        }
        if(abs(p.x)<1.15 && z>15 && z<20 && abs(frac((z-abs(p.x)*.54)*.7)-.5)<.108) base=1;
        if(abs(abs(p.x)-6.86)<.055 && z<20) base=lerp(base,.97,step(.5,frac(z)));
    } else {
        float stripe=smoothstep(.95,.97,frac(uv.y*1.5+.96));
        base=lerp(base,float3(.05,.105,.186),stripe);
        if(p.y<.22) base=float3(.06,.1,.17)+step(.41,frac(uv.x*2+.5))*.07;
        if(abs(p.y-.37)<.055) base=float3(.83,.94,.99);
        if(abs(abs(frac(uv.x*.4)-.5)+.75*(p.y-.96)-.22)<.05 && abs(p.y-1)<.21) base+=.38;
    }
    float2 shift=float2(sin(uv.y*29+uv.x*16),cos(uv.x*24-uv.y*23));
    float2 tex=i.uv+.00029*shift;
    half2 m=SAMPLE_TEXTURE2D(_Field,sampler_Field,tex).rg;
    float wet=m.r+m.g;
    float mask=smoothstep(.31,.62,wet);
    float team=smoothstep(-.21,.21,m.g-m.r);
    float3 gel=lerp(_A.rgb,_B.rgb,team);
    float3 light=normalize(float3(-.51,1,.28));
    float2 grad=0;
    UNITY_BRANCH if(_Economy<.5) {
    float2 dx=SAMPLE_TEXTURE2D(_Field,sampler_Field,tex+float2(.0009,0)).rg-m;
    float2 dy=SAMPLE_TEXTURE2D(_Field,sampler_Field,tex+float2(0,.0009)).rg-m;
    grad=float2(dx.x+dx.y,dy.x+dy.y);
    }
    float ripple=sin(uv.x*6+uv.y*3)+cos(uv.y*8.3-uv.x*4.6);
    float3 n=normalize(i.n+float3(-grad.x+.077*ripple,0,grad.y+.077*cos(uv.y*8)));
    float gleam=saturate(dot(n,normalize(float3(-.46,.515,.87)+view)));
    float spec=pow(saturate(dot(n,normalize(light+view))),55);
    float shine=pow(1-saturate(dot(n,view)),4);
    gel*=.91+.12*sun+.034*ripple;
    gel+=spec*.5+shine*.086+max(0,grad.y-grad.x)*.352;
    gel+=pow(gleam,105)*.278;
    gel+=smoothstep(.776,.81,abs(sin(uv.x*2.23+uv.y)+cos(uv.y*2.56-uv.x*4)*.27))*.021;
    gel*=1-.23*(1-smoothstep(.36,.82,wet));
    base=lerp(base,gel,mask);
    if(_Zone>.5 && i.n.y>.6) {
        float d=max(abs(p.x),abs(p.z));
        float3 borderInk=_Zone<1.5?float3(.83,1,.07):(_Zone<2.5?_A.rgb:_B.rgb);
        if(d<5) base=lerp(base,borderInk,(1-mask)*.13);
        if(abs(d-5)<.17) base=float3(.022,.035,.068);
        if(abs(d-5)<.10) base=borderInk+.2;
        if(abs(d-4.73)<.035 && frac((p.x+p.z)*1.4)<.6) base=1;
    }
    float shadow=0;
    [unroll] for(int j=0;j<8;j++) {
        float3 delta=p-_Riders[j].xyz;
        float2 offset=delta.xz-float2(.115,-.15);
        shadow=max(shadow,saturate(1-dot(offset,offset)*1.49)*saturate(1-abs(delta.y)*.69)*_Riders[j].w);
    }
    float contact=SAMPLE_TEXTURE2D(_Contact,sampler_Contact,p.xz/float2(36,54)+.5).r;
    base*=1-contact*(1-smoothstep(.015,.12,p.y))*float3(.67,.62,.46);
    base*=1-shadow*.55;
    base=lerp(base,lerp(float3(.5,.87,1),float3(.18,.26,.53),_Night),smoothstep(24,86,distance(_WorldSpaceCameraPos,p))*.62);
    return half4(base,1);
 }
 ENDHLSL
 }
 }
}

