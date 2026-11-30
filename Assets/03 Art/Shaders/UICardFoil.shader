// Ánh kim thẻ Sử thi / Huyền thoại trong Sổ thẻ (người dùng 2026-11-30 chọn "Ánh kim Sử thi + HT": vệt màu ánh kim chạy chéo trên mặt thẻ,
// trôi theo lúc cuộn). Vẽ trên một Image phủ đúng ô tranh của thẻ, sprite là chính ảnh tranh (chỉ lấy A làm mặt nạ).
// Tô PHẲNG theo luật của game: năm dải màu pastel cắt mép cứng nối nhau chạy chéo (không chuyển màu trơn, không quầng, không cộng sáng),
// vân chì gạch chéo −38 độ làm dải lốm đốm như tô sáp; thêm một vệt kem hẹp quét qua theo nhịp. Pha dải lấy theo toạ độ canvas của điểm
// ảnh nên khi cuộn trang (thẻ dời chỗ) dải trôi theo như nghiêng thẻ dưới đèn; cộng thêm theo thời gian cho thẻ đứng yên vẫn động.
// Màu đỉnh: a = độ hiện (thẻ khoá không dùng lớp này).
Shader "PokiClash/UICardFoil"
{
    Properties
    {
        [PerRendererData] _MainTex ("Ảnh tranh (A = mặt nạ)", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _C1 ("Dải 1", Color) = (1, 0.62, 0.84, 1)
        _C2 ("Dải 2", Color) = (1, 0.89, 0.48, 1)
        _C3 ("Dải 3", Color) = (0.56, 0.94, 0.75, 1)
        _C4 ("Dải 4", Color) = (0.56, 0.82, 1, 1)
        _C5 ("Dải 5", Color) = (0.78, 0.63, 1, 1)
        _Alpha ("Độ đậm dải", Range(0, 1)) = 0.24
        _Period ("Bề rộng một vòng 5 dải (đơn vị canvas)", Float) = 520
        _Speed ("Trôi theo thời gian (vòng / giây)", Float) = 0.06
        _Sheen ("Độ đậm vệt kem", Range(0, 1)) = 0.5
        _SheenW ("Nửa bề rộng vệt kem (0..0,5 chu kỳ)", Range(0, 0.5)) = 0.035
        _SheenPeriod ("Chu kỳ vệt kem (đơn vị canvas)", Float) = 900
        _SheenSpeed ("Tốc vệt kem (chu kỳ / giây)", Float) = 0.32
        _Hatch ("Vân chì (0 = không)", Range(0, 1)) = 0.35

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
        Blend SrcAlpha OneMinusSrcAlpha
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

            sampler2D _MainTex;
            float4 _MainTex_ST;
            fixed4 _Color, _C1, _C2, _C3, _C4, _C5;
            float4 _ClipRect;
            float _Alpha, _Period, _Speed, _Sheen, _SheenW, _SheenPeriod, _SheenSpeed, _Hatch;

            v2f vert(appdata_t v)
            {
                v2f OUT;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.worldPosition = v.vertex;
                OUT.vertex = UnityObjectToClipPos(v.vertex);
                OUT.uv = TRANSFORM_TEX(v.texcoord, _MainTex);
                OUT.color = v.color * _Color;
                return OUT;
            }

            fixed4 frag(v2f IN) : SV_Target
            {
                float mask = tex2D(_MainTex, IN.uv).a * IN.color.a;
                float2 p = IN.worldPosition.xy;
                // năm dải chéo nối nhau, mép cứng
                float d = dot(p, float2(0.6, 0.8)) / max(1.0, _Period) + _Time.y * _Speed;
                float k = frac(d) * 5.0;
                fixed3 c = k < 1.0 ? _C1.rgb : k < 2.0 ? _C2.rgb : k < 3.0 ? _C3.rgb : k < 4.0 ? _C4.rgb : _C5.rgb;
                // vân chì gạch chéo −38 độ: nét mảnh làm dải lốm đốm
                float hl = frac(dot(p, float2(0.788, 0.616)) / 7.0);
                float hatch = 1.0 - _Hatch * step(hl, 0.42);
                // vệt kem hẹp quét qua
                float s = frac(dot(p, float2(0.8, 0.6)) / max(1.0, _SheenPeriod) - _Time.y * _SheenSpeed);
                float sheen = step(abs(s - 0.5), _SheenW) * _Sheen;
                fixed3 rgb = lerp(c, fixed3(1.0, 0.98, 0.92), step(0.001, sheen));
                float a = max(_Alpha * hatch, sheen) * mask;
                fixed4 color = fixed4(rgb, a);
                #ifdef UNITY_UI_CLIP_RECT
                color.a *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
                #endif
                return color;
            }
        ENDCG
        }
    }
}
