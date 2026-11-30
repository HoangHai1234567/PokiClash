// Phần động trên ảnh đảo một lớp (đảo Đấu Trường, người dùng 2026-11-30: "nhìn hơi tĩnh"): dời uv theo mặt nạ lắc, không cắt ảnh.
// Mặt nạ _SwayTex (ArtGen/Arena/dao_dong/lam_dong.py, ảnh dữ liệu tuyến tính trùng khung ảnh đảo):
//   R = cờ bay: sóng chạy từ cột ra đuôi, lệch dọc; G = cây dừa: lắc ngang chậm + lá rung, chúc nhẹ; B = vật treo / lò xo (băng rôn,
//   đuôi nơ, dải cờ, biển treo, người rơm): lắc ngang quanh điểm treo; A = pha (cờ: hạt + vị trí dọc cờ, vật khác: hạt).
// Trọng số đã gồm dốc từ điểm ghim và dải mờ quanh vật: vật kéo theo nền sát nó nên không rách, không lộ ảnh tĩnh phía sau.
// Biên độ tính bằng px ảnh gốc (_TexPx), không theo cỡ ảnh nhập (ảnh nhập nhỏ hơn vẫn lắc bằng nhau). Công thức trùng mô phỏng trong
// lam_dong.py (sway_offsets). Trộn premultiplied như UI mặc định.
Shader "PokiClash/UIIslandSway"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        [NoScaleOffset] _SwayTex ("Mặt nạ lắc (R cờ, G dừa, B treo, A pha)", 2D) = "black" {}
        _TexPx ("Cỡ ảnh gốc (px)", Vector) = (2048,1365,0,0)
        _AmpFlag ("Biên độ cờ (px)", Float) = 6
        _AmpPalm ("Biên độ dừa (px)", Float) = 4.2
        _AmpHang ("Biên độ vật treo (px)", Float) = 4
        _SpdFlag ("Tốc độ cờ", Float) = 3.2
        _SpdPalm ("Tốc độ dừa", Float) = 1.25
        _SpdHang ("Tốc độ vật treo", Float) = 2.1
        _WavesFlag ("Số sóng dọc cờ", Float) = 1.6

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
            "CanUseSpriteAtlas"="True"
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
                fixed4 color    : COLOR;
                float2 texcoord : TEXCOORD0;
                float4 worldPosition : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            sampler2D _MainTex, _SwayTex;
            fixed4 _Color;
            float4 _ClipRect, _TexPx;
            float _AmpFlag, _AmpPalm, _AmpHang, _SpdFlag, _SpdPalm, _SpdHang, _WavesFlag;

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

            fixed4 frag(v2f IN) : SV_Target
            {
                float2 uv = IN.texcoord;
                float4 m = tex2D(_SwayTex, uv);
                float t = _Time.y;
                float ph = m.a * 6.2832;
                float fy = sin(t * _SpdFlag - ph * _WavesFlag);
                float pw = sin(t * _SpdPalm + ph) + 0.35 * sin(t * _SpdPalm * 2.3 + ph * 2.0);
                float flut = sin(t * 7.0 + uv.y * 90.0 + ph * 3.0);
                float hw = sin(t * _SpdHang + ph);
                float2 d = float2(m.g * _AmpPalm * (pw + 0.18 * flut) + m.b * _AmpHang * hw,
                                  m.r * _AmpFlag * fy - m.g * _AmpPalm * 0.15 * abs(pw));
                fixed4 c = tex2D(_MainTex, uv - d / max(_TexPx.xy, 1.0)) * IN.color;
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
