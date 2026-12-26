// The little pictures a spell's creature sheds: flames, embers, snow, notes, bolts of lightning... (WizardsVRCSceneBuilder.SpellStars.cs).
// The pictures are Textures/Hub/Sprites.png, sixteen by sixteen: red = how much of the particle's own colour, green = how white-hot,
// alpha = whether there's anything there. One drawing pass lays down light and paint alike: _Solid says how much of what's behind it goes.
// Built-in pipeline, VR-safe (single-pass instanced).
Shader "WizardsVRC/PSX Mote"
{
    Properties
    {
        _MainTex ("Sprites (red: its colour, green: white-hot, alpha: where it is)", 2D) = "white" {}
        _Tint ("Colour", Color) = (1, 1, 1, 1)
        _Solid ("Covers what's behind it (0 = only adds light)", Range(0,1)) = 0
        _Bright ("Brightness", Range(0,3)) = 1.15
        _ColorDepth ("Colour Levels per Channel (32 = PS1, 256 = off)", Float) = 32
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent+4" "IgnoreProjector"="True" "PreviewType"="Plane" }
        Pass
        {
            Blend One OneMinusSrcAlpha
            ZWrite Off
            Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "PSXCommon.cginc"

            sampler2D _MainTex;
            float4 _MainTex_ST;
            float _Solid, _Bright, _ColorDepth;
            fixed4 _Tint;

            struct appdata
            {
                float4 vertex : POSITION;
                fixed4 color : COLOR;
                float2 uv : TEXCOORD0;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct v2f
            {
                float4 pos : SV_POSITION;
                fixed4 color : COLOR;
                float2 uv : TEXCOORD0;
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
                o.pos = UnityObjectToClipPos(v.vertex);
                o.color = v.color * _Tint;
                // What comes right up to the lens thins out (or one spark would fill the picture).
                float near = length(UnityObjectToViewPos(v.vertex.xyz));
                o.color.a *= smoothstep(0.45, 1.7, near);
                o.uv = TRANSFORM_TEX(v.uv, _MainTex);
                o.screen = ComputeScreenPos(o.pos);
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                fixed4 t = tex2D(_MainTex, i.uv);
                float a = t.a * i.color.a;
                clip(a - 0.02);
                float3 hot = lerp(i.color.rgb, float3(1, 0.95, 0.72), 0.5);
                fixed4 col = fixed4(lerp(i.color.rgb * t.r, hot, t.g) * _Bright, 1);
                UNITY_APPLY_FOG_COLOR(i.fogCoord, col, lerp(fixed4(0, 0, 0, 1), unity_FogColor, _Solid));
                col.rgb = PsxDither(saturate(col.rgb), i.screen, _ColorDepth) * a;
                col.a = a * _Solid;
                return col;
            }
            ENDCG
        }
    }
}
