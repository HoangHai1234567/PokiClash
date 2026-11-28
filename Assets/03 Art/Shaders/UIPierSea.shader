// Mặt biển cảnh cầu tàu sau máy bi (bản 4 "hải trình", người dùng 2026-11-28: "làm shader nước cho đẹp"). Vẽ trên lớp biển vẽ tay
// (Image dải biển, cắt từ ảnh nền 2:3; _Band = v trên, v dưới của dải trong ảnh nền, v chân trời, v mép cầu tàu; v tính từ trên xuống):
// - gợn: dời uv theo sóng ngang, nhỏ sát chân trời, lớn dần về phía người xem (nét chì của tranh lăn tăn như mặt nước);
// - vệt phản chiếu: cột vạch ngang ngắn đứt quãng dưới mặt trời / mặt trăng (toàn cục _PierSun: x = u, y = v trong ảnh nền, z = độ
//   mạnh; _PierSunCol), vạch đổi chỗ theo bậc 5 lần / giây như nét vẽ tay "sôi", cột rộng dần về phía người xem;
// - lấp lánh: chấm sáng ngắn rải rác nhấp nháy theo bậc (_PierGlint độ mạnh: ngày mạnh, đêm yếu).
// Đảo, hải đăng (trên chân trời) giữ nguyên. Thời gian _PierTime (giây, không theo máy chậm) do MachinePier ghi mỗi khung.
// Vạch sáng có mép sắc (luật UI: không quầng mềm), cộng màu lên nét chì.
Shader "PokiClash/UIPierSea"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Band ("Dải trong ảnh nền: v trên, v dưới, v chân trời, v mép cầu", Vector) = (0.2, 0.62, 0.316, 0.56)
        _Wobble ("Gợn (tỉ lệ bề ngang ảnh nền, sát người xem)", Float) = 0.0045
        _Rows ("Mật độ vạch phản chiếu", Float) = 150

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
                UNITY_VERTEX_OUTPUT_STEREO
            };

            sampler2D _MainTex;
            fixed4 _Color;
            fixed4 _TextureSampleAdd;
            float4 _ClipRect;
            float4 _Band;
            float _Wobble, _Rows;
            // toàn cục (MachinePier)
            float4 _PierSun;     // x u, y v (ảnh nền), z độ mạnh vệt phản chiếu 0..1
            float4 _PierSunCol;  // màu vệt (Linear)
            float _PierGlint;    // độ mạnh lấp lánh 0..1
            float _PierTime;     // giây

            float hash21(float2 p)
            {
                p = frac(p * float2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return frac(p.x * p.y);
            }

            v2f vert(appdata_t v)
            {
                v2f OUT;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(OUT);
                OUT.worldPosition = v.vertex;
                OUT.vertex = UnityObjectToClipPos(v.vertex);
                OUT.texcoord = v.texcoord;
                OUT.color = v.color * _Color;
                return OUT;
            }

            fixed4 frag(v2f IN) : SV_Target
            {
                float2 uv = IN.texcoord;
                float bandH = max(_Band.y - _Band.x, 1e-4);
                float u = uv.x;
                float v = lerp(_Band.y, _Band.x, uv.y); // v ảnh nền, từ trên xuống
                float hz = _Band.z;
                float depth = saturate((v - hz) / max(_Band.w - hz, 1e-4)); // 0 ở chân trời, 1 ở mép cầu
                float below = smoothstep(hz + 0.002, hz + 0.012, v);
                float t = _PierTime;

                // gợn: dời uv (đơn vị ảnh nền), sát chân trời gần như yên
                float amp = _Wobble * (0.25 + 0.75 * depth) * below;
                float dx = amp * sin(v * lerp(520.0, 210.0, depth) + t * 1.35) + amp * 0.4 * sin(v * 97.0 - t * 0.8 + u * 9.0);
                float dy = amp * 0.35 * sin(u * 31.0 + v * 70.0 + t * 0.95);
                float2 suv = uv + float2(dx, -dy / bandH);
                half4 color = (tex2D(_MainTex, suv) + _TextureSampleAdd) * IN.color;

                // vệt phản chiếu dưới mặt trời / mặt trăng: các vạch ngang ngắn, đổi chỗ theo bậc
                float ts = floor(t * 5.0);
                float rows = _Rows / (0.18 + depth);                  // xa chân trời thì vạch thưa ra
                float rowF = v * rows;
                float row = floor(rowF);
                float fr = frac(rowF);
                float rowLine = smoothstep(0.30, 0.40, fr) * (1.0 - smoothstep(0.60, 0.70, fr));
                float w = 0.012 + 0.07 * depth;                       // cột rộng dần về phía người xem
                float cx = (u - _PierSun.x) / w;
                float col = exp(-cx * cx * 1.6);
                float seg = floor((u - _PierSun.x) / (w * 0.42) + hash21(float2(row, 3.1)) * 3.0);
                float dash = step(0.38, hash21(float2(row * 1.7 + seg, ts)));
                float refl = _PierSun.z * col * rowLine * dash * below;
                // lấp lánh rải rác: chấm ngang ngắn
                float2 gc = float2(floor(u * 70.0), floor(rowF * 0.5));
                float g = step(0.982, hash21(gc + floor(t * 2.5) * 7.13));
                float gx = frac(u * 70.0);
                float glint = g * rowLine * smoothstep(0.15, 0.3, gx) * (1.0 - smoothstep(0.7, 0.85, gx)) * _PierGlint * below;
                color.rgb += (_PierSunCol.rgb * refl * 0.95 + glint * 0.85) * color.a;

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
