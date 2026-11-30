// Quầng sáng sau thẻ (màn mở thẻ mới CardUnlockView, kệ Huyền thoại của Sổ thẻ; người dùng 2026-11-30: "phần glow đằng sau nhìn xấu quá,
// làm glow ánh sáng mịn hơn, đều hơn" — thay tia vẽ tay mép răng cưa tia_xoay). Vẽ trên một Image vuông không sprite (uv 0..1):
// - lõi sáng tròn mịn ở giữa, nhạt dần ra ngoài (không mép);
// - tia đều nhau quanh tâm, mép mềm (cos lũy thừa), mờ dần theo bán kính; lớp tia mảnh thứ hai quay ngược chiều cho dày ánh;
// - quay chậm và thở nhẹ theo thời gian trong shader (không xoay transform mỗi khung, khỏi dựng lại lô vẽ canvas);
// - cộng sáng (Blend SrcAlpha One): màu Image là màu ánh sáng, alpha của màu Image là độ mạnh.
Shader "PokiClash/UIRadialGlow"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Core ("Độ sáng lõi", Range(0, 2)) = 0.85
        _CoreSize ("Bán kính lõi (0..1 nửa ảnh)", Range(0.05, 1)) = 0.42
        _Rays ("Số tia", Float) = 14
        _RaySharp ("Độ thon tia (lũy thừa)", Range(0.5, 12)) = 3
        _RayStrength ("Độ sáng tia", Range(0, 2)) = 0.6
        _RayReach ("Tầm với tia (0..1 nửa ảnh)", Range(0.2, 1)) = 0.95
        _Speed ("Vòng quay / giây", Float) = 0.035
        _Pulse ("Độ thở", Range(0, 0.5)) = 0.1
        _Flicker ("Bập bùng (từng tia, lõi)", Range(0, 1)) = 0.45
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
            float4 _ClipRect;
            float _Core, _CoreSize, _Rays, _RaySharp, _RayStrength, _RayReach, _Speed, _Pulse, _Flicker;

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

            float Hash(float n) { return frac(sin(n * 127.1 + 31.7) * 43758.5453); }

            // một lớp tia: n tia đều, mép mềm (cos lũy thừa), mờ theo bán kính; mỗi tia bập bùng theo nhịp riêng (băm số thứ tự tia)
            float Layer(float a, float r, float n, float rot, float sharp, float reach, float t, float seed)
            {
                float u = (a * n + rot) / 6.2831853;
                float id = floor(u + 0.5);
                float h1 = Hash(id + seed * 17.0), h2 = Hash(id * 1.7 + seed * 5.0);
                float flick = 1.0 - _Flicker + _Flicker * (0.5 + 0.5 * sin(t * (2.5 + 5.0 * h1) + h2 * 6.2831853))
                            * (0.6 + 0.4 * sin(t * (1.3 + 2.0 * h2) + h1 * 12.0));
                float ray = pow(saturate(0.5 + 0.5 * cos(u * 6.2831853)), sharp);
                float len = reach * (0.75 + 0.25 * h1); // tia dài ngắn so le
                float fall = saturate(1.0 - r / len);
                return ray * fall * fall * flick;
            }

            fixed4 frag(v2f IN) : SV_Target
            {
                float2 p = IN.uv * 2.0 - 1.0;
                float r = length(p);
                float a = atan2(p.y, p.x);
                float t = _Time.y;
                float spin = t * _Speed * 6.2831853;

                // lõi: quả cầu sáng mịn, chập chờn như ánh lửa
                float core = saturate(1.0 - r / _CoreSize);
                core = core * core * (3.0 - 2.0 * core);
                core *= 1.0 + _Flicker * 0.6 * (sin(t * 6.1) * 0.5 + sin(t * 9.7 + 1.1) * 0.3 + sin(t * 15.3 + 2.4) * 0.2);

                // ba lớp tia (người dùng 2026-11-30: "xoay nhiều layer và ánh sáng bập bùng"): lớp chính quay xuôi, lớp hai thưa hơn quay
                // ngược, lớp ba mảnh, dày, quay xuôi nhanh hơn; mỗi tia bập bùng riêng (nhịp lệch theo số thứ tự tia)
                float base = smoothstep(0.02, 0.22, r); // giữa tâm không gom tia thành chấm
                float rays = 0.0;
                rays += Layer(a, r, _Rays, spin, _RaySharp, _RayReach, t, 1.0) * 1.0;
                rays += Layer(a, r, floor(_Rays * 0.6 + 0.5), -spin * 0.7 + 1.3, _RaySharp * 0.7, _RayReach * 0.8, t, 2.0) * 0.6;
                rays += Layer(a, r, floor(_Rays * 1.7 + 0.5), spin * 1.6 + 0.4, _RaySharp * 2.4, _RayReach * 1.05, t, 3.0) * 0.4;
                rays *= base;

                float pulse = 1.0 + _Pulse * sin(t * 2.1);
                float k = (core * _Core + rays * _RayStrength) * pulse;
                fixed4 color = fixed4(IN.color.rgb, saturate(k) * IN.color.a);
                #ifdef UNITY_UI_CLIP_RECT
                color.a *= UnityGet2DClipping(IN.worldPosition.xy, _ClipRect);
                #endif
                return color;
            }
        ENDCG
        }
    }
}
