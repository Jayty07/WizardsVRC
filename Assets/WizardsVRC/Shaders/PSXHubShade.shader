// The soft dark a thing stands in: a small picture of it for every kind of prop (Tools/blender/psxkit/rig.py: shade_of),
// laid on whatever floor is under it. It's what makes a chair stand on a floor instead of hovering over it.
Shader "WizardsVRC/PSX Hub Shade"
{
    Properties
    {
        [NoScaleOffset] _MainTex ("Every prop's shade", 2D) = "black" {}
        _Shade ("Its colour", Color) = (0.055, 0.02, 0.10, 1)
        _Strength ("How dark", Range(0,1)) = 0.8
    }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Geometry+460" "IgnoreProjector"="True" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Offset -2, -2
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma target 3.0
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "UnityCG.cginc"
            #include "PSXCommon.cginc"
            sampler2D _MainTex;
            fixed4 _Shade;
            float _Strength;

            struct appdata { float4 vertex : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct v2f { float4 pos : SV_POSITION; float3 uv : TEXCOORD0; float4 screen : TEXCOORD1; UNITY_FOG_COORDS(2) UNITY_VERTEX_OUTPUT_STEREO };

            v2f vert (appdata v)
            {
                v2f o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_INITIALIZE_OUTPUT(v2f, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = float3(v.uv, v.color.a);
                o.screen = ComputeScreenPos(o.pos);
                UNITY_TRANSFER_FOG(o, o.pos);
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float a = tex2D(_MainTex, i.uv.xy).r * i.uv.z * _Strength;
                a = floor(a * 15.0 + 0.5 + PsxBayerAt(i.screen)) / 15.0;        // (a handful of steps, dithered)
                clip(a - 0.01);
                fixed4 col = _Shade;
                UNITY_APPLY_FOG(i.fogCoord, col);
                return fixed4(col.rgb, a);
            }
            ENDCG
        }
    }
}
