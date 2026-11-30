// Viền sáng cam quanh thẻ Huyền thoại (màn mở thẻ mới CardUnlockView, Sổ thẻ; người dùng 2026-11-30: "phần glow sát thẻ bài legend cũng
// không đẹp, làm nó thành shader ánh sáng cam fade dần bám xung quanh thẻ bài" — thay viền lửa + tia gãy khúc của the_aura_Legend; viền
// trong trận vẫn là UICardAura). Vẽ trên Image cỡ khung viền (DraftDeck.AuraSize: thẻ + 96 mỗi bên) đặt sau thẻ, bám theo thẻ:
// - độ sáng theo khoảng cách tới chữ nhật bo góc của thẻ: sát mép sáng nhất, mờ dần mịn ra ngoài (không mép, không vệt);
// - mép sáng gợn rất nhẹ quanh chu vi và trôi chậm, cả viền thở / bập bùng nhẹ, như ánh lửa hắt;
// - màu lấy từ _GlowColor (không từ màu Image): màu đỉnh giữ quy ước của UICardAura để mã cũ dùng chung (a = độ hiện, r = pha bung lúc
//   ngửa thẻ: 0..1 thì viền nở rộng và sáng thêm rồi về dần);
// - cộng sáng (Blend SrcAlpha One).
Shader "PokiClash/UICardGlow"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _GlowColor ("Màu ánh sáng", Color) = (1, 0.6, 0.18, 1)
        _Card ("Nửa cỡ thẻ xy (px), bo góc z", Vector) = (160, 232, 20, 0)
        _Size ("Cỡ khung viền (px)", Vector) = (512, 656, 0, 0)
        _Width ("Bề rộng vùng sáng (px)", Float) = 80
        _Power ("Độ cong rơi sáng", Range(0.5, 4)) = 1.8
        _Strength ("Độ sáng sát mép", Range(0, 2)) = 1.1
        _Wobble ("Gợn mép (px)", Float) = 7
        _Flicker ("Bập bùng", Range(0, 0.6)) = 0.16
        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _ColorMask ("Color Mask", Float) = 15
    }

    SubShader
    {
        Tags { "Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane" "CanUseSpriteAtlas"="True" }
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
        Blend SrcAlpha One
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

            struct appdata_t { float4 vertex : POSITION; float4 color : COLOR; float2 texcoord : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 vertex : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; float4 worldPosition : TEXCOORD1; UNITY_VERTEX_OUTPUT_STEREO };

            fixed4 _Color, _GlowColor;
            float4 _Card, _Size, _ClipRect;
            float _Width, _Power, _Strength, _Wobble, _Flicker;

            v2f vert(appdata_t v)
            {
                v2f OUT;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.worldPosition = v.vertex;
                OUT.vertex = UnityObjectToClipPos(v.vertex);
                OUT.uv = v.texcoord;
                OUT.color = v.color * _Color;
                return OUT;
            }

            fixed4 frag(v2f IN) : SV_Target
            {
                float2 p = (IN.uv - 0.5) * _Size.xy;
                float rad = _Card.z;
                float2 q = abs(p) - (_Card.xy - rad);
                float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - rad; // > 0: ngoài thẻ (px)
                float t = _Time.y;
                float ang = atan2(p.y, p.x);
                // mép sáng gợn rất nhẹ, trôi chậm quanh chu vi
                float w = sin(ang * 5.0 + t * 1.7) * 0.5 + sin(ang * 9.0 - t * 2.3) * 0.3 + sin(ang * 3.0 + t * 0.9) * 0.2;
                d -= w * _Wobble;
                // pha bung lúc ngửa thẻ (r trong 0..1): viền nở rộng, sáng thêm, về dần
                float b = IN.color.r;
                float boom = (b > 0.003 && b < 0.997) ? (1.0 - b) : 0.0;
                // rơi sáng theo hàm mũ (người dùng 2026-11-30 "dày quá, lúc tỏa ra nhìn còn hơi vuông"): sáng nhất sát mép rồi tắt nhanh, đuôi
                // mảnh mờ dần tới hết khung (không dải phẳng bão hoà); lúc bung chỉ nở thêm 40%
                float width = _Width * (1.0 + 0.4 * boom);
                float dd = max(d, 0.0);
                float k = exp(-dd / width) * (1.0 - smoothstep(width * 2.6, width * 3.4, dd));
                k = pow(k, _Power);
                float flick = 1.0 + _Flicker * (sin(t * 7.3) * 0.5 + sin(t * 11.7 + 1.3) * 0.3 + sin(t * 18.1 + 2.1) * 0.2);
                float a = k * _Strength * flick * (1.0 + 0.45 * boom) * IN.color.a;
                fixed4 color = fixed4(_GlowColor.rgb, saturate(a));
                #ifdef UNITY_UI_CLIP_RECT
                color.a *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
                #endif
                return color;
            }
        ENDCG
        }
    }
}
