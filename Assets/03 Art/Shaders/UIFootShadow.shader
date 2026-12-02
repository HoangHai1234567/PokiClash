// Bóng dưới chân tướng (người dùng 2026-11-30: "làm thêm shader bóng dưới chân các tướng"). Gắn vào Image KHÔNG cần ảnh (UiAssets.footShadow,
// UI/FootShadow.cs): ô chữ nhật của Image là khung bao hình elip; màu và độ đậm lấy từ màu Image (mực Theme.Ink, alpha FootShadow.Alpha).
// Nét vẽ tay như nền chì màu của game, không bóng mờ kiểu số: mảng mực dẹt mép mềm hẹp, mép hơi rung (_Wobble), lõi đậm thêm một chút
// cho tướng "chạm đất" (_Core), vân gạch chéo chì (_Hatch) và hạt sáp (_Grain) làm loang nhẹ độ đậm.
// Tỉ lệ ngang / dọc của ô đo bằng đạo hàm màn hình nên vân gạch không bị kéo dãn theo ô dẹt, ô to nhỏ nào cũng cùng mật độ theo chiều cao bóng.
// Rung nét (2026-12-02, người dùng: "shader bóng hơi tĩnh"): như nét vẽ tay hoạt hình đổi theo từng bức, mép rung, vạch gạch và hạt sáp
// đổi nhẹ theo bậc _BoilFps lần / giây (không trôi mượt kiểu số); _Boil = 0 là bóng đứng im như cũ. Phần bóng loang / co theo thân tướng
// do code đổi cỡ và màu Image (AolaSticker.TrackBody).
Shader "PokiClash/UIFootShadow"
{
    Properties
    {
        [PerRendererData] _MainTex ("Texture (không dùng)", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Soft ("Mép mềm (phần bán kính)", Range(0.01, 0.6)) = 0.14
        _Core ("Lõi đậm thêm", Range(0, 1)) = 0.35
        _Hatch ("Gạch chéo chì", Range(0, 1)) = 0.22
        _HatchScale ("Mật độ gạch (vạch / nửa chiều cao)", Float) = 7
        _Wobble ("Mép rung", Range(0, 0.2)) = 0.05
        _Grain ("Hạt sáp", Range(0, 1)) = 0.12
        _Seed ("Hạt giống mép rung", Float) = 0
        _Boil ("Rung nét (0: đứng im)", Range(0, 1)) = 1
        _BoilFps ("Rung nét: bức / giây", Float) = 8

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
        CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #include "UnityCG.cginc"
            #include "UnityUI.cginc"
            #pragma multi_compile_local _ UNITY_UI_CLIP_RECT

            struct appdata_t { float4 vertex : POSITION; float4 color : COLOR; float2 texcoord : TEXCOORD0; };
            struct v2f { float4 vertex : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; float4 wpos : TEXCOORD1; };

            fixed4 _Color;
            float _Soft, _Core, _Hatch, _HatchScale, _Wobble, _Grain, _Seed, _Boil, _BoilFps;
            float4 _ClipRect;

            v2f vert(appdata_t v)
            {
                v2f o;
                o.wpos = v.vertex;
                o.vertex = UnityObjectToClipPos(v.vertex);
                o.uv = v.texcoord;
                o.color = v.color * _Color;
                return o;
            }

            float Hash(float2 p)
            {
                return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453);
            }

            fixed4 frag(v2f i) : SV_Target
            {
                // ô Image không ảnh có uv 0..1; q: toạ độ trong elip (-1..1 cả hai chiều)
                float2 q = i.uv * 2 - 1;
                // tỉ lệ ngang / dọc của ô trên màn (điểm ảnh): p cùng thang theo chiều cao bóng, để gạch chéo và hạt không bị kéo dãn
                float du = length(float2(ddx(i.uv.x), ddy(i.uv.x)));
                float dv = length(float2(ddx(i.uv.y), ddy(i.uv.y)));
                float asp = clamp(dv / max(du, 1e-6), 0.2, 20);
                float2 p = float2(q.x * asp, q.y);

                // rung nét: mỗi bức (1 / _BoilFps giây) một bộ số ngẫu nhiên nhỏ, giữ nguyên trong bức
                // số bức quấn vòng 61 để hàm Hash (sin số lớn) không mất chính xác trên GPU điện thoại khi game chạy lâu
                float st = fmod(floor(_Time.y * _BoilFps), 61.0);
                float b1 = (Hash(float2(st, 3.1)) - 0.5) * _Boil;
                float b2 = (Hash(float2(st, 7.7)) - 0.5) * _Boil;
                float seed = _Seed + b1 * 1.4;

                // mép elip rung nhẹ như nét tay; thêm một sóng thứ ba đổi theo bức để dáng mép đổi chứ không chỉ xoay
                float r = length(q);
                float ang = atan2(q.y, q.x);
                float wob = 1 + _Wobble * (0.6 * sin(ang * 3 + seed) + 0.4 * sin(ang * 5 - seed * 1.7) + 0.5 * b2 * sin(ang * 7 + st));
                // phần mép phồng ra ngoài vòng tròn bị khung ô cắt cứng: chỉ giữ chỗ lõm vào
                float d = r / min(wob, 1);
                float edge = 1 - smoothstep(1 - _Soft, 1, d);
                // lõi đậm thêm về giữa
                float dens = 1 + _Core * saturate(1 - d);
                // gạch chéo chì: vạch nghiêng, mép vạch mềm
                float h = (p.x * 0.8 + p.y) * _HatchScale + _Seed + b2 * 0.25;
                float f = frac(h);
                float stroke = saturate(min(f / 0.18, (0.62 - f) / 0.18));
                // hạt sáp: ô nhỏ ngẫu nhiên
                float g = Hash(floor(p * 22 + _Seed) + st * step(0.001, _Boil) * 17.0);

                float a = edge * dens * (1 - _Hatch + _Hatch * stroke) * (1 - _Grain + _Grain * g);
                fixed4 o = fixed4(i.color.rgb, saturate(a * i.color.a));
                #ifdef UNITY_UI_CLIP_RECT
                o.a *= UnityGet2DClipping(i.wpos.xy, _ClipRect);
                #endif
                return o;
            }
        ENDCG
        }
    }
}
