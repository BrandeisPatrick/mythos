// Clear glass, tubes and ribbons of water or light: the rim is seen, the middle is not.
Shader "Mythos/Glass"
{
    Properties { _Col("Colour",Vector)=(1,1,1,1) _In("Seen in the middle",Float)=.05 _Rim("Seen at the rim",Float)=.62 _Flow("Streaks that run along",Float)=0 }
    SubShader
    {
        Tags { "RenderType"="Transparent" "Queue"="Transparent-150" }
        Pass
        {
            Blend SrcAlpha OneMinusSrcAlpha ZWrite Off Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Common.cginc"
            float4 _Col; float _In, _Rim, _Flow;
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float2 uv:TEXCOORD2; };
            V vert(appdata_base v) { V o; o.pos = UnityObjectToClipPos(v.vertex.xyz); o.wp = mul(unity_ObjectToWorld, float4(v.vertex.xyz,1)).xyz; o.n = Turned(v.normal); o.uv = v.texcoord.xy; return o; }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.wp); float f = 1 - pow(abs(dot(n, v)), .55); float a = lerp(_In, _Rim, f);
                float3 r = texCUBElod(_EnvCube, float4(reflect(-v, dot(n, v) < 0 ? -n : n), 2)).rgb * _EnvK; float s = saturate((tex2D(_NoiseTex, float2(i.uv.x * .25 + i.wp.y * .02, i.uv.y * .05 - _Clock * .11)).r - .42) * 5);
                float3 c = _Col.rgb * (.92 + .28 * s * _Flow) + r * f * .25; a = saturate(a * (1 + (s - .4) * .55 * _Flow));
                return float4(Air(c, i.wp), a);
            }
            ENDCG
        }
    }
}
