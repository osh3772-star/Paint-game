Shader "Drift/Dock" {
 Properties {
    _Paint("Albedo and emission",2D)="white"{}
    _Surface("Normal XY, metal, roughness",2D)="white"{}
    _Team("Team",Color)=(1,1,1,1)
    _Layout("Panel, padding, interior",Vector)=(1,0,1,0)
 }
 SubShader {
    Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
    Pass {
        Name "Harbor enamel"
        HLSLPROGRAM
        #pragma vertex vert
        #pragma fragment frag
        #pragma target 3.5
        #pragma multi_compile_instancing
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        TEXTURE2D(_Paint); SAMPLER(sampler_Paint);
        TEXTURE2D(_Surface);
        CBUFFER_START(UnityPerMaterial)
        float4 _Team;
        float4 _Layout;
        CBUFFER_END
        float _Night;
        struct Vertex {
            float3 pos:POSITION;
            float3 n:NORMAL;
            float4 t:TANGENT;
            float2 uv:TEXCOORD0;
            float2 tile:TEXCOORD1;
            UNITY_VERTEX_INPUT_INSTANCE_ID
        };
        struct Surface {
            float4 clip:SV_POSITION;
            float3 world:TEXCOORD0;
            half3 n:TEXCOORD1;
            half4 t:TEXCOORD2;
            float4 uv:TEXCOORD3;
            half2 flags:TEXCOORD4;
        };
        Surface vert(Vertex i) {
            UNITY_SETUP_INSTANCE_ID(i);
            Surface o;
            o.world=TransformObjectToWorld(i.pos);
            o.clip=TransformWorldToHClip(o.world);
            o.n=TransformObjectToWorldNormal(i.n);
            o.t=half4(TransformObjectToWorldDir(i.t.xyz),i.t.w*GetOddNegativeScale());
            o.flags=step(7.5,i.tile);
            o.uv=float4(i.uv,(i.tile-8*o.flags)*_Layout.x+_Layout.y);
            return o;
        }
        half4 frag(Surface i):SV_Target {
            // Differentiate before repeating so a tiled pipe seam does not select the last mip.
            float2 uv=i.uv.zw+frac(i.uv.xy)*_Layout.z;
            float2 dx=clamp(ddx(i.uv.xy)*_Layout.z,-_Layout.y,_Layout.y);
            float2 dy=clamp(ddy(i.uv.xy)*_Layout.z,-_Layout.y,_Layout.y);
            half4 a=SAMPLE_TEXTURE2D_GRAD(_Paint,sampler_Paint,uv,dx,dy);
            half4 s=SAMPLE_TEXTURE2D_GRAD(_Surface,sampler_Paint,uv,dx,dy);
            half3 n=normalize(i.n);
            half3 bitangent=cross(n,i.t.xyz)*i.t.w;
            half2 bump=(s.xy*2-1)*.55;
            n=normalize(n+i.t.xyz*bump.x+bitangent*bump.y);
            half3 view=SafeNormalize(_WorldSpaceCameraPos-i.world);
            half3 light=normalize(half3(-.56,1,.27));
            half3 paint=a.rgb*lerp(half3(1,1,1),_Team.rgb,i.flags.x);
            half d=dot(n,light);
            half rim=pow(1-saturate(dot(n,view)),3);
            half3 shade=lerp(half3(.43,.55,.78),half3(1.12,1.08,1.02),smoothstep(-.24,.29,d));
            half3 c=paint*(shade+.15*saturate(n.y)+rim*.32);
            c*=lerp(half3(1,1,1),half3(.77,.84,1.06),_Night);
            half spec=pow(saturate(dot(n,SafeNormalize(light+view))),lerp(100,12,s.a));
            c+=spec*lerp(half3(.38,.4,.42),paint*1.24,s.b)*(1-.63*s.a);
            c+=half3(.44,.75,1)*rim*(.10+.13*s.b);
            c+=paint*max(a.a,i.flags.y*.47)*(.6+_Night*.65);
            float fog=smoothstep(25,111,distance(i.world,_WorldSpaceCameraPos));
            c=lerp(c,lerp(half3(.49,.87,1),half3(.14,.203,.56),_Night),.93*fog);
            return half4(c,1);
        }
        ENDHLSL
    }
 }
}
