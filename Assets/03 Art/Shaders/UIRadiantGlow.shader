// Quầng toả sau nút (người dùng 2026-12-02, màn quà hôm nay: viền sáng UIEdgeGlow "bám viền vuông", "nên làm nó toả ra"). Trước đó quầng
// ảnh mềm to sau nút bị chê "lố quá" (2026-11-27), nên bản này vừa phải: ánh vàng hắt từ sau nút ra theo hình elip (sáng nhất giữa mép trên /
// dưới, nhạt dần về hai đầu và ra xa), có vân tia mềm quay chậm, và một gợn sóng toả ra mỗi nhịp thở của nút; không có mép hộp nào.
// Vẽ trên một Image không ảnh đặt sau nút, tràn ra _Pad.xy mỗi bên; tắt dần theo elip nội tiếp Image nên không lộ khung Image.
// Hình nút: chữ nhật bo góc nửa cỡ _Box.xy, lệch tâm _Box.zw (px). Đồng hồ _T do code đặt mỗi khung (Time.unscaledTime) để gợn sóng
// khớp nhịp thở của nút (sóng bật ra lúc nút to nhất). Cộng sáng (SrcAlpha, One); màu = _Color × màu Image (alpha của Image để code cho thở).
// Code đặt _Box, _Size, _Pad theo cỡ nút thật (DailyGiftView.FitGlow). Thử số bằng mô phỏng numpy trước khi vào game (phiên 2026-12-02).
Shader "PokiClash/UIRadiantGlow"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint (nhân màu Image; a hạ độ sáng chung)", Color) = (1,1,1,1)
        _Box ("Nửa cỡ nút xy, lệch tâm zw (px)", Vector) = (300, 70, 0, 0)
        _Size ("Cỡ Image (px)", Vector) = (1000, 410, 0, 0)
        _Pad ("Tràn mỗi bên xy (px)", Vector) = (200, 135, 0, 0)
        _Radius ("Bo góc nút (px)", Float) = 36
        _Under ("Lấn vào dưới mép nút (px)", Float) = 10
        _Ellipse ("Bán trục quầng / nửa cỡ nút (x, y)", Vector) = (1.12, 1.75, 0, 0)
        _Glow ("Độ sáng quầng", Range(0, 1)) = 0.32
        _Rays ("Độ đậm vân tia", Range(0, 1)) = 0.5
        _RayN ("Số tia (nguyên)", Float) = 7
        _Rim ("Ánh sát mép", Range(0, 0.5)) = 0.06
        _RimS ("Tầm ánh sát mép (px)", Float) = 6
        _Wave ("Độ sáng gợn sóng", Range(0, 1)) = 0.14
        _Reach ("Tầm gợn sóng (px)", Float) = 75
        _Period ("Nhịp sóng (giây, = nhịp thở nút)", Float) = 1.1
        _T ("Đồng hồ (code đặt)", Float) = 0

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

            fixed4 _Color;
            float4 _Box, _Size, _Pad, _Ellipse, _ClipRect;
            float _Radius, _Under, _Glow, _Rays, _RayN, _Rim, _RimS, _Wave, _Reach, _Period, _T;

            v2f vert(appdata_t v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.worldPosition = v.vertex;
                o.vertex = UnityObjectToClipPos(o.worldPosition);
                o.uv = v.texcoord;
                o.color = v.color * _Color;
                return o;
            }

            // khoảng cách có dấu tới chữ nhật bo góc (> 0 ngoài nút), px
            float RoundBox(float2 p, float2 b, float r)
            {
                float2 q = abs(p) - b + r;
                return length(max(q, 0)) + min(max(q.x, q.y), 0) - r;
            }

            fixed4 frag(v2f i) : SV_Target
            {
                float2 p = (i.uv - 0.5) * _Size.xy - _Box.zw;
                float2 b = _Box.xy;
                float d = RoundBox(p, b, min(_Radius, min(b.x, b.y)));
                float dd = max(d, 0);

                // quầng elip từ tâm nút
                float2 q = p / max(b * _Ellipse.xy, 1);
                float g = exp(-dot(q, q));
                // vân tia: hai lớp cos theo góc (trong không gian elip) quay ngược chiều nhau; số tia nguyên để liền qua góc ±180°
                float th = atan2(q.y, q.x);
                float n = floor(_RayN + 0.5);
                float f1 = 0.5 + 0.5 * cos(th * n + _T * 0.45);
                float f2 = 0.5 + 0.5 * cos(th * (n + 5) - _T * 0.3 + 1.7);
                float ray = 0.55 * f1 * f1 + 0.45 * f2 * f2 * f2;
                float a = _Glow * g * (1 - _Rays + 2 * _Rays * ray);
                // ánh mảnh sát mép cho nút tách khỏi nền đen
                a += _Rim * exp(-dd / max(_RimS, 0.5));
                // gợn sóng: một vòng mỗi nhịp, rời mép dạng viên thuốc rồi toả ra, dày dần, tắt dần
                float dp = max(RoundBox(p, b, min(b.x, b.y)), 0);
                float ph = frac(_T / max(_Period, 0.05) + 0.5);
                float w = _Reach * (1 - (1 - ph) * (1 - ph));
                float tk = 4 + 14 * ph;
                float k = (dp - w) / tk;
                a += _Wave * exp(-k * k) * (1 - ph) * (1 - ph) * saturate(ph / 0.08);
                // tắt dần theo elip nội tiếp Image
                float wl = length(p / max(b + _Pad.xy, 1));
                float t = saturate((1 - wl) / 0.45);
                a *= t * t * (3 - 2 * t);
                a *= saturate(1 + d / max(_Under, 1)); // dưới nút tắt dần, nút che phần này

                a *= i.color.a;
                #ifdef UNITY_UI_CLIP_RECT
                a *= UnityGet2DClipping(i.worldPosition.xy, _ClipRect);
                #endif
                return fixed4(i.color.rgb, a);
            }
        ENDCG
        }
    }
}
