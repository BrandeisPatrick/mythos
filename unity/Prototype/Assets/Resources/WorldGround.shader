// The ground of the open world: meadow, rock, sand, coloured by the land it belongs to, painted in broad tones with clear edges.
Shader "Mythos/WorldGround"
{
    Properties { _Grass("Layer of the meadow",Float)=0 _Rock("Layer of the rock",Float)=0 _Sand("Layer of the sand",Float)=0 }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry+10" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            #pragma target 3.5
            #include "World.cginc"
            UNITY_DECLARE_TEX2DARRAY(_Tiles); float _Grass, _Rock, _Sand, _Calm;
            struct I { float4 vertex:POSITION; float3 normal:NORMAL; float4 color:COLOR; };
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; float4 w:TEXCOORD2; SHADOW_COORDS(3) };
            V vert(I v) { V o; o.pos = UnityObjectToClipPos(v.vertex); o.wp = mul(unity_ObjectToWorld, v.vertex).xyz; o.n = v.normal; o.w = v.color; TRANSFER_SHADOW(o); return o; }
            float3 T(float2 uv, float l) { return LIN(UNITY_SAMPLE_TEX2DARRAY(_Tiles, float3(uv, l)).rgb); }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.wp); float2 p = i.wp.xz; float far = saturate(distance(i.wp, _WorldSpaceCameraPos) / 260);
                float a = tex2D(_NoiseTex, p * .0061).r * .62 + tex2D(_NoiseTex, p * .031).r * .38, b = tex2D(_NoiseTex, p * .017 + .37).r * .6 + tex2D(_NoiseTex, p * .11).r * .4; float4 w = i.w / max(.01, dot(i.w, 1));
                float3 g0 = float3(.235,.400,.250) * w.x + float3(.365,.325,.135) * w.y + float3(.085,.075,.125) * w.z + float3(.200,.420,.300) * w.w, g1 = float3(.360,.560,.330) * w.x + float3(.560,.480,.230) * w.y + float3(.135,.115,.185) * w.z + float3(.330,.600,.430) * w.w, g2 = float3(.150,.300,.215) * w.x + float3(.250,.255,.110) * w.y + float3(.050,.045,.085) * w.z + float3(.120,.310,.255) * w.w;
                float3 rk = float3(.50,.56,.52) * w.x + float3(.58,.45,.28) * w.y + float3(.16,.15,.22) * w.z + float3(.62,.70,.67) * w.w, sd = float3(.80,.72,.54) * w.x + float3(.80,.64,.40) * w.y + float3(.19,.165,.23) * w.z + float3(.88,.84,.70) * w.w;
                float e = .012 + far * .05; float3 c = lerp(g0, g1, smoothstep(.56 - e, .56 + e, a)); c = lerp(c, g2, smoothstep(.60 - e, .60 + e, b) * .85); float3 t = T(p / 3.1, _Grass); float tl = dot(t, .333); c *= lerp(1, .55 + 1.15 * tl, (1 - far) * .8);
                float st = 1 - n.y + (tex2D(_NoiseTex, p * .05 + i.wp.y * .07).r - .5) * .16; float3 q = abs(n); float3 r = q.x > q.z ? T(i.wp.zy / 7., _Rock) : T(i.wp.xy / 7., _Rock); float band = tex2D(_NoiseTex, float2(i.wp.y * .11 + p.x * .004, p.y * .004)).r; r = rk * (.62 + .55 * dot(r, .333)) * lerp(.94, 1.03, smoothstep(.44, .53, band)); c = lerp(c, lerp(r, c, .28), smoothstep(.29, .37, st));
                float s = i.wp.y + (b - .5) * 1.6; float3 sn = sd * (.72 + .4 * dot(T(p / 4., _Sand), .333)); c = lerp(c, sn, smoothstep(-1.55, -1.75, s) * smoothstep(.36, .30, st)); c *= lerp(1, .55, smoothstep(-3.55, -3.95, i.wp.y));
                float sh = SHADOW_ATTENUATION(i); float3 L = Around(n, 1) + _SunCol.rgb * sh * saturate(dot(n, _SunDir)) + Lamps(i.wp, n); c *= L; return float4(Air(c, i.wp), 1);
            }
            ENDCG
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_shadowcaster
            #include "UnityCG.cginc"
            struct V { V2F_SHADOW_CASTER; };
            V vert(appdata_base v) { V o; o.pos = UnityApplyLinearShadowBias(UnityObjectToClipPos(v.vertex.xyz)); return o; }
            float4 frag(V i) : SV_Target { return 0; }
            ENDCG
        }
    }
}
