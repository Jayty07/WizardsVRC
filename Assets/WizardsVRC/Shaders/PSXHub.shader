// A hub's own shader: the PSX look (Shaders/PSX.shader) for places whose light was painted into their corners when they
// were built, the way a PlayStation level's was (WizardsVRCSceneBuilder.HubLight.cs), so nothing is lit while you play:
//   - vertex colour = the light and the piece's own tint, already multiplied (square root of half of it, so dark corners
//     keep their steps); its alpha is how much of that light is a fire's, and flickers
//   - alpha 0 in a model's picture is a lamp, a window or a gem: it shines whatever the light (a coloured one's corners hold
//     its colour already, and say so with an alpha of 1)
//   - HUB_TILES: walls, floors and roofs wear the hub's repeating pictures, all in one stack (a texture array), so a whole
//     room's stone, wood and cloth is one draw call. Each corner says which picture, how many metres a tile is, and which
//     way the pattern lies; it flows if it's falling water. Each picture is there in three versions, one after the other, and
//     every repeat picks one of them (PsxVersion in PSXCommon.cginc); some move
//   - HUB_CHARM: loose things move by themselves (books circle, moths flutter, brooms sweep). It's all worked out here from
//     where each stands and what kind it is, so thousands of them cost no script, no animator and no draw call of their own
//   - HUB_RIG: props with joints of their own, whose moves are played here too (HubRig.cginc)
//   - HUB_ROOM: a private room, whose owner picks the colours. Its corners hold how much daylight (r), lamplight (g) and
//     firelight (b) reaches them and how much they glow (a), and whose colour they wear: their own, the fabric's, the
//     woodwork's or the lamps'. The colours come from the room (DormRoom sets them, one property block for all its pieces)
// Built-in pipeline, VR-safe (single-pass instanced).
Shader "WizardsVRC/PSX Hub"
{
    Properties
    {
        _MainTex ("Texture", 2D) = "white" {}
        _Cutoff ("Alpha Cutoff (0 = solid)", Range(0,1)) = 0
        _GlowAlpha ("Texture's Alpha is Glow", Range(0,1)) = 0
        _Bright ("Brightness", Range(0,2)) = 1

        [Header(PlayStation 1)]
        _SnapRes ("Vertex Snap Resolution (0 = off, 160 = real PS1)", Float) = 560
        _Affine ("Affine Texture Warp (0-1)", Range(0,1)) = 0.35
        _ColorDepth ("Colour Levels per Channel (32 = PS1, 256 = off)", Float) = 32
        _Saturation ("Saturation", Range(0,2)) = 1.15
        _Flicker ("Firelight Flicker", Range(0,1)) = 0.35

        [Header(Repeating pictures)]
        [Toggle(HUB_TILES)] _Tiled ("Wears the hub's stack of pictures", Float) = 0
        [NoScaleOffset] _Tiles ("The stack", 2DArray) = "" {}
        _Stills ("How many of its pictures keep still (the rest move)", Float) = 999
        [Toggle(HUB_CHARM)] _Charm ("Things move by themselves", Float) = 0
        [Toggle(HUB_RIG)] _Rigged ("Things have joints", Float) = 0
        [NoScaleOffset] _Rigs ("What the joints do", 2D) = "black" {}

        [Header(A private room)]
        [Toggle(HUB_ROOM)] _Room ("Its owner picks the colours", Float) = 0
        _Tint ("Its own tint", Color) = (1,1,1,1)
        _Fabric ("Fabric", Color) = (0.35,0.42,0.82,1)
        _Timber ("Woodwork", Color) = (0.63,0.42,0.25,1)
        _Lamp ("Lamplight", Color) = (1,0.85,0.56,1)
        _Fire ("Firelight", Color) = (1,0.6,0.3,1)
        _Day ("Daylight", Color) = (0.62,0.56,0.66,1)
        _Dim ("Lamps turned up (0-1.5)", Range(0,1.5)) = 1
        _Layer ("Which picture (walls, floor, ceiling)", Float) = 0
        _Metres ("How big a tile of it is", Float) = 3
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.5
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #pragma shader_feature_local HUB_TILES
            #pragma shader_feature_local HUB_CHARM
            #pragma shader_feature_local HUB_ROOM
            #pragma shader_feature_local HUB_RIG
            #include "UnityCG.cginc"
            #include "PSXCommon.cginc"
            #if defined(HUB_CHARM) || defined(HUB_RIG)          // (nothing loose is tiled, and a room's things stay put)
            #undef HUB_TILES
            #undef HUB_ROOM
            #endif
            #if defined(HUB_RIG)
            #undef HUB_CHARM
            #include "HubRig.cginc"
            #endif

            #if defined(HUB_TILES)
            Texture2DArray _Tiles;
            SamplerState sampler_Tiles;
            float _Stills;
            #else
            sampler2D _MainTex;
            float4 _MainTex_ST;
            #endif
            float _SnapRes, _Affine, _ColorDepth, _Saturation, _Cutoff, _GlowAlpha, _Bright, _Flicker, _Dim, _Layer, _Metres;
            fixed4 _Tint, _Fabric, _Timber, _Lamp, _Fire, _Day;

            struct appdata
            {
                float4 vertex : POSITION;
                float2 uv : TEXCOORD0;
                float4 color : COLOR;
                #if defined(HUB_RIG)
                float4 rig : TEXCOORD1;         // the joints it hangs on (RigCorner)
                #elif defined(HUB_CHARM)
                float4 charm : TEXCOORD1;       // where it turns and swings about, and what kind it is
                float4 charm2 : TEXCOORD2;      // its heading (of a turn), its phase, its size (of 12.75 metres), spare
                #elif defined(HUB_ROOM) || defined(HUB_TILES)
                float4 extra : TEXCOORD1;       // a room's piece: its own tint, and whose colour it wears (0 its own, 1/3 the fabric's, 2/3 the wood's, 1 the lamps')
                #endif                          // a tiled part: which picture, metres a tile (of 25.5), which way it lies, how fast it flows
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 affineUv : TEXCOORD1;
                float4 screen : TEXCOORD2;
                float4 light : TEXCOORD3;           // (w: whether its picture's alpha still has a say)
                UNITY_FOG_COORDS(4)
                #if defined(HUB_TILES)
                nointerpolation float layer : TEXCOORD5;
                #endif
                UNITY_VERTEX_OUTPUT_STEREO
            };

            #if defined(HUB_CHARM)
            // Kinds, in the order of HubCharms in WizardsVRCSceneBuilder.HubMerge.cs:
            //   0 still, 1 Drift, 2 Cloud, 3 FloatingBook, 4 Spin, 5 Flutter, 6 Flock, 7 School, 8 Post, 9 Round, 10 Sway, 11 Dance, 12 Write,
            //   13 Pour, 14 Sweep, 15 Knit, 16 Paint, 17 Glide, 18 Flicker, 19 Carpet, 20 Float, 21 Twinkle, 22 Comet, 23 Whale, 24 StarfallCrystal,
            //   25 Wheel, 26 Tumble, 27 Lope, 28 Juggle, 29 Swirl, 30 Line, 31 Shimmer, 32 Loop, 33 Lap,
            //   34 Cog, 35 CogBack, 36 Mill, 37 MillBack, 38 Piston, 39 Tram, 40 Leap, 41 Bucket
            // bob (metres), how fast (radians a second); spin (radians a second); how far it wanders (metres)
            static const float4 CHARM_A[42] = {
                float4(0, 0, 0, 0), float4(.16, .7, .05, .22), float4(.10, .35, 0, .7), float4(.16, .9, .22, .12), float4(0, 0, .35, 0),
                float4(.22, 1.3, 0, .75), float4(.35, .8, 0, 1.3), float4(.18, .9, 0, .5), float4(.2, .9, 0, 1.7), float4(.45, .5, 0, 0),
                float4(0, 0, 0, 0), float4(.07, 5, 0, 0), float4(.012, 13, 0, .05), float4(.06, 1.1, 0, .06), float4(0, 0, 0, .35),
                float4(.02, 4, 0, 0), float4(.07, 2.7, 0, .12), float4(.1, .5, 0, 1.6), float4(0, 0, 0, 0), float4(.18, .8, 0, .3),
                float4(.035, 1.4, .02, .15), float4(.1, .5, 0, 0), float4(0, 0, 0, 0), float4(1.5, .22, 0, 0), float4(.3, .8, .2, 0),
                float4(0, 0, .9, 0), float4(.35, 2.3, 0, 8), float4(.22, 5.2, 0, 3.4), float4(.10, 1.2, 2.6, 0), float4(0, 0, 3.4, 2.4),
                float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(.6, .5, 0, 8), float4(.35, .6, 0, 0), float4(0, 0, .05, 0),
                float4(0, 0, -.05, 0), float4(0, 0, .16, 0), float4(0, 0, -.16, 0), float4(.7, 1.7, 0, 0), float4(.03, 9, 0, 0),
                float4(0, 0, 0, 0), float4(0, 0, 0, 0) };
            // how far it swings (radians), how fast; its wings' beat (metres up per metre out), how fast
            static const float4 CHARM_B[42] = {
                float4(0, 0, 0, 0), float4(.03, .6, 0, 0), float4(0, 0, 0, 0), float4(.10, .7, 0, 0), float4(0, 0, 0, 0),
                float4(.10, 2.1, .85, 9), float4(.06, 1.4, .35, 6), float4(.04, 1.2, 0, 0), float4(.12, .9, .5, 5), float4(.05, .8, .12, 3),
                float4(.075, .8, 0, 0), float4(.22, 2.5, 0, 0), float4(.13, 6.5, 0, 0), float4(.05, 1.1, 0, 0), float4(.20, 1.4, 0, 0),
                float4(.10, 8, 0, 0), float4(.16, 2.2, 0, 0), float4(.05, .5, 0, 0), float4(0, 0, 0, 0), float4(.03, .8, 0, 0),
                float4(.07, 1.1, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(.02, .3, .03, .6), float4(0, 0, 0, 0),
                float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(.09, .7, 0, 0),
                float4(.02, .8, 0, 0), float4(0, 0, 0, 0), float4(.05, 1.2, .18, 6), float4(.03, 1.1, 0, 0), float4(0, 0, 0, 0),
                float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(0, 0, 0, 0), float4(.01, 3, 0, 0),
                float4(0, 0, 0, 0), float4(.03, 1.3, 0, 0) };

            float2 Turn(float2 p, float a)      // clockwise seen from above, as Unity's yaw
            {
                float s, c;
                sincos(a, s, c);
                return float2(p.x * c + p.y * s, p.y * c - p.x * s);
            }

            float3 Charmed(float3 wp, float3 at, float kind, float4 k)
            {
                int i = (int)(kind + 0.5);
                float4 a = CHARM_A[i], b = CHARM_B[i];
                float t = _Time.y + k.y * 61.0, ph = k.y * 6.2832, size = clamp(k.z, 0.3, 3.0);
                float3 l = wp - at;
                float2 fwd = float2(sin(k.x), cos(k.x)), right = float2(fwd.y, -fwd.x);
                float along = dot(l.xz, fwd), out_ = dot(l.xz, right);

                // some turn over first: a wind pump's wheel and juggled horseshoes round their own nose, a tumbleweed as far as it rolls, a fox as it bounds
                float run = i == 26 ? a.w * sin(t * 0.23 + ph) : 0;
                bool rolls = i == 25 || i == 28 || i == 36 || i == 37;          // (about its own axle, or its nose)
                if (rolls || i == 26 || i == 27)
                {
                    float s, c;
                    sincos(i == 26 ? run / max(0.2, size * 0.5) : i == 27 ? 0.20 * cos(t * a.y) : a.z * t, s, c);
                    if (rolls) { float o = out_ * c - l.y * s; l.y = out_ * s + l.y * c; out_ = o; }
                    else { float o = along * c + l.y * s; l.y = l.y * c - along * s; along = o; }
                    l.xz = fwd * along + right * out_;
                }

                // wings, tails and cloth: the piece bends
                l.y += abs(out_) * b.z * sin(t * b.w + ph);
                if (i == 7 || i == 23 || i == 33) l.xz += right * sin(along * 3.0 / size - t * (i == 23 ? 0.9 : 5.0)) * 0.10 * abs(along);
                if (i == 31) l.xz += right * sin(l.y * 1.6 + t * 3.2) * 0.06;
                if (i == 19) l.y += 0.07 * sin(along * 4.0 - t * 5.0);
                if (i == 18) l.y *= 1.0 + 0.16 * sin(t * 11.0) * sin(t * 7.3 + ph);
                if (i == 21) l *= 1.0 + 0.16 * sin(t * 2.4);

                // it swings about its hold (a lamp from above, a broom from below), and tips
                float2 sw = b.x * float2(sin(t * b.y + ph), sin(t * b.y * 0.83 + ph * 2.0));
                if (i == 13) sw = fwd * 0.55 * smoothstep(0.1, 0.9, sin(t * 0.9)) + sw * 0.2;
                if (i == 14) sw = right * 0.30 * sin(t * 1.4);
                l.xz += l.y * sw;

                // it turns
                float yaw = a.z * t;
                if (i == 11) yaw = 0.5 * sin(t * 1.25);
                if (rolls) yaw = 0;
                l.xz = Turn(l.xz, yaw);

                // it bobs and wanders
                float3 go = float3(0, a.x * sin(t * a.y + ph) * (i <= 3 ? size * 0.6 : 1.0), 0);
                go.xz += a.w * float2(sin(t * (i == 12 ? 7.0 : 0.43) + ph), sin(t * (i == 12 ? 11.0 : 0.31) + ph * 3.0));
                if (i == 14) go.xz = right * 0.45 * sin(t * 1.4 - 0.6) + fwd * a.w * sin(t * 0.21);
                if (i == 16) go = float3(right.x, 0, right.y) * a.w * sin(t * 2.2) + float3(0, a.x * sin(t * 3.1), 0);
                if (i == 8)                     // post on the wing: round and round a spot, leaning in
                {
                    float r = t * 0.75;
                    l.xz = Turn(l.xz, r + 1.5708 - k.x);
                    go.xz = a.w * float2(sin(r), cos(r));
                }
                if (i == 26) go = float3(fwd.x * run, a.x * abs(sin(t * a.y)), fwd.y * run);
                if (i == 27 || i == 32)         // running, or flying, in a ring of its own
                {
                    float r = t * (i == 27 ? 1.05 : 0.34);
                    l.xz = Turn(l.xz, r + 1.5708 - k.x);
                    go = float3(a.w * sin(r), a.x * (i == 27 ? abs(sin(t * a.y)) : sin(t * a.y + ph)), a.w * cos(r));
                }
                if (i == 33)                    // up Archrock's river and down again, round the steamer (its course is laid out in Tools/blender/lay_archrock_out.py)
                {
                    const float R = 12.4, H = 40.0, half_ = 2.0 * H + 3.14159 * R;
                    float s = frac(_Time.y * 2.1 / (2.0 * half_) + k.y) * 2.0 * half_, side = s < half_ ? 1.0 : -1.0;
                    s -= s < half_ ? 0.0 : half_;
                    float q = max(0.0, s - 2.0 * H) / R;
                    float2 c = side * float2(cos(q), sin(q)) * (R + 1.2 * sin(k.y * 91.0)) + float2(0, side * (min(s, 2.0 * H) - H) - 10.0);
                    l.xz = Turn(l.xz, (side > 0 ? 0.0 : 3.14159) - q - k.x);
                    at.xz = c;
                }
                if (i == 40)                    // out of the gold, over, and back in, every so often
                {
                    float u = frac(t * 0.11) * 3.2, up = saturate(u);
                    go = float3(fwd.x, 0, fwd.y) * (up - 0.5) * 7.0 + float3(0, 15.0 * up * (1.0 - up) - 1.6, 0);
                    float s, c;
                    sincos((0.5 - up) * 2.2, s, c);
                    along = dot(l.xz, fwd); out_ = dot(l.xz, right);
                    float o = along * c - l.y * s; l.y = along * s + l.y * c; l.xz = fwd * o + right * out_;
                    if (u >= 1.0) l = 0;
                }
                if (i == 41)                    // a bucket on an endless chain: up one side, over, and down the other (28 m of it, 1.8 across)
                {
                    float u = frac(t * 0.022 + k.x * 0.159) * 2.0, side = u < 1.0 ? -1.0 : 1.0;
                    go = float3(right.x, 0, right.y) * side * 0.9 + float3(0, (u < 1.0 ? u : 2.0 - u) * 28.0, 0);
                }
                if (i == 22)                    // a shooting star: across the sky and gone
                {
                    float u = frac(t * 0.045);
                    go = float3(fwd.x, -0.12, fwd.y) * (u - 0.5) * 190.0;
                    l *= saturate(u * 9.0) * saturate((1.0 - u) * 9.0);
                }
                float3 p = at + l + go;
                if (i == 9 || i == 23 || i == 39)          // round the great tree, or the drill, clockwise
                {
                    float3 hub = mul(unity_ObjectToWorld, float4(0, 0, 0, 1)).xyz;
                    hub.xz = 0;                 // (the hub stands round the world's middle)
                    p.xz = Turn(p.xz, _Time.y * (i == 9 ? 1.6 / max(12.0, length(at.xz)) : i == 39 ? 5.2 / max(12.0, length(at.xz)) : 0.018));
                }
                return p;
            }
            #endif

            v2f vert (appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                float3 rest = mul(unity_ObjectToWorld, float4(v.vertex.xyz, 1)).xyz, wp = rest;
                #if defined(HUB_RIG)
                wp = mul(unity_ObjectToWorld, float4(RigCorner(v.vertex.xyz, v.rig), 1)).xyz;
                #elif defined(HUB_CHARM)
                wp = Charmed(rest, mul(unity_ObjectToWorld, float4(v.charm.xyz, 1)).xyz, v.charm.w, v.charm2 * float4(6.2832, 1, 12.75, 1));
                #endif
                float4 clip = PsxSnap(UnityWorldToClipPos(wp), _SnapRes);
                float w = max(clip.w, 0.0001);
                o.pos = clip;
                o.screen = ComputeScreenPos(clip);

                #if defined(HUB_TILES)
                #if defined(HUB_ROOM)
                o.uv = v.uv / max(_Metres, 0.1);    // (a room's walls are laid out in metres)
                o.layer = _Layer;
                #else
                // Laid flat on what lies, along the wall on what stands; or as the model has it.
                float metres = max(v.extra.y * 25.5, 0.1), lies = v.extra.z * 255.0;
                o.uv = lies < 0.5 ? wp.xz / metres : lies < 1.5 ? wp.zy / metres : lies < 2.5 ? wp.xy / metres : v.uv;
                o.uv.y += fmod(_Time.y * v.extra.w * 2.0, 289.0);     // (289 repeats on, the same versions come round again)
                o.layer = floor(v.extra.x * 255.0 + 0.5);
                #endif
                #else
                o.uv = TRANSFORM_TEX(v.uv, _MainTex);
                #endif
                o.affineUv = float3(o.uv * w, w);

                float4 kept = float4(v.color.rgb * v.color.rgb * 2.0, v.color.a);
                // Firelight breathes: a slow swell and a quick shiver, not in step from one hearth to the next.
                float h = dot(floor(rest / 9.0), float3(1.7, 3.1, 2.3)), f = sin(_Time.y * 9.1 + h) * sin(_Time.y * 5.3 + h * 1.9) + 0.5 * sin(_Time.y * 17.0 + h * 2.7);
                #if defined(HUB_ROOM)
                float3 own = _Tint.rgb;
                float whose = 0;
                #if !defined(HUB_TILES)
                whose = v.extra.a;
                own *= v.extra.a < 0.17 ? v.extra.rgb * v.extra.rgb : v.extra.a < 0.5 ? _Fabric.rgb : v.extra.a < 0.83 ? _Timber.rgb : _Lamp.rgb;
                #endif
                float shine = whose < 0.1;
                float3 light = kept.r * _Day.rgb + kept.g * _Lamp.rgb * _Dim + kept.b * _Fire.rgb * (1.0 + _Flicker * f * 0.5);
                light = (light + kept.a * (0.35 + 0.65 * _Dim)) * own;
                #else
                float shine = kept.a < 0.95;
                float3 light = kept.rgb * (1.0 + shine * kept.a * _Flicker * f * 0.5);
                #endif
                o.light = float4(min(light * lerp(1.0, _Bright, shine), 2.0), shine);
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            #if defined(HUB_TILES)
            // Which sheet of the stack a picture's repeat at 'uv' is on: first the pictures that keep still, three versions of each,
            // then the ones that move, eight frames to a version.
            float Sheet(float picture, float2 uv)
            {
                float version = PsxVersion(uv);
                return picture < _Stills - 0.5 ? picture * 3.0 + version : _Stills * 3.0 + ((picture - _Stills) * 3.0 + version) * PSX_FRAMES + PsxFrame();
            }
            #endif

            fixed4 frag (v2f i) : SV_Target
            {
                float2 uv = lerp(i.uv, i.affineUv.xy / i.affineUv.z, PsxAffine(_Affine));
                #if defined(HUB_TILES)
                fixed4 col = _Tiles.SampleGrad(sampler_Tiles, float3(uv, Sheet(i.layer, uv)), ddx(uv), ddy(uv));
                #else
                fixed4 col = tex2Dgrad(_MainTex, uv, ddx(uv), ddy(uv));
                #endif
                if (_Cutoff > 0) clip(col.a - _Cutoff);
                col.rgb *= lerp(i.light.rgb, float3(1.25, 1.25, 1.25), _GlowAlpha * (1 - col.a) * i.light.w);
                float grey = dot(col.rgb, float3(0.299, 0.587, 0.114));
                col.rgb = max(0, lerp(grey.xxx, col.rgb, _Saturation));
                UNITY_APPLY_FOG(i.fogCoord, col);
                col.rgb = PsxDither(col.rgb, i.screen, _ColorDepth);
                return col;
            }
            ENDCG
        }
    }
    Fallback "VertexLit"
}
