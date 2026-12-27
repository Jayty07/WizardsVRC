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
            #if defined(HUB_CHARM) || defined(HUB_RIG)          // (nothing loose is tiled)
            #undef HUB_TILES
            #endif
            #if defined(HUB_CHARM)                              // (and a room's things stay in it; but they have joints)
            #undef HUB_ROOM
            #endif
            #if defined(HUB_CHARM) || defined(HUB_RIG)
            #include "HubCharm.cginc"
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
                #if defined(HUB_RIG) && defined(HUB_ROOM)
                float4 extra : TEXCOORD1;       // a room's piece: its own tint, and whose colour it wears
                float4 rig : TEXCOORD2;         // and the joints it hangs on
                #elif defined(HUB_RIG)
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
                wp = Charmed(rest, mul(unity_ObjectToWorld, float4(v.charm.xyz, 1)).xyz, v.charm.w, v.charm2 * float4(6.2832, 1, 12.75, 1), 0);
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
