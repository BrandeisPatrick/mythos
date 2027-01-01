// The sky as it was painted, or three colours from the horizon up.
Shader "Mythos/Sky"
{
    Properties { _MainTex("Painted sky",2D)="black"{} _Pic("Use the picture",Float)=0 _Turn("Turn",Float)=0 _A("Low",Vector)=(0,0,0,0) _B("Middle",Vector)=(0,0,0,.3) _C("High",Vector)=(0,0,0,1) _K("Strength",Float)=1 }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" } Cull Off ZWrite Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Common.cginc"
            sampler2D _MainTex; float _Pic, _Turn, _K; float4 _A, _B, _C;
            struct V { float4 pos:SV_POSITION; float3 d:TEXCOORD0; };
            V vert(appdata_base v) { V o; o.pos = UnityObjectToClipPos(v.vertex); o.d = v.vertex.xyz; return o; }
            float4 frag(V i) : SV_Target
            {
                float3 d = normalize(i.d).xzy;
                if (_Pic > .5) { float s = sin(_Turn), c = cos(_Turn); d.xy = float2(d.x * c - d.y * s, d.x * s + d.y * c); float u = -atan2(d.y, d.x) / 6.28318 + .5, w = atan2(d.z, length(d.xy)) / 3.14159 + .5; return float4(LIN(tex2Dlod(_MainTex, float4(u, w, 0, 0)).rgb) * _K, 1); }
                float t = saturate((d.z + .15) / .9); float3 k = t < _B.a ? lerp(_A.rgb, _B.rgb, t / max(.001, _B.a)) : lerp(_B.rgb, _C.rgb, (t - _B.a) / max(.001, 1 - _B.a)); return float4(k * _K, 1);
            }
            ENDCG
        }
    }
}
