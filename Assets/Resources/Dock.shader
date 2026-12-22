Shader "Drift/Dock" {
 Properties {
    _Paint("Albedo and emission",2D)="white"{}
    _Surface("Normal XY, metal, roughness",2D)="white"{}
    _Team("Team",Color)=(1,1,1,1)
    _Layout("Panel, padding, interior",Vector)=(1,0,1,0)
    [HideInInspector] _Cull("Cull",Float)=2
 }
 SubShader {
    Tags {"RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry"}
    Pass {
        Name "Harbor enamel"
        Cull [_Cull]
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
        #include "TideLight.hlsl"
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
        half4 frag(Surface i,bool front:SV_IsFrontFace):SV_Target {
            clip(i.world.y+1.95);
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
            // A crack in a thin shell shows its inner wall rather than the sky behind it.
            n=front?n:-n;
            half open=SunOpen(i.world,i.n);
            half3 view=SafeNormalize(_WorldSpaceCameraPos-i.world);
            half3 light=SunDir;
            half3 paint=a.rgb*lerp(half3(1,1,1),_Team.rgb,i.flags.x);
            half d=dot(n,light);
            half rim=pow(1-saturate(dot(n,view)),3);
            half3 shade=lerp(half3(.36,.503,.691),half3(1.04,1.02,.969),smoothstep(-.3,.52,d)*lerp(.17,1,open));
            half3 tint=lerp(half3(1,.992,.952),half3(.524,.61,.984),_Night);
            half3 c=paint*(shade+.092*n.y+rim*.24)*tint;
            half3 reflected=reflect(-view,n);
            half metal=saturate(s.b-.07);
            half spec=pow(saturate(dot(n,SafeNormalize(light+view))),lerp(96,11,s.a));
            half strip=1-smoothstep(.01,.163,abs(reflected.y-.16+reflected.x*.13));
            c+=open*spec*lerp(half3(.26,.292,.33),paint*.922,metal)*(1-.72*s.a);
            c+=half3(.293,.61,.919)*(rim*(.055+.18*metal)+strip*(metal*.15+.042)*(1-s.a));
            c+=paint*max(a.a,i.flags.y*.47)*(.46+_Night*.86);
            c*=front?1:.55;
            half wet=1-smoothstep(-1.86,-.45,i.world.y);
            c=lerp(c,c*half3(.36,.59,.73)+half3(.008,.042,.061),wet);
            c=Atmos(c,i.world,.88);
            return half4(c,1);
        }
        ENDHLSL
    }
 }
}
