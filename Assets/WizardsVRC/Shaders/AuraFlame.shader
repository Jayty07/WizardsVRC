// The battle aura round a caster as they charge a spell (SpellCinematic.AnimateAura): a ring of tongues of flame standing round them.
// The mesh (WizardsVRCSceneBuilder.SpellCast.cs: AuraBlazeMesh) is a few rings of upright strips, each knowing where it stands and how
// tall it is; this shader makes them burn:
//   - every tongue leaps and sinks back in its own time, leans in towards the top, and sways, more towards its tip;
//   - noise rising through it cuts its outline: whole at the root, licks and gaps higher up;
//   - three flat bands of colour, as a PlayStation would have it: white-hot at the root (_Core), the school's colour (_Color), and a
//     deeper edge;
//   - the ones between you and whoever stands inside are faint, the ones beside and behind them are not: they're wrapped in it, not hidden;
//   - it covers a part of what's behind it (_Solid), so that it's the school's colour against a bright sky too, not white.
// _Power is its brightness (the script drives it: the ignition, each beat, the flare before the release).
Shader "WizardsVRC/AuraFlame"
{
    Properties
    {
        _Color ("Flame colour", Color) = (1, 0.8, 0.3, 1)
        _Core ("Colour at its root", Color) = (1, 1, 1, 1)
        _Power ("Brightness", Range(0, 6)) = 1
        _Flicker ("Flicker speed", Float) = 9
        _Wobble ("How far the flames lick", Range(0, 0.6)) = 0.16
        _Solid ("Covers what's behind it", Range(0, 1)) = 0.8
        _Front ("How much of the ones in front of the caster shows", Range(0, 1)) = 0.12
        _Seed ("Phase (so two rings don't move together)", Float) = 0
    }
    SubShader
    {
        Tags { "Queue"="Transparent+5" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Cull Off
        ZWrite Off
        Blend One OneMinusSrcAlpha

        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"

            fixed4 _Color, _Core;
            float _Power, _Flicker, _Wobble, _Solid, _Front, _Seed;

            struct appdata
            {
                float4 vertex : POSITION;
                float2 uv : TEXCOORD0;      // across it (-1 to 1), up it (0 to 1)
                float2 who : TEXCOORD1;     // which way it stands from the middle (radians), its own number (0 to 1)
                float2 size : TEXCOORD2;    // how tall it is
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };
            struct v2f
            {
                float4 pos : SV_POSITION;
                float4 uv : TEXCOORD0;      // across, up, its own number, how tall it is just now
                float front : TEXCOORD1;
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float hash2 (float2 p)
            {
                float3 q = frac(float3(p.xyx) * float3(0.1031, 0.1030, 0.0973));
                q += dot(q, q.yzx + 33.33);
                return frac((q.x + q.y) * q.z);
            }

            // Smooth noise, 0 to 1.
            float noise2 (float2 p)
            {
                float2 i = floor(p), f = frac(p);
                f = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(hash2(i), hash2(i + float2(1, 0)), f.x), lerp(hash2(i + float2(0, 1)), hash2(i + float2(1, 1)), f.x), f.y);
            }

            v2f vert (appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float u = v.uv.y, own = frac(v.who.y + _Seed * 0.37);
                float t = _Time.y * _Flicker * 0.1 + _Seed;
                float3 outward = float3(cos(v.who.x), 0, sin(v.who.x)), along = float3(-outward.z, 0, outward.x);
                // It leaps and sinks back.
                float leap = 0.5 + 0.5 * sin(t * (4.0 + 4.0 * own) + own * 40.0);
                float tall = v.size.x * lerp(0.62, 1.14, leap);
                // Bulging a little above the root, drawn in towards the top; swaying, more the higher up it is.
                float r = dot(v.vertex.xyz, outward), q = dot(v.vertex.xyz, along);
                r *= (1.0 + 0.20 * sin(3.14159 * u)) * (1.0 - 0.52 * u * u);
                float sway = _Wobble * u * saturate(v.size.x * 1.2);        // (little ones sway little)
                r += sin(u * 3.1 - t * 5.3 + own * 29.0) * sway * 0.32;
                q += (sin(u * 4.6 - t * 7.0 + own * 17.0) * 0.55 + sin(u * 8.0 - t * 11.0 + own * 53.0) * 0.18) * sway;
                float3 p = outward * r + along * q;
                p.y = v.vertex.y / max(v.size.x, 0.001) * tall;
                float4 moved = float4(p, 1.0);
                o.pos = UnityObjectToClipPos(moved);
                float3 way = UnityObjectToWorldDir(outward);
                float3 eye = WorldSpaceViewDir(moved);
                o.front = saturate(dot(normalize(float3(way.x, 0, way.z)), normalize(float3(eye.x, 0.0001, eye.z))));
                o.uv = float4(v.uv.x, u, own, tall);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float s = i.uv.x, u = i.uv.y, own = i.uv.z;
                float t = _Time.y * _Flicker * 0.1 + _Seed;
                float n = noise2(float2(s * 1.5 + own * 37.0, u * 3.4 * i.uv.w - t * 4.2)) * 0.65 + noise2(float2(s * 3.4 + own * 91.0, u * 8.0 * i.uv.w - t * 7.5)) * 0.35;
                float fire = (1.0 - s * s) * (1.10 - u) * 1.22 + (n - 0.5) * (0.35 + 1.05 * u);
                clip(fire - 0.20);
                float mid = step(0.40, fire), core = step(0.86, fire);
                fixed3 col = lerp(_Color.rgb * 0.74, _Color.rgb, mid);
                col = lerp(col, lerp(_Color.rgb, _Core.rgb, 0.8), core);
                float lit = saturate(_Power * 2.0) * (0.55 + 0.17 * min(_Power, 2.5));
                float a = saturate(lit * lerp(1.0, _Front, i.front * i.front) * (0.82 + 0.18 * mid));
                col *= 0.86 + 0.12 * _Power;
                return fixed4(col * a, a * _Solid);
            }
            ENDCG
        }
    }
}
