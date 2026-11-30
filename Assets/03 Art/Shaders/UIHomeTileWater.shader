// Mặt nước của ô lát "nước" ở màn Nhà. Vật liệu Resources/home_tile_water.mat gán cho Image fill_water (HomeScene.AddTile); mép, bờ,
// môi cỏ chờm vào vẽ sau nên nằm trên nước.
// - Màu như biển (người dùng 2026-11-30: "ô nước màu sắc giống với nước biển"): lấy ảnh biển lát chung (_SeaTile = Islands/sanh_bien)
//   theo toạ độ thế giới như PokiClash/UISeaWorld (biến toàn cục _PokiSeaO do SeaAnchor của màn ghi: xy gốc, zw = 1 / cỡ ô thế giới),
//   nên ô nước cùng màu, cùng vân chì, cùng cỡ với biển quanh đảo và kéo, zoom bản đồ vẫn khớp. Ảnh ô chỉ còn cho độ phủ (dáng thoi).
// - Động (người dùng 2026-11-30: "ô nước nhìn hơi tĩnh, làm giống nước có shader"); toạ độ p = px ảnh biển (= px bản đồ Nhà, y xuống):
//  1. lăn tăn: dời chỗ lấy mẫu ảnh biển theo nhiễu trôi (_Wobble px), vân chì lay động;
//  2. vệt sóng "~" trắng vẽ sẵn trong ảnh biển đứng yên nên xoá về màu nước nền, vẽ lại vệt cùng dáng (ngọn dày, đuôi lượn mảnh dần)
//     hiện dần từ đầu này, tan dần từ đầu kia, trôi theo dòng;
//  3. vân sẫm và vệt sáng mảnh chạy theo sóng, đứt khúc (như mặt hồ Bến câu, UIPondWater lớp 2);
//  4. lấp lánh: gạch sáng ngắn nhấp nháy theo bậc 5 lần / giây như nét vẽ tay "sôi".
// Tô phẳng, mép cứng (khử răng cưa theo fwidth), không quầng sáng, không chuyển màu mềm (luật UI). Màu lấy từ thuộc tính (Unity đổi
// sang tuyến tính); ngưỡng xoá vệt vẽ sẵn tính trên màu tuyến tính.
Shader "PokiClash/UIHomeTileWater"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _SeaTile ("Ảnh biển lát chung (Islands/sanh_bien)", 2D) = "white" {}
        _BaseCol ("Màu nước nền (thay vệt vẽ sẵn)", Color) = (0.051,0.867,0.984,1)
        _DeepCol ("Màu vân sẫm", Color) = (0.0,0.70,0.90,1)
        _LightCol ("Màu vệt sáng", Color) = (0.55,0.94,1.0,1)
        _FoamCol ("Màu vệt sóng", Color) = (1,1,1,1)
        _Erase ("Xoá vệt sóng vẽ sẵn của ảnh biển", Range(0,1)) = 1
        _Wobble ("Lăn tăn (px)", Float) = 1.5
        _Speed ("Sóng trôi (px / giây)", Float) = 9
        _Marks ("Độ đậm vệt sóng", Range(0,1)) = 1
        _Glint ("Độ đậm lấp lánh", Range(0,1)) = 0.8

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
                float2 wpos     : TEXCOORD2;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            sampler2D _MainTex, _SeaTile;
            float4 _MainTex_ST;
            fixed4 _Color;
            fixed4 _TextureSampleAdd;
            float4 _ClipRect;
            fixed4 _BaseCol, _DeepCol, _LightCol, _FoamCol;
            float _Erase, _Wobble, _Speed, _Marks, _Glint;
            float4 _PokiSeaO; // toàn cục (SeaAnchor): xy gốc thế giới, zw = 1 / cỡ ô thế giới

            v2f vert(appdata_t v)
            {
                v2f OUT;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.worldPosition = v.vertex;
                OUT.vertex = UnityObjectToClipPos(OUT.worldPosition);
                OUT.texcoord = TRANSFORM_TEX(v.texcoord, _MainTex);
                OUT.color = v.color * _Color;
                OUT.wpos = mul(unity_ObjectToWorld, v.vertex).xy;
                return OUT;
            }

            float h21(float2 q) { return frac(sin(dot(q, float2(127.1, 311.7))) * 43758.5453); }
            float vn(float2 q)
            {
                float2 i = floor(q), f = frac(q);
                f = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(h21(i), h21(i + float2(1, 0)), f.x), lerp(h21(i + float2(0, 1)), h21(i + float2(1, 1)), f.x), f.y);
            }

            // một vệt sóng "~" như vệt vẽ sẵn của ảnh biển: dài 2 L px, u = -1..1 dọc vệt; ba nửa sóng (ngọn cao, võng, ngọn thấp),
            // ngọn đầu dày nhất, đuôi mảnh dần; y xuống nên ngọn là y âm. from, to: đoạn đang hiện theo (u + 1) / 2 (hiện dần, tan dần)
            float squiggle(float2 lc, float L, float A, float T, float from, float to, float aa)
            {
                float u = lc.x / L;
                float k = 1.5 * UNITY_PI;
                float amp = A * (1.15 - 0.6 * (u + 1.0) * 0.5);
                float y = -amp * sin(k * (u + 1.0));
                float dy = -amp * k / L * cos(k * (u + 1.0));                 // dốc (bỏ phần đổi biên độ, nhỏ)
                float w = T * (0.28 + 0.72 * exp(-pow((u + 0.6) / 0.42, 2.0))) * saturate((1.0 - abs(u)) * 7.0);
                float d = abs(lc.y - y) / sqrt(1.0 + dy * dy);
                float b = 1.0 - smoothstep(w * 0.5 - aa, w * 0.5 + aa, d);
                float s = (u + 1.0) * 0.5;
                return b * step(abs(u), 1.0) * step(from, s) * step(s, to);
            }

            // một lớp vệt sóng: mỗi ô lưới cell (px) một vệt, chỗ lệch, chiều ngẫu nhiên theo ô; vòng đời: hiện dần từ đầu này, giữ, tan
            // dần từ đầu này sang đầu kia; trôi theo dòng (pp đã cộng độ trôi). aa: một px màn tính ra px ảnh biển
            float marks(float2 pp, float2 cell, float seed, float t, float rate, float L0, float aa)
            {
                float2 id = floor(pp / cell);
                float2 lc = pp - id * cell - (0.3 + 0.4 * float2(h21(id + seed), h21(id + seed + 17.0))) * cell;
                lc.x *= h21(id + seed + 29.0) > 0.3 ? 1.0 : -1.0;              // phần lớn ngọn ở bên trái như ảnh biển
                float s = frac(t * rate + h21(id + seed + 5.0));
                float from = smoothstep(0.55, 0.85, s), to = smoothstep(0.0, 0.3, s);
                float L = L0 * (0.75 + 0.5 * h21(id + seed + 9.0));
                return squiggle(lc, L, L * 0.16, L * 0.16, from, to, aa) * step(s, 0.85);
            }

            fixed4 frag(v2f IN) : SV_Target
            {
                float t = _Time.y;
                float2 zw = _PokiSeaO.z > 0.0 ? _PokiSeaO.zw : float2(0.001, 0.001); // chưa có SeaAnchor: vẫn vẽ được
                float2 tuv = (IN.wpos - _PokiSeaO.xy) * zw;
                float2 p = float2(tuv.x, -tuv.y) * 1024.0;                    // px ảnh biển, y xuống
                float2 aw = max(fwidth(p), 0.35);
                float aa = max(aw.x, aw.y);

                // dáng thoi của ô: độ phủ theo ảnh ô
                half4 shape = tex2D(_MainTex, IN.texcoord) + _TextureSampleAdd;

                // 1. ảnh biển, lăn tăn
                float2 o = float2(vn(p * 0.03 + float2(t * 0.4, 0.0)), vn(p * 0.03 + float2(5.2, -t * 0.35))) - 0.5;
                float2 suv = tuv + float2(o.x, -o.y) * (2.0 * _Wobble / 1024.0);
                half4 color = half4(tex2Dgrad(_SeaTile, frac(suv), ddx(tuv), ddy(tuv)).rgb, shape.a);

                // 2a. xoá vệt sóng vẽ sẵn: kênh đỏ của nước nền ≤ 36/255 (tuyến tính 0,02), vệt trắng và mép vệt cao hơn
                float wh = saturate((color.r - 0.05) / 0.12);
                color.rgb = lerp(color.rgb, _BaseCol.rgb, wh * _Erase);

                // 3. vân sẫm, vệt sáng mảnh chạy theo sóng, đứt khúc
                float warp = vn(p * 0.008 + float2(t * 0.05, 0.0)) * 7.0 + vn(p * 0.02) * 2.0;
                float s1 = sin(p.y * 0.16 + warp + t * 1.1);
                float s2 = sin(p.y * 0.11 - p.x * 0.02 + warp * 1.3 - t * 0.9);
                float b1 = step(0.5, vn(p * float2(0.025, 0.08) + float2(t * 0.2, 0.0)));
                float b2 = step(0.45, vn(p * float2(0.03, 0.09) + float2(-t * 0.25, 2.0)));
                color.rgb = lerp(color.rgb, _DeepCol.rgb, step(0.985, s1) * b1 * 0.35);
                color.rgb = lerp(color.rgb, _LightCol.rgb, step(0.985, s2) * b2 * 0.4);

                // 2b. vệt sóng "~" trôi theo dòng (một lớp: hai lớp chồng nhau thành hình số 8); dày hơn ảnh biển chừng 2,5 lần vì
                // ô nước nhỏ, thưa như biển thì có ô không thấy vệt nào
                float2 drift = float2(t * _Speed, sin(t * 0.6) * 2.0);
                float m = marks(p + drift, float2(160.0, 90.0), 0.0, t, 0.11, 40.0, aa);
                color.rgb = lerp(color.rgb, _FoamCol.rgb, saturate(m) * _Marks);

                // 4. lấp lánh: gạch sáng ngắn, đổi chỗ theo bậc 5 lần / giây
                {
                    float2 gc = float2(54.0, 30.0);
                    float2 gid = floor(p / gc);
                    float ph = floor(t * 5.0 + h21(gid + 2.3) * 40.0);
                    float on = step(0.9, h21(gid + ph * 0.137));
                    float2 glc = p - gid * gc - (0.2 + 0.6 * float2(h21(gid + ph * 0.71), h21(gid + ph * 0.29 + 3.0))) * gc;
                    float g = (1.0 - smoothstep(3.0 - aw.x, 3.0 + aw.x, abs(glc.x))) * (1.0 - smoothstep(0.6 - aw.y, 0.6 + aw.y, abs(glc.y)));
                    color.rgb = lerp(color.rgb, _FoamCol.rgb, g * on * _Glint);
                }

                color *= IN.color;

                #ifdef UNITY_UI_CLIP_RECT
                color.a *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
                #endif

                #ifdef UNITY_UI_ALPHACLIP
                clip(color.a - 0.001);
                #endif

                return color;
            }
        ENDCG
        }
    }
}
