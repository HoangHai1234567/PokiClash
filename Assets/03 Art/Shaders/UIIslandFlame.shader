// Ngọn đuốc vẽ sẵn trong ảnh đảo, cắt rời (đảo Đấu Trường, ArtGen/Arena/dao_dong/lam_dong.py: arena_lua_<i>.png, nền dưới đã vá):
// lập loè kiểu vẽ tay, nhảy khung _Fps hình/giây; phần dưới _Base (miệng chậu) đứng yên, phía trên lắc ngang theo nhiễu + nghiêng,
// co giãn dọc. Vẽ TRÊN lớp nhuộm đêm (lửa không tối theo giờ), về đêm sáng thêm _Boost theo _PokiNight (DayNight). Màu Image: r = hạt
// giống lệch nhịp từng đuốc, a = độ hiện (không nhuộm màu). Ảnh phải là sprite riêng (uv 0..1), không gói atlas.
// Công thức trùng mô phỏng flame_frame trong lam_dong.py. Trộn premultiplied.
Shader "PokiClash/UIIslandFlame"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Fps ("Hình / giây", Float) = 10
        _Base ("Phần dưới đứng yên (0..1)", Float) = 0.28
        _AmpU ("Lắc ngang (phần bề ngang ảnh lửa)", Float) = 0.045
        _Stretch ("Co giãn dọc", Float) = 0.13
        _Boost ("Sáng thêm về đêm", Float) = 0.3
        _NightGain ("Hệ số đêm", Float) = 1.6

        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _ColorMask ("Color Mask", Float) = 15
        [Toggle(UNITY_UI_ALPHACLIP)] _UseUIAlphaClip ("Use Alpha Clip", Float) = 0
    }

    SubShader
    {
        Tags
        {
            "Queue"="Transparent"
            "IgnoreProjector"="True"
            "RenderType"="Transparent"
            "PreviewType"="Plane"
            "CanUseSpriteAtlas"="False"
        }

        Stencil
        {
            Ref [_Stencil]
            Comp [_StencilComp]
            Pass [_StencilOp]
            ReadMask [_StencilReadMask]
            WriteMask [_StencilWriteMask]
        }

        Cull Off
        Lighting Off
        ZWrite Off
        ZTest [unity_GUIZTestMode]
        Blend One OneMinusSrcAlpha
        ColorMask [_ColorMask]

        Pass
        {
            Name "Default"
        CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 2.0

            #include "UnityCG.cginc"
            #include "UnityUI.cginc"

            #pragma multi_compile_local _ UNITY_UI_CLIP_RECT
            #pragma multi_compile_local _ UNITY_UI_ALPHACLIP

            struct appdata_t
            {
                float4 vertex   : POSITION;
                float4 color    : COLOR;
                float2 texcoord : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 vertex   : SV_POSITION;
                float4 color    : COLOR;
                float2 texcoord : TEXCOORD0;
                float4 worldPosition : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            sampler2D _MainTex;
            float4 _ClipRect;
            float _Fps, _Base, _AmpU, _Stretch, _Boost, _NightGain;
            float _PokiNight; // toàn cục (DayNight)

            float hash21(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            float vnoise(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                float2 u = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(hash21(i), hash21(i + float2(1, 0)), u.x), lerp(hash21(i + float2(0, 1)), hash21(i + 1), u.x), u.y);
            }

            v2f vert(appdata_t v)
            {
                v2f OUT;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.worldPosition = v.vertex;
                OUT.vertex = UnityObjectToClipPos(OUT.worldPosition);
                OUT.texcoord = v.texcoord;
                OUT.color = v.color;
                return OUT;
            }

            fixed4 frag(v2f IN) : SV_Target
            {
                float seed = IN.color.r;
                float2 uv = IN.texcoord;
                float tq = floor(_Time.y * _Fps + seed * 7.0) / _Fps;
                float w = smoothstep(_Base, 1.0, uv.y);
                float n1 = vnoise(float2(uv.y * 5.0 - tq * 4.0, seed * 13.0));
                float n2 = vnoise(float2(tq * 2.7, seed * 31.0 + 5.0));
                float lean = sin(tq * 2.3 + seed * 6.3);
                float du = ((n1 - 0.5) * _AmpU + lean * 0.45 * _AmpU * w) * w; // uv (ảnh lửa ~77 px: 0,045 = 3,5 px)
                float vv = uv.y > _Base ? _Base + (uv.y - _Base) * (1.0 - _Stretch * (n2 - 0.4)) : uv.y;
                fixed4 c = tex2D(_MainTex, float2(uv.x - du, vv));

                float n = saturate(_PokiNight * _NightGain);
                n = n * n * (3.0 - 2.0 * n);
                c.rgb = min(1.0, c.rgb * (1.0 + _Boost * n));
                c.a *= IN.color.a;
                c.rgb *= c.a;

                #ifdef UNITY_UI_CLIP_RECT
                c *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
                #endif
                #ifdef UNITY_UI_ALPHACLIP
                clip(c.a - 0.001);
                #endif
                return c;
            }
        ENDCG
        }
    }
}
