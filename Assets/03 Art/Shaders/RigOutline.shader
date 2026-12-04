// Viền sticker cho nhân vật rig AtomSpine của đảo Casino (Lão Mực, máy quả "Háu Ăn"; người dùng 2026-12-04: "thêm shader viền trắng cho
// các nhân vật trong đảo casino"). Cùng kiểu viền của tướng (StickerOutline): lưới rig vẽ vào RenderTexture (DealerLayer, ảnh đã nhân
// alpha), shader lấy mẫu độ phủ 8 hướng để vẽ viền trắng rồi viền mực bên ngoài; bề viền trắng run nhẹ theo nhiễu cho ra mép giấy xé.
// _Under (lớp trước của Lão Mực: tay, ống tay): ảnh của lớp sau cùng khung; chỗ lớp sau đã phủ (phía trên mép bàn _UnderCut, tính theo v)
// thì không vẽ viền của lớp trước, để tay đè lên thân không bị viền trắng chen giữa (viền chỉ chạy quanh hình bóng chung).
Shader "PokiClash/RigOutline"
{
    Properties
    {
        [PerRendererData] _MainTex ("Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _White ("Viền trắng (texel)", Float) = 6
        _Ink ("Viền mực (texel)", Float) = 3
        _Wobble ("Độ run mép trắng", Range(0,0.5)) = 0.18
        _Under ("Ảnh lớp sau", 2D) = "black" {}
        _UseUnder ("Dùng ảnh lớp sau", Float) = 0
        _UnderCut ("Mép bàn (v)", Float) = 0

        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _ColorMask ("Color Mask", Float) = 15
    }

    SubShader
    {
        Tags { "Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane" }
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
            #pragma target 2.0
            #include "UnityCG.cginc"
            #include "UnityUI.cginc"
            #pragma multi_compile_local _ UNITY_UI_CLIP_RECT

            struct appdata_t { float4 vertex : POSITION; float4 color : COLOR; float2 texcoord : TEXCOORD0; };
            struct v2f { float4 vertex : SV_POSITION; fixed4 color : COLOR; float2 uv : TEXCOORD0; float4 wpos : TEXCOORD1; };

            sampler2D _MainTex, _Under;
            float4 _MainTex_TexelSize;
            fixed4 _Color;
            float _White, _Ink, _Wobble, _UseUnder, _UnderCut;
            float4 _ClipRect;
            fixed4 _PokiInk;

            v2f vert(appdata_t v)
            {
                v2f o;
                o.wpos = v.vertex;
                o.vertex = UnityObjectToClipPos(v.vertex);
                o.uv = v.texcoord;
                o.color = v.color * _Color;
                return o;
            }

            float Around(float2 uv, float r)
            {
                float2 t = _MainTex_TexelSize.xy * r;
                float a = 0;
                a = max(a, tex2D(_MainTex, uv + float2( t.x, 0)).a);
                a = max(a, tex2D(_MainTex, uv + float2(-t.x, 0)).a);
                a = max(a, tex2D(_MainTex, uv + float2(0,  t.y)).a);
                a = max(a, tex2D(_MainTex, uv + float2(0, -t.y)).a);
                a = max(a, tex2D(_MainTex, uv + t * 0.7071).a);
                a = max(a, tex2D(_MainTex, uv - t * 0.7071).a);
                a = max(a, tex2D(_MainTex, uv + float2(t.x, -t.y) * 0.7071).a);
                a = max(a, tex2D(_MainTex, uv + float2(-t.x, t.y) * 0.7071).a);
                return a;
            }

            float Hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }

            // nhiễu giá trị mượt theo toạ độ texel (mép giấy xé: mỗi ~14 texel một gợn)
            float Noise(float2 p)
            {
                float2 i = floor(p), f = frac(p);
                f = f * f * (3 - 2 * f);
                float a = Hash(i), b = Hash(i + float2(1, 0)), c = Hash(i + float2(0, 1)), d = Hash(i + float2(1, 1));
                return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
            }

            fixed4 frag(v2f i) : SV_Target
            {
                fixed4 c = tex2D(_MainTex, i.uv);
                // màu đã nhân alpha khi vẽ ra RT nền trong suốt: chia lại
                float3 art = c.a > 0.001 ? c.rgb / c.a : c.rgb;
                float2 px = i.uv * _MainTex_TexelSize.zw;
                float wob = 1 + _Wobble * (Noise(px / 14.0) * 2 - 1);
                float rw = _White * wob;
                float aw = Around(i.uv, rw);
                float ai = Around(i.uv, rw + _Ink);
                float ring = max(ai, aw);
                // lớp trước: bỏ viền chỗ lớp sau đã phủ (trên mép bàn)
                float under = tex2D(_Under, i.uv).a * step(_UnderCut, i.uv.y) * _UseUnder;
                ring *= 1 - saturate(under * 1.5);
                aw *= 1 - saturate(under * 1.5);
                float3 col = lerp(_PokiInk.rgb, float3(1, 1, 1), aw);
                col = lerp(col, art, c.a);
                float a = max(ring, c.a);
                fixed4 o = fixed4(col, a) * i.color;
                #ifdef UNITY_UI_CLIP_RECT
                o.a *= UnityGet2DClipping(i.wpos.xy, _ClipRect);
                #endif
                return o;
            }
        ENDCG
        }
    }
}
