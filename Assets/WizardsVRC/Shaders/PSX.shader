// PSX lit shader in the style of the original PlayStation 1 platformers (Spyro the Dragon and friends):
//   - Gouraud lighting worked out per vertex (sun, sky/ground ambient and up to four point lights), never per pixel
//   - shadowed sides tinted cool (a purple-blue bounce) instead of going grey, and slightly boosted saturation
//   - "hand-painted" vertex colour: each vertex a touch lighter or darker, warmer or cooler, so big flat faces get the
//     soft colour gradients of baked PS1 levels
//   - light baked into the corners of buildings (vertex colours painted by Tools/blender), as those PS1 levels had it
//   - in a dungeon, every lamp's own light on what's round it, laid on when the world is built (LampLight.cs): no lights
//     in play, only a second colour on each corner, which breathes where the lamp is a fire
//   - vertices snapped to a coarse screen grid (the PS1 wobble), partly affine texture mapping (the texture swim)
//   - point-filtered textures, per-vertex fog, and 15-bit colour with the PS1's 4x4 ordered dither
//   - a repeating texture comes in three versions, and every repeat picks one (PsxVersion in PSXCommon.cginc);
//     a few move, eight frames round and round
// Built-in pipeline, VR-safe (single-pass instanced).
Shader "WizardsVRC/PSX"
{
    Properties
    {
        _Color ("Color", Color) = (1,1,1,1)
        _MainTex ("Texture", 2D) = "white" {}
        [HideInInspector] _TexB ("Texture, second version", 2D) = "white" {}
        [HideInInspector] _TexC ("Texture, third version", 2D) = "white" {}
        [Toggle] _Versions ("Each repeat picks one of the three", Float) = 0
        [HideInInspector] _AnimTex ("Texture, all its frames", 2D) = "white" {}
        [Toggle] _Moves ("It moves", Float) = 0
        _EmissionColor ("Emission", Color) = (0,0,0,0)
        _WorldUV ("World-space UVs: metres per texture tile (0 = mesh UVs)", Float) = 0
        _Cutoff ("Alpha Cutoff (0 = solid; e.g. 0.5 for banners with cut-out shapes)", Range(0,1)) = 0

        [Header(PlayStation 1)]
        _SnapRes ("Vertex Snap Resolution (0 = off, 160 = real PS1)", Float) = 560
        _Affine ("Affine Texture Warp (0-1)", Range(0,1)) = 0.35
        _ColorDepth ("Colour Levels per Channel (32 = PS1, 256 = off)", Float) = 32

        [Header(Spyro style colour)]
        _ShadowTint ("Shadow Tint (alpha = strength)", Color) = (0.32, 0.24, 0.62, 0.35)
        _VertexPaint ("Hand-painted Vertex Colour (0-1)", Range(0,1)) = 0.3
        _Saturation ("Saturation", Range(0,2)) = 1.15
        _PointLights ("Point Light Strength", Range(0,3)) = 0.8
        _GlowAlpha ("Texture's Alpha is Glow (models: 0 there = lit by itself)", Range(0,1)) = 0

        [Header(Layering)]
        _OffsetFactor ("Depth Offset Factor (negative = drawn in front of what it lies on)", Float) = 0
        _OffsetUnits ("Depth Offset Units", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            Offset [_OffsetFactor], [_OffsetUnits]
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #pragma multi_compile _ VERTEXLIGHT_ON
            #include "UnityCG.cginc"
            #include "Lighting.cginc"
            #include "PSXCommon.cginc"

            sampler2D _MainTex, _TexB, _TexC, _AnimTex;
            float4 _MainTex_ST;
            fixed4 _Color;
            fixed4 _EmissionColor;
            fixed4 _ShadowTint;
            float _SnapRes, _Affine, _WorldUV, _ColorDepth, _VertexPaint, _Saturation, _PointLights, _Cutoff, _GlowAlpha, _Versions, _Moves;

            struct appdata
            {
                float4 vertex : POSITION;
                float3 normal : NORMAL;
                float2 uv : TEXCOORD0;
                fixed4 color : COLOR;
                float4 lamp : TEXCOORD1;            // lamplight, square root of it over 2.4; alpha: how much of it is fire, halved (1 = nothing laid on here)
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 affineUv : TEXCOORD1;
                float4 screen : TEXCOORD2;
                fixed3 light : COLOR0;
                UNITY_FOG_COORDS(3)
                float3 world : TEXCOORD4;           // where it stands, and that times w (for the affine wobble), and which way it
                float3 affineWorld : TEXCOORD5;     // faces: a tiled surface picks its axis at the pixel, so round towers
                float3 facing : TEXCOORD6;          // have no facet with corners that disagree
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
                float w = max(clip.w, 0.0001);
                o.pos = clip;
                o.screen = ComputeScreenPos(clip);

                float3 n = UnityObjectToWorldNormal(v.normal);
                float2 uv = TRANSFORM_TEX(v.uv, _MainTex);
                o.world = wp;
                o.affineWorld = wp * w;
                o.facing = n;
                o.uv = uv;
                o.affineUv = float3(uv * w, w);

                // Gouraud lighting: sun + sky/ground ambient, worked out at the vertex only.
                float ndl = dot(n, normalize(_WorldSpaceLightPos0.xyz));
                float3 light = ShadeSH9(float4(n, 1)) + _LightColor0.rgb * max(0, ndl);
                // Sides turned away from the sun pick up a cool bounce instead of going flat grey.
                light += _ShadowTint.rgb * _ShadowTint.a * saturate(0.5 - ndl * 0.5);
                #if defined(VERTEXLIGHT_ON)
                light += _PointLights * Shade4PointLights(unity_4LightPosX0, unity_4LightPosY0, unity_4LightPosZ0,
                    unity_LightColor[0].rgb, unity_LightColor[1].rgb, unity_LightColor[2].rgb, unity_LightColor[3].rgb,
                    unity_4LightAtten0, wp, n);
                #endif
                // Hand-painted vertex colour (steady: it comes from the mesh's own vertex positions).
                float h1 = PsxHash(v.vertex.xyz * 1.7 + 3.1);
                float h2 = PsxHash(v.vertex.zxy * 2.3 + 11.7);
                light *= 1.0 + (h1 - 0.5) * _VertexPaint * 0.5;
                light += (h2 - 0.5) * _VertexPaint * float3(0.16, 0.04, -0.14);
                // Light baked into a building's corners by Tools/blender (its alpha says how much it counts; a mesh without
                // vertex colours is untouched).
                light *= lerp(float3(1, 1, 1), v.color.rgb, v.color.a);
                if (v.lamp.a < 0.75)
                {
                    // (Firelight breathes: a slow swell and a quick shiver, not in step from one lamp to the next.)
                    float t = _Time.y + dot(floor(wp / 9.0), float3(3.7, 1.9, 5.3));
                    float f = sin(t * 2.3) * 0.5 + sin(t * 9.1 + sin(t * 3.7) * 2.0) * 0.3 + sin(t * 17.0) * 0.2;
                    light += v.lamp.rgb * v.lamp.rgb * 2.4 * (1.0 + v.lamp.a * 0.36 * f);
                }
                // The PS1 modulated texture by vertex colour up to 2x brightness.
                o.light = clamp(light, 0, 2);

                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float2 uv = lerp(i.uv, i.affineUv.xy / i.affineUv.z, PsxAffine(_Affine));
                float2 dx = ddx(uv), dy = ddy(uv);
                if (_WorldUV > 0)
                {
                    // Texture tiles at a fixed size in the world whatever the object's scale: top faces use XZ,
                    // walls use the axis they face along (good for paving, lawns and retaining walls).
                    float3 p = lerp(i.world, i.affineWorld / i.affineUv.z, PsxAffine(_Affine)) / _WorldUV;
                    float3 px = ddx(p), py = ddy(p), an = abs(normalize(i.facing));
                    bool lying = an.y > 0.6, east = an.x > an.z;
                    uv = (lying ? p.xz : (east ? p.zy : p.xy)) + _MainTex_ST.zw;
                    dx = lying ? px.xz : (east ? px.zy : px.xy);
                    dy = lying ? py.xz : (east ? py.zy : py.xy);
                }
                fixed4 col;
                UNITY_BRANCH if (_Moves > 0.5) PSX_MOVING(col, _AnimTex, uv, dx, dy)
                else if (_Versions > 0.5) PSX_TILED(col, _MainTex, _TexB, _TexC, uv, dx, dy)
                else col = tex2Dgrad(_MainTex, uv, dx, dy);
                col *= _Color;
                if (_Cutoff > 0) clip(col.a - _Cutoff);
                // A model's painted lamps, gems and eyes shine on their own, whatever light falls on them.
                i.light = lerp(i.light, fixed3(1.25, 1.25, 1.25), _GlowAlpha * (1 - col.a));
                col.rgb = col.rgb * i.light + _EmissionColor.rgb;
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
