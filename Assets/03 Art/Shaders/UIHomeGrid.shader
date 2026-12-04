// Lưới thoi phát sáng của chế độ xây màn Nhà (người dùng dặn 2026-11-19: "khi xây / đặt vị trí các building phải nhìn thấy grid kiểu
// ánh sáng glowing"; học Clash of Clans, Clash of Critters). Một ảnh phủ cả bản đồ, nằm trên ô lát, dưới công trình:
// - nét lưới theo ô (gx, gy) tính từ toạ độ ảnh: lõi sáng mảnh (theo px màn, zoom nào cũng mảnh như nhau) + quầng mềm cộng sáng;
// - chỉ trên ô rừng đã mở (_Lots, 1 = mở), mờ dần ra xa chỗ đang đặt (_Ghost) để mắt tập trung;
// - chân thoi công trình đang đặt: phủ màu (xanh đặt được / đỏ không), viền chân thoi sáng, nhịp phập phồng;
// - _Fade: hiện / ẩn dần khi vào, ra chế độ xây; _Spread: lan ra từ một ô lúc vào chế độ xây như Clash of Critters (GD_Claude/22 mục 3).
// - Chế độ lát ô cũng hiện lưới (người dùng dặn 2026-11-30): _Step = cạnh ô lát (nét theo ô lát), chân thoi là ô lát vừa chạm,
//   _FarDim cao hơn để lưới xa vẫn rõ.
// - Ban ngày trên nền sáng (tuyết, cát) nét cộng sáng không thấy (người dùng 2026-12-04: "ban ngày ô lưới lúc chuyển building nhìn không
//   rõ màu nhất là nền đất tuyết"): mỗi nét có viền mực sẫm (_InkCol) trộn thường bao quanh lõi sáng, chân thoi có nét viền sẫm theo màu
//   xanh / đỏ và phủ đậm hơn; quầng cộng sáng giữ cho ban đêm.
// Trộn premultiplied: viền mực, lõi, phủ chân thoi trộn thường; quầng cộng sáng (alpha 0).
Shader "PokiClash/UIHomeGrid"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _LineCol ("Màu nét", Color) = (0.8,1,0.95,0.55)
        _GlowCol ("Màu quầng", Color) = (0.45,0.95,1,0.35)
        _InkCol ("Viền mực của nét (trộn thường)", Color) = (0.1,0.3,0.36,0.62)
        _InkFar ("Viền mực tối thiểu ở lưới xa", Float) = 0.4
        _GhostCol ("Màu chân thoi", Color) = (0.35,1,0.45,1)
        _GridTop ("Góc trên ô (0,0), px bản đồ", Vector) = (0,0,0,0)
        _Cell ("Ô: ngang, dọc (px)", Vector) = (96,48,0,0)
        _Size ("Cỡ bản đồ (px)", Vector) = (1000,1000,0,0)
        _Grid ("Cạnh lưới (ô)", Float) = 72
        _Lot ("Cạnh ô rừng (ô)", Float) = 12
        _LotsSide ("Số ô rừng mỗi cạnh", Float) = 6
        _Ghost ("Chân thoi đang đặt: gx, gy, cạnh, bật", Vector) = (0,0,0,0)
        _Fade ("Hiện", Range(0,1)) = 1
        _Spread ("Lan ra: gx, gy tâm, bán kính (ô)", Vector) = (0,0,1000,0)
        _Step ("Nét lưới cách (ô)", Float) = 1
        _FarDim ("Độ sáng lưới xa chân thoi", Float) = 0.14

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

            fixed4 _Color, _LineCol, _GlowCol, _GhostCol, _InkCol;
            float4 _ClipRect, _GridTop, _Cell, _Size, _Ghost, _Spread;
            float _Grid, _Lot, _LotsSide, _Fade, _Step, _FarDim, _InkFar;

            // phủ một lớp màu col độ phủ a lên o (premultiplied)
            float4 Over(float4 o, float3 col, float a)
            {
                return float4(col * a + o.rgb * (1.0 - a), a + o.a * (1.0 - a));
            }
            float _Lots[64]; // ô rừng đã mở (i * cạnh + j), tối đa 8 x 8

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
                // px bản đồ (gốc trên trái, y xuống) → toạ độ ô liên tục
                float2 px = float2(IN.texcoord.x * _Size.x, (1.0 - IN.texcoord.y) * _Size.y);
                float u = (px.x - _GridTop.x) / (_Cell.x * 0.5);
                float v = (px.y - _GridTop.y) / (_Cell.y * 0.5);
                float2 g = float2((u + v) * 0.5, (v - u) * 0.5);
                float2 fw = max(fwidth(g), 1e-5);
                if (g.x < 0 || g.y < 0 || g.x > _Grid || g.y > _Grid) return fixed4(0, 0, 0, 0);

                // ô rừng đã mở mới có lưới
                int li = (int)floor(min(g.x, _Grid - 0.001) / _Lot), lj = (int)floor(min(g.y, _Grid - 0.001) / _Lot);
                float open = _Lots[li * (int)_LotsSide + lj];

                // khoảng cách tới nét gần nhất, đổi ra px màn; nét cách _Step ô (chế độ lát: một nét mỗi ô lát 2 x 2)
                float st = max(_Step, 1.0);
                float2 gl = g / st;
                float2 f = abs(frac(gl + 0.5) - 0.5) / (fw / st);
                float dl = min(f.x, f.y);
                float core = 1.0 - smoothstep(0.55, 1.5, dl);
                float halo = exp(-dl * 0.45);

                // chân thoi đang đặt
                bool on = _Ghost.w > 0.5;
                float n = max(_Ghost.z, 1);
                float2 c = _Ghost.xy + n * 0.5;
                float2 q = abs(g - c) - n * 0.5;           // < 0 trong chân thoi
                float inside = (on && q.x < 0 && q.y < 0) ? 1.0 : 0.0;
                float edge = on ? max(q.x / fw.x, q.y / fw.y) : 1e4; // px tới viền chân thoi (âm: bên trong)
                float rim = on ? exp(-abs(edge) * 0.18) : 0;
                float pulse = 0.78 + 0.22 * sin(_Time.y * 5.0);

                // mờ dần ra xa chỗ đang đặt (vẫn thấy cả lưới đất đã mở)
                float dist = on ? length(g - c) : 0;
                float near = saturate(1.0 - (dist - n * 0.5 - 2.0) / 7.0);
                float focus = on ? lerp(_FarDim, 1.0, near * near) : 0.45;

                // lan ra từ một ô khi vào chế độ xây (Critters: IsometricGridRenderer spreadSpeed 100 ô/giây): lưới hiện trong vòng bán kính
                // _Spread.z, mép vòng có vệt nét sáng chạy ra
                float sd = length(g - _Spread.xy);
                float reveal = 1.0 - smoothstep(_Spread.z - 2.0, _Spread.z, sd);
                float front = exp(-abs(sd - _Spread.z) * 0.9) * step(_Spread.z, 500.0);

                float k = open * focus * _Fade * reveal;
                // viền mực: lưới xa vẫn giữ tối thiểu _InkFar để ban ngày thấy khung ô quanh chỗ đặt
                float kInk = open * max(focus, _InkFar) * _Fade * reveal;
                float ink = 1.0 - smoothstep(1.3, 2.7, dl);   // viền sẫm rộng ~2,7 px màn, ôm lõi sáng ~1 px
                float3 gc = _GhostCol.rgb;

                // đáy: phủ chân thoi (xanh đặt được / đỏ không), đậm hơn trước để thấy trên tuyết
                float fillA = inside * 0.34 * pulse * _Fade;
                float4 o = float4(gc * fillA, fillA);
                // viền mực của nét; trong chân thoi viền theo màu xanh / đỏ sẫm
                float3 inkC = lerp(_InkCol.rgb, gc * 0.32, inside);
                o = Over(o, inkC, ink * _InkCol.a * lerp(kInk, _Fade, inside));
                // lõi sáng mảnh
                float3 lineC = lerp(_LineCol.rgb, gc, inside);
                o = Over(o, lineC, saturate(core * lerp(k * 0.9, _Fade, inside)));
                // viền chân thoi: nét sẫm rộng + nét sáng mảnh ở giữa
                float ed = abs(edge);
                o = Over(o, gc * 0.32, on ? (1.0 - smoothstep(1.8, 3.4, ed)) * 0.85 * _Fade : 0);
                o = Over(o, gc, on ? (1.0 - smoothstep(0.5, 1.5, ed)) * _Fade : 0);
                // quầng cộng sáng (thấy rõ ban đêm), vệt lan, viền chân thoi phập phồng
                o.rgb += _GlowCol.rgb * halo * _GlowCol.a * (on ? near : 0.3) * k * (1.0 - inside);
                o.rgb += gc * halo * 0.45 * _Fade * inside;
                o.rgb += lineC * core * front * open * _Fade;
                o.rgb += gc * rim * 0.9 * pulse * _Fade;
                o *= IN.color.a;

                #ifdef UNITY_UI_CLIP_RECT
                o *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
                #endif
                #ifdef UNITY_UI_ALPHACLIP
                clip(o.a + dot(o.rgb, 1) - 0.001);
                #endif
                return o;
            }
        ENDCG
        }
    }
}
