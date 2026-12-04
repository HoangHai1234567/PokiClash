// Viền mực ngoài cho vật trên bản đồ Nhà: công trình, trang trí, Cây bi (người dùng 2026-12-04: "các building bị hòa lẫn với phần đất
// quá nên người chơi feed back không biết tap vào đâu", học Clash of Critters / Clash of Clans: mỗi vật có viền sẫm dày quanh cả khối).
// Vẽ trên Image "vien" của HomeObject: cùng sprite với ảnh công trình, nằm ngay dưới ảnh; lưới nới ra mỗi phía (HomeRimMesh) nên viền
// ngoài mép khung ảnh không bị cắt, phần nới có uv ngoài 0..1 (coi là trong suốt). Bề rộng theo px màn (fwidth của uv), không đổi khi
// phóng bản đồ: nét đậm _Width px + vành mềm nhạt tới _Soft px. Chỉ vẽ ngoài hình (trong hình để ảnh công trình phủ), điểm trong hình
// bỏ vòng lấy mẫu cho nhẹ. Số mặc định theo lần chỉnh 2026-12-04 (bản 4 px nâu đen + vành 0,35 bị chê "nhìn đậm quá"). Màu viền là thuộc tính Color (project Linear: alpha thấp trông nhạt hơn số, xem memory ui-phu-toi-linear).
Shader "PokiClash/UIHomeRim"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _RimCol ("Màu nét viền", Color) = (0.361, 0.251, 0.161, 0.65)
        _Width ("Nét viền (px màn)", Range(0, 8)) = 2.2
        _SoftCol ("Màu vành mềm", Color) = (0.361, 0.251, 0.161, 0.1)
        _Soft ("Vành mềm tới (px màn)", Range(0, 16)) = 5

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
        Blend SrcAlpha OneMinusSrcAlpha
        ColorMask [_ColorMask]

        Pass
        {
            Name "Default"
        CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0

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
                fixed4 color    : COLOR;
                float2 texcoord : TEXCOORD0;
                float4 worldPosition : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            sampler2D _MainTex;
            fixed4 _Color;
            float4 _ClipRect;
            fixed4 _RimCol, _SoftCol;
            float _Width, _Soft;

            v2f vert(appdata_t v)
            {
                v2f OUT;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.worldPosition = v.vertex;
                OUT.vertex = UnityObjectToClipPos(OUT.worldPosition);
                OUT.texcoord = v.texcoord;
                OUT.color = v.color * _Color;
                return OUT;
            }

            // alpha của ảnh tại uv; ngoài 0..1 (phần lưới nới) là trong suốt
            half A(float2 uv)
            {
                float2 inb = step(0, uv) * step(uv, 1);
                return tex2Dlod(_MainTex, float4(uv, 0, 0)).a * inb.x * inb.y;
            }

            fixed4 frag(v2f IN) : SV_Target
            {
                float2 uv = IN.texcoord;
                float2 px = fwidth(uv); // uv mỗi px màn (tính trước rẽ nhánh)
                half self = A(uv);
                if (self > 0.995) return fixed4(0, 0, 0, 0);
                half rim = 0, soft = 0;
                // 12 hướng ở bán kính nét, 8 hướng ở bán kính vành mềm (khe giữa hai mẫu trên vòng nét < 1,4 px: nét mảnh 2 px vẫn bắt)
                [unroll] for (int k = 0; k < 12; k++)
                {
                    float a = k * 0.5235988;
                    rim = max(rim, A(uv + float2(cos(a), sin(a)) * px * _Width));
                }
                [unroll] for (int j = 0; j < 8; j++)
                {
                    float a = j * 0.7853982 + 0.3926991;
                    soft = max(soft, A(uv + float2(cos(a), sin(a)) * px * _Soft));
                }
                half outside = 1 - self;
                half aRim = rim * _RimCol.a, aSoft = soft * _SoftCol.a;
                fixed4 c;
                c.rgb = lerp(_SoftCol.rgb, _RimCol.rgb, saturate(rim * 2));
                c.a = max(aRim, aSoft) * outside * IN.color.a;

                #ifdef UNITY_UI_CLIP_RECT
                c.a *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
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
