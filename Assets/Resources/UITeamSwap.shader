// Recolors the lime and pink baked into generated UI sprites with the current team colors.
// Shading survives: a pixel keeps its brightness and its distance from white.
Shader "Drift/UI team swap" {
    Properties {
        [PerRendererData] _MainTex("Sprite",2D)="white" {}
        _Color("Tint",Color)=(1,1,1,1)
        _SwapA("Lime becomes",Color)=(1,1,1,1)
        _SwapB("Pink becomes",Color)=(1,1,1,1)
        _StencilComp("Stencil Comparison",Float)=8
        _Stencil("Stencil ID",Float)=0
        _StencilOp("Stencil Operation",Float)=0
        _StencilWriteMask("Stencil Write Mask",Float)=255
        _StencilReadMask("Stencil Read Mask",Float)=255
        _ColorMask("Color Mask",Float)=15
    }
    SubShader {
        Tags {"Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane" "CanUseSpriteAtlas"="True"}
        Stencil {
            Ref [_Stencil]
            Comp [_StencilComp]
            Pass [_StencilOp]
            ReadMask [_StencilReadMask]
            WriteMask [_StencilWriteMask]
        }
        Cull Off Lighting Off ZWrite Off
        ZTest [unity_GUIZTestMode]
        Blend SrcAlpha OneMinusSrcAlpha
        ColorMask [_ColorMask]
        Pass {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 2.0
            #include "UnityCG.cginc"
            #include "UnityUI.cginc"
            struct appdata_t {float4 vertex:POSITION;float4 color:COLOR;float2 texcoord:TEXCOORD0;};
            struct v2f {float4 vertex:SV_POSITION;fixed4 color:COLOR;float2 texcoord:TEXCOORD0;};
            sampler2D _MainTex;
            fixed4 _Color,_TextureSampleAdd,_SwapA,_SwapB;
            v2f vert(appdata_t v) {
                v2f o;
                o.vertex=UnityObjectToClipPos(v.vertex);
                o.texcoord=v.texcoord;
                o.color=v.color*_Color;
                return o;
            }
            float3 ToHsv(float3 c) {
                float4 k=float4(0,-1.0/3.0,2.0/3.0,-1);
                float4 p=lerp(float4(c.bg,k.wz),float4(c.gb,k.xy),step(c.b,c.g));
                float4 q=lerp(float4(p.xyw,c.r),float4(c.r,p.yzx),step(p.x,c.r));
                float d=q.x-min(q.w,q.y);
                return float3(abs(q.z+(q.w-q.y)/(6*d+1e-5)),d/(q.x+1e-5),q.x);
            }
            // 1 inside the hue band, fading to 0 past it.
            float Band(float hue,float center,float inner,float outer) {
                float d=abs(hue-center);d=min(d,1-d);
                return 1-smoothstep(inner,outer,d);
            }
            // Hue bands were measured on the art as painted, so compare in gamma space.
            float3 Painted(float3 c) {
                #ifdef UNITY_COLORSPACE_GAMMA
                return c;
                #else
                return LinearToGammaSpace(c);
                #endif
            }
            float3 Shown(float3 c) {
                #ifdef UNITY_COLORSPACE_GAMMA
                return c;
                #else
                return GammaToLinearSpace(c);
                #endif
            }
            fixed4 frag(v2f i):SV_Target {
                half4 c=tex2D(_MainTex,i.texcoord)+_TextureSampleAdd;
                float3 rgb=Painted(saturate(c.rgb));
                float3 h=ToHsv(rgb);
                float vivid=smoothstep(.28,.48,h.y)*smoothstep(.12,.3,h.z);
                float a=Band(h.x,.215,.045,.075)*vivid;
                float b=Band(h.x,.918,.04,.07)*vivid;
                float pale=1-saturate(h.y/.85);
                float3 limeTo=lerp(Painted(_SwapA.rgb),1,pale)*h.z;
                float3 pinkTo=lerp(Painted(_SwapB.rgb),1,pale)*h.z;
                rgb=lerp(rgb,limeTo,a);
                rgb=lerp(rgb,pinkTo,b*(1-a));
                c.rgb=Shown(rgb);
                return c*i.color;
            }
            ENDCG
        }
    }
}
