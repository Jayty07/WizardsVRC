// PSX veil: the light that hangs in a portal. A slow whirl of a few flat colours round a bright eye, two sets of arms
// turning against each other, now and then a spark, all in chunky square pixels and 15-bit colour with ordered dithering.
// Unlit, opaque (no overdraw to pay for), fogged, VR-safe.
//
// Use it on the Fx/Veil model, or on any flat sheet one unit across and one high round its own middle: the whirl is
// drawn in the sheet's own metres, so it stays round however the sheet is stretched.
Shader "WizardsVRC/PSXVeil"
{
    Properties
    {
        _Color ("Light", Color) = (0.65, 0.4, 1, 1)
        _DeepColor ("Deep", Color) = (0.1, 0.05, 0.26, 1)
        _HotColor ("Eye and Sparks", Color) = (1, 0.94, 1, 1)
        _Arms ("Arms", Float) = 3
        _Speed ("Turns per Second", Float) = 0.12
        _Pixels ("Pixels across the Longer Side", Float) = 44
        _Glow ("Brightness", Range(0, 2)) = 1
        _SnapRes ("Vertex Snap Resolution (0 = off)", Float) = 560
        _ColorDepth ("Colour Levels per Channel (32 = PS1)", Float) = 32
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "PSXCommon.cginc"

            fixed4 _Color, _DeepColor, _HotColor;
            float _Arms, _Speed, _Pixels, _Glow, _SnapRes, _ColorDepth;

            struct appdata
            {
                float4 vertex : POSITION;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float4 at : TEXCOORD0;      // xy: metres from the sheet's middle; zw: the sheet's size in metres
                float4 screen : TEXCOORD1;
                UNITY_FOG_COORDS(2)
                UNITY_VERTEX_OUTPUT_STEREO
            };

            v2f vert (appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 wp = mul(unity_ObjectToWorld, v.vertex).xyz;
                float4 clip = PsxSnap(UnityWorldToClipPos(wp), _SnapRes);
                o.pos = clip;
                float2 size = float2(length(mul((float3x3)unity_ObjectToWorld, float3(1, 0, 0))), length(mul((float3x3)unity_ObjectToWorld, float3(0, 1, 0))));
                o.at = float4(v.vertex.xy * size, size);
                o.screen = ComputeScreenPos(clip);
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float2 size = max(i.at.zw, 0.01);
                float cell = max(size.x, size.y) / max(_Pixels, 4.0);
                float2 pix = floor(i.at.xy / cell);
                float2 p = (pix + 0.5) * cell;
                float far = length(p) / (0.5 * min(size.x, size.y));
                float turn = atan2(p.y, p.x), t = _Time.y * _Speed * 6.2832;
                // Two sets of arms, wound tighter towards the eye; the second turns the other way, slower.
                float a = sin(turn * _Arms + 8.5 * log(far + 0.3) + t * _Arms);
                float b = sin(turn * (_Arms + 4.0) - 4.0 * log(far + 0.5) - t * 1.7);
                float v = a * 0.42 + b * 0.10 + 0.5 - 0.16 * saturate(far - 0.9);
                // Four flat steps of colour, the edge between two of them ragged by a pixel's worth of dither.
                v = floor(saturate(v) * 4.0 + PsxBayerAt(i.screen) * 0.35) / 3.0;
                float3 col = v < 0.17 ? _DeepColor.rgb : v < 0.5 ? lerp(_DeepColor.rgb, _Color.rgb, 0.45) : v < 0.84 ? _Color.rgb : lerp(_Color.rgb, _HotColor.rgb, 0.45);
                // The eye, breathing, and the light it throws on the arms next to it.
                float eye = 0.15 + 0.025 * sin(_Time.y * 1.7);
                col = lerp(col, _Color.rgb * 1.15, saturate(1.0 - (far - eye) * 3.2) * 0.7);
                if (far < eye) col = _HotColor.rgb;
                // Sparks.
                float when = floor(_Time.y * 2.5 + PsxHash(float3(pix, 3.0)) * 7.0);
                if (PsxHash(float3(pix, when)) > 0.992) col = _HotColor.rgb;

                fixed4 c = fixed4(col * _Glow, 1);
                UNITY_APPLY_FOG(i.fogCoord, c);
                c.rgb = PsxDither(c.rgb, i.screen, _ColorDepth);
                return c;
            }
            ENDCG
        }
    }
    Fallback Off
}
