// What comes off a hub's props: flames, steam, sparks, notes, snoring, moths... Each is a few little cards merged with
// everything else in its room, and flies here, by itself, for ever (Tools/blender/psxkit/rig.py says what there is;
// WizardsVRCSceneBuilder.HubRigs.cs lays the cards out; the pictures are Textures/Hub/Sprites.png: red = how much of the
// effect's colour, green = how white-hot, alpha = whether there's anything). No particle system, no script.
// Built-in pipeline, VR-safe (single-pass instanced): the cards face the eye but never roll with the head.
Shader "WizardsVRC/PSX Hub Fx"
{
    Properties
    {
        [NoScaleOffset] _MainTex ("Sprites", 2D) = "black" {}
        [NoScaleOffset] _Rigs ("What the joints do", 2D) = "black" {}
        _SnapRes ("Vertex Snap Resolution (0 = off, 160 = real PS1)", Float) = 560
        _ColorDepth ("Colour Levels per Channel (32 = PS1, 256 = off)", Float) = 32
        _Bright ("Brightness", Range(0,2)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "PSXCommon.cginc"
            #include "HubCharm.cginc"
            #include "HubRig.cginc"
            sampler2D _MainTex;
            float _SnapRes, _ColorDepth, _Bright;

            struct appdata
            {
                float4 vertex : POSITION;       // where it comes from, in the hub's space
                float4 color : COLOR;           // its colour, and how strong it is
                float2 uv : TEXCOORD0;          // this corner of its first frame
                float4 who : TEXCOORD1;         // which effect (of 65535), its own random number, which corner (0, 1, 2, 3 of 3), how far its frames start in (of 16)
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float4 tint : TEXCOORD1;
                float4 screen : TEXCOORD2;
                nointerpolation float solid : TEXCOORD3;
                float3 disc : TEXCOORD4;        // (a glow is worked out smooth, not read off the sheet)
                UNITY_FOG_COORDS(5)
                UNITY_VERTEX_OUTPUT_STEREO
            };

            float Rand(float a, float b) { return frac(sin(a * 91.17 + b * 47.53) * 43758.55); }

            v2f vert (appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                int at = RigStarts().y + (int)(v.who.x * 65535.0 + 0.5) * 4;
                float4 a = RigTexel(at), b = RigTexel(at + 1), q = RigTexel(at + 2), c = RigTexel(at + 3);
                // a: kind, seconds, size, joint; b: spread, rise, two more by kind; q: how it lies; c: frames, frames a second, how much it covers, how near
                int kind = (int)(a.x + 0.5);
                float size = max(dot(q, q), 0.0001);
                q /= sqrt(size);
                float seed = v.who.y, spread = b.x * size, rise = b.y * size, big = a.z * size * 0.5;
                float t = _Time.y / a.y + seed, u = frac(t), go = floor(t);
                float r1 = Rand(seed, go), r2 = Rand(seed + 0.37, go), r3 = Rand(seed + 0.71, go);
                int corner = (int)(v.who.z * 3.0 + 0.5);
                float2 card = float2(corner == 1 || corner == 2 ? 1 : -1, corner >= 2 ? 1 : -1);
                o.disc = float3(card, kind == 4 && c.x < 1.5 && c.z < 0.01);

                float3 from = v.vertex.xyz, p = 0;
                float alpha = v.color.a, roll = 0, tall = 1;
                bool upright = false, lies = false;
                float2 round_ = float2(cos(r1 * 6.2832), sin(r1 * 6.2832)) * sqrt(r2);
                if (kind == 0)                  // rises, swaying
                {
                    float2 sway = float2(sin(u * 5.1 + r1 * 6.3), cos(u * 4.3 + r2 * 6.3)) * spread * 0.45 * u;
                    p = RigTurn(q, float3(round_.x * spread, 0, round_.y * spread)) + float3(sway.x, rise * u * (0.75 + 0.5 * r3), sway.y);
                    big *= lerp(1.0, b.z, u);
                    alpha *= saturate(u * 7.0) * saturate((1.0 - u) * 2.6);
                    roll = b.w * (u + r3 - 0.5) * 3.0 * (r1 > 0.5 ? 1 : -1);
                }
                else if (kind == 1)             // falls, swinging
                {
                    float w = u * 7.0 + r1 * 6.3;
                    p = float3(round_.x * spread + sin(w) * b.z * size, rise * (1.0 - u), round_.y * spread + cos(w * 0.8) * b.z * size);
                    alpha *= saturate(u * 8.0) * saturate((1.0 - u) * 6.0);
                    roll = b.w * sin(w);
                }
                else if (kind == 2)             // goes round
                {
                    float w = seed * 6.2832 + _Time.y * b.z;
                    p = RigTurn(q, float3(cos(w) * spread, sin(w * 2.0 + r1 * 0) * rise, sin(w) * spread));
                    roll = b.w * sin(w);
                }
                else if (kind == 3)             // twinkles, here and there
                {
                    p = RigTurn(q, float3((r1 * 2 - 1) * spread, (r2 * 2 - 1) * rise, (r3 * 2 - 1) * spread));
                    big *= sin(u * 3.14159);
                    roll = b.z * r1 * 6.2832;
                }
                else if (kind == 4)             // hangs there and glows
                {
                    float w = _Time.y * 6.2832 / a.y + seed * 6.28;
                    big *= 1.0 + b.w * (sin(w) * 0.6 + sin(w * 2.7) * 0.4);
                    roll = b.z * _Time.y;
                }
                else if (kind == 5)             // a flame, standing on its foot
                {
                    upright = true;
                    card.y += 0.94;
                    big *= 1.0 + b.z * sin(_Time.y * 11.0 + seed * 40.0) * sin(_Time.y * 7.3 + seed * 17.0);
                }
                else if (kind == 6)             // bursts out and drops
                {
                    float w = u / max(b.z, 0.05);
                    float2 d = float2(cos(r1 * 6.2832), sin(r1 * 6.2832)) * (0.35 + 0.65 * r2);
                    p = float3(d.x * spread * w, rise * (w * 3.4 * (0.7 + 0.5 * r3) - w * w * 3.4 * b.w), d.y * spread * w);
                    alpha *= w < 1.0 ? saturate((1.0 - w) * 5.0) : 0;
                }
                else if (kind == 7)             // a ring that spreads on the floor
                {
                    lies = true;
                    big *= lerp(b.z, 1.0, sqrt(u));
                    alpha *= saturate(u * 9.0) * (1.0 - u);
                }
                else if (kind == 8)             // a shaft of light, up from its foot
                {
                    upright = true;
                    card.y = (card.y + 1.0) * rise / max(big, 0.001) * 0.5;
                    alpha *= 1.0 + b.z * sin(_Time.y * 6.2832 / a.y + seed * 6.28);
                }
                else if (kind == 9)             // a circle drawn on the floor, turning
                {
                    lies = true;
                    roll = b.z * _Time.y;
                    alpha *= 1.0 - b.w + b.w * sin(_Time.y * 6.2832 / a.y);
                }
                else if (kind == 10)            // flies over in an arc, and waits
                {
                    float w = saturate(u / max(b.z, 0.05));
                    p = RigTurn(q, float3((r1 - 0.5) * 0.2 * spread, 4.0 * w * (1.0 - w) * rise, spread * w));
                    alpha *= u < b.z ? 1 : 0;
                }
                else                            // flits about
                {
                    float w = _Time.y * 6.2832 / a.y, s = seed * 6.2832;
                    p = float3(sin(w + s) * 0.7 + sin(w * 2.3 + s * 3.0) * 0.3, sin(w * 1.7 + s * 5.0) * 0.6 + sin(w * 3.1 + s) * 0.4, cos(w * 1.1 + s * 2.0) * 0.7 + sin(w * 1.9 + s * 4.0) * 0.3) * float3(spread, rise, spread);
                }

                // It keeps with its joint; and some only show, or hide, when somebody's near.
                float3 here = from + p;
                if (a.w > 0.5) here = RigMoved(here, a.w);
                if (abs(c.w) > 0.01)
                {
                    float close = RigClose(RigNearest(mul(unity_ObjectToWorld, float4(from, 1)).xyz).w, abs(c.w));
                    alpha *= c.w > 0 ? close : 1.0 - close;
                }

                float3 wp = mul(unity_ObjectToWorld, float4(here, 1)).xyz;
                float2 k = float2(card.x * cos(roll) - card.y * sin(roll), card.x * sin(roll) + card.y * cos(roll)) * big;
                if (lies)
                {
                    float3 f = RigTurn(q, float3(k.x, 0, k.y));
                    wp += f;
                }
                else
                {
                    float3 eye = _WorldSpaceCameraPos - wp;
                    #if defined(USING_STEREO_MATRICES)
                    eye = (unity_StereoWorldSpaceCameraPos[0] + unity_StereoWorldSpaceCameraPos[1]) * 0.5 - wp;
                    #endif
                    float3 right = normalize(cross(float3(0, 1, 0), eye) + float3(0.0001, 0, 0)), up = upright ? float3(0, 1, 0) : normalize(cross(eye, right));
                    wp += right * -k.x + up * k.y;
                }
                // Nothing to see: every corner in one place, so nothing's drawn. The same goes for what can't be right (a sheet that
                // isn't this mesh's): the widest there is is a few metres, and better no spark than one that hides the whole castle.
                if (alpha < 0.004 || !(big < 24.0) || kind < 0 || kind > 11) wp = 0;

                float frame = floor(fmod(floor(_Time.y * c.y + seed * 16.0) + floor(v.who.w * 16.0 + 0.5), max(c.x, 1.0)));
                o.uv = v.uv + float2(frame / 16.0, 0);
                float4 clip = PsxSnap(UnityWorldToClipPos(wp), _SnapRes);
                o.pos = clip;
                o.screen = ComputeScreenPos(clip);
                o.tint = float4(v.color.rgb * v.color.rgb * _Bright, alpha);
                o.solid = c.z;
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float4 s = tex2D(_MainTex, i.uv);
                if (i.disc.z > 0.5)
                {
                    float r = saturate(1.0 - length(i.disc.xy));
                    s = float4(1, r * r * r * 0.6, 0, r * r * r);
                }
                float cover = s.a * saturate(i.tint.a);
                clip(cover - 0.002);
                float3 col = lerp(i.tint.rgb * (0.25 + 0.75 * s.r) * s.r, float3(1.0, 0.97, 0.88), s.g * s.g);
                // (light fades into the fog; what covers takes its colour)
                float4 lit = float4(col, 1);
                UNITY_APPLY_FOG_COLOR(i.fogCoord, lit, lerp(fixed4(0, 0, 0, 0), unity_FogColor, i.solid));
                col = PsxDither(lit.rgb * cover, i.screen, _ColorDepth);
                return fixed4(col, cover * i.solid);
            }
            ENDCG
        }
    }
}
