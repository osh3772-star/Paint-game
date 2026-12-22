Shader "Drift/Coat" {
 Properties { _BaseColor("Base",Color)=(1,1,1,1) _Liquid("Fluid geometry",Float)=0 }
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
 float _Liquid;
 CBUFFER_END
 #include "TideLight.hlsl"
 struct V {float4 p:POSITION;float3 n:NORMAL;float4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
 struct F {float4 p:SV_POSITION;float3 n:TEXCOORD0;float3 w:TEXCOORD1;float4 c:COLOR; };
 F vert(V i) {UNITY_SETUP_INSTANCE_ID(i);F o;o.w=TransformObjectToWorld(i.p.xyz);o.p=TransformWorldToHClip(o.w);o.n=TransformObjectToWorldNormal(i.n);o.c=i.c;return o;}
 half4 frag(F i):SV_Target {
    float3 n=normalize(i.n), l=normalize(float3(-.56,1,.27)), v=normalize(_WorldSpaceCameraPos-i.w);
    // A separate material for the three instanced spray profiles keeps the
    // lighting on the opaque props, studio and dock components unchanged.
    UNITY_BRANCH if(_Liquid>.5) {
        half edge=saturate(dot(n,v));
        half fresnel=(1-edge)*(1-edge);
        half diffuse=dot(n,l);
        half crest=i.c.g;
        half3 sky=lerp(half3(.58,.84,1),half3(.31,.55,1),_Night);
        // Ink stays its own colour. Thin sheets glow with the light behind them, and only a
        // narrow glint is allowed to turn white.
        half3 deep=_BaseColor.rgb*lerp(half3(.62,.50,.60),half3(1,1,1),i.c.r);
        half3 c=deep*(.66+.46*smoothstep(-.42,.57,diffuse));
        c+=_BaseColor.rgb*(fresnel*.20+crest*.16);
        half3 reflectDir=reflect(-v,n);
        half sun=saturate(dot(reflectDir,l));
        half catchLight=smoothstep(.955,.985,sun);
        half streak=1-smoothstep(.01,.15,abs(reflectDir.y-.39+.22*reflectDir.x));
        // Blue marks whipped foam: the pale stripes of shells, whirls and jets.
        c=lerp(c,lerp(_BaseColor.rgb,1,.84)*(.70+.34*smoothstep(-.45,.6,diffuse)),i.c.b);
        c+=sky*(streak*.10+fresnel*.05);
        c+=catchLight*.62;
        c*=.74+.26*smoothstep(.04,.32,edge);
        return half4(Atmos(c,i.w,.55),1);
    }
    float d=dot(n,l), rim=pow(1-saturate(dot(v,n)),3);
    float3 paint=i.c.rgb*_BaseColor.rgb;
    float3 c=paint*lerp(float3(.42,.56,.79),float3(1.12,1.08,1.02),smoothstep(-.21,.23,d)*lerp(.17,1,SunOpen(i.w,n)));
    c+=paint*(rim*.46+.15*saturate(n.y))+float3(.5,.73,.97)*rim*.105;
    c+=pow(saturate(dot(n,normalize(l+v))),60)*.43;
    c+=pow(saturate(dot(n,normalize(float3(.25,.47,-.78)+v))),35)*.11;
    if(i.w.y>39.97 && i.w.y<40.046) c*=.46+.54*smoothstep(.11,.568,length(i.w.xz));
    if(_WorldSpaceCameraPos.y>37 && i.w.y>23)
        c=lerp(c,lerp(float3(.49,.87,1),float3(.14,.203,.56),_Night),smoothstep(6,24,distance(i.w,_WorldSpaceCameraPos))*.874);
    else c=Atmos(c,i.w,.85);
    return half4(c,1);
 }
 ENDHLSL
 }
 }
}
