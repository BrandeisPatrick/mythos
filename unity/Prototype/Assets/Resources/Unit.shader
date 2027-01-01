Shader "Mythos/Unit"
{
    Properties
    {
        _MainTex ("Painting", 2D) = "white" {}
        _Col ("Linear colour", Vector) = (1,1,1,1)
        _Tint ("Light of the place", Vector) = (1,1,1,1)
        _Key ("Light from", Vector) = (.3,.7,-.5,0)
        _Deep ("Deep shadow", Vector) = (.2,.15,.3,0)
        _Mid ("Middle shadow", Vector) = (.6,.52,.68,0)
        _Flash ("Highlight and roughness", Vector) = (0,0,0,.3)
        _SpecCut ("Highlight threshold", Float) = .5
        _Edge ("Rim and strength", Vector) = (0,0,0,0)
        _EdgeDir ("Rim direction and threshold", Vector) = (1,0,0,.3)
        _Sat ("Saturation", Float) = 1
        _Val ("Value", Float) = 1
        _Glow ("Self lit", Float) = 0
        _Clip ("Alpha cutout", Float) = 0
        _Mix ("Between frames", Range(0,1)) = 0
        _Ink ("Ink", Vector) = (.003,.002,.005,1)
        _InkK ("Ink scale", Float) = 1
        _Dissolve ("Dissolve", Range(0,1)) = 0
        [HDR] _DisCol ("Dissolve edge", Color) = (4,1.8,.4,1)
        _Box ("Base and inverse height", Vector) = (0,1,0,0)
    }
    CGINCLUDE
    #include "Common.cginc"
    sampler2D _MainTex;
    float4 _Col, _Tint, _Key, _Deep, _Mid, _Flash, _Edge, _EdgeDir, _Ink, _DisCol, _Box;
    float _SpecCut, _Sat, _Val, _Glow, _Clip, _Mix, _InkK, _Dissolve;
    struct InputUnit
    {
        float4 vertex : POSITION;
        float3 normal : NORMAL;
        float4 color : COLOR;
        float2 uv : TEXCOORD0;
        float3 p1 : TEXCOORD1;
        float3 n1 : TEXCOORD2;
        float3 s0 : TEXCOORD3;
        float3 s1 : TEXCOORD4;
    };
    float3 Place(InputUnit v) { return lerp(v.vertex.xyz, v.p1, _Mix); }
    float3 SafeUnit(float3 n) { return n * rsqrt(max(1e-10, dot(n,n))); }
    float3 Turn(float3 n) { return SafeUnit(mul(n, (float3x3)unity_WorldToObject)); }
    float Grain(float3 p, float alpha)
    {
        clip(alpha - .5 * _Clip);
        // The three passes test the same unexpanded object-space cell.
        float3 cell = floor(p / .03);
        float3 r = frac(cell * float3(.1031,.1030,.0973));
        r += dot(r, r.yzx + 33.33);
        float hash = frac((r.x + r.y) * r.z);
        float h = saturate(((cell.y + .5) * .03 - _Box.x) * _Box.y);
        float d = .06 + h * .76 + hash * .16 - _Dissolve;
        clip(d);
        return 1 - smoothstep(.012, .043, d);
    }
    float Band(float x, float threshold, float width)
    {
        float w = max(.5 * width, .7 * fwidth(x));
        return smoothstep(threshold + .5 * width - w, threshold + .5 * width + w, x);
    }
    ENDCG
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry+10" "DisableBatching"="True" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            Cull Off
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            struct V
            {
                float4 pos : SV_POSITION;
                float3 wp : TEXCOORD0;
                float3 n : TEXCOORD1;
                float2 uv : TEXCOORD2;
                float3 p : TEXCOORD3;
                SHADOW_COORDS(4)
            };
            V vert(InputUnit v)
            {
                V o;
                o.p = Place(v);
                v.vertex = float4(o.p, 1);
                o.wp = mul(unity_ObjectToWorld, v.vertex).xyz;
                o.pos = UnityWorldToClipPos(o.wp);
                o.uv = v.uv;
                o.n = Turn(lerp(v.normal, v.n1, _Mix));
                TRANSFER_SHADOW(o);
                return o;
            }
            float4 frag(V i) : SV_Target
            {
                float4 paint = tex2D(_MainTex, i.uv); paint.rgb = LIN(paint.rgb);
                float3 baseCol = paint.rgb * _Col.rgb;
                float3 n = SafeUnit(i.n);
                float3 eye = SafeUnit(_WorldSpaceCameraPos - i.wp);
                if (dot(n, eye) < 0) n = -n;
                float shadow = lerp(1, SHADOW_ATTENUATION(i), _Key.w);
                float l = dot(n, _Key.xyz) - (1 - shadow) * .7;
                float3 tint = lerp(_Deep.rgb, _Mid.rgb, Band(l, .06, .03));
                tint = lerp(tint, float3(1,1,1), Band(l, .36, .03));
                float value = max(max(baseCol.r, baseCol.g), baseCol.b);
                float3 c = max(0, lerp(value.xxx, baseCol, _Sat)) * (_Val * 1.12) * tint;
                float nh = saturate(dot(n, SafeUnit(eye + _Key.xyz)));
                float gloss = pow(nh, max(2, 2 / max(.01, _Flash.w * _Flash.w) - 2));
                float spec = Band(gloss * shadow, _SpecCut, .08);
                c += (1 - saturate(c)) * _Flash.rgb * spec;
                float facing = 1 - pow(saturate(dot(n, eye)), .6);
                float rim = Band(facing * dot(n, SafeUnit(_EdgeDir.xyz)), _EdgeDir.w, .05);
                c += (1 - saturate(c)) * _Edge.rgb * (_Edge.w * rim);
                c = lerp(c * _Tint.rgb, baseCol * 1.25, _Glow);
                float burn = Grain(i.p, paint.a);
                c = lerp(c, _DisCol.rgb * (1 + .12 * sin(_Clock * 9)), burn);
                return float4(Air(c, i.wp), 1);
            }
            ENDCG
        }
        Pass
        {
            Cull Front
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 p:TEXCOORD1; float2 uv:TEXCOORD2; };
            V vert(InputUnit v)
            {
                V o;
                o.p = Place(v);
                o.uv = v.uv;
                o.wp = mul(unity_ObjectToWorld, float4(o.p,1)).xyz;
                float d = distance(o.wp, _WorldSpaceCameraPos);
                float width = v.color.g * .03 * _InkK * clamp(d / 5, .55, 2.2);
                o.wp += Turn(lerp(v.s0, v.s1, _Mix)) * width;
                o.pos = UnityWorldToClipPos(o.wp);
                if (width <= 0) o.pos = float4(2,2,2,1);
                return o;
            }
            float4 frag(V i) : SV_Target
            {
                float burn = Grain(i.p, tex2D(_MainTex, i.uv).a);
                return float4(Air(lerp(_Ink.rgb, _DisCol.rgb, burn), i.wp), 1);
            }
            ENDCG
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" }
            Cull Off
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_shadowcaster
            struct V { V2F_SHADOW_CASTER; float3 p:TEXCOORD1; float2 uv:TEXCOORD2; };
            V vert(InputUnit v)
            {
                V o;
                o.p = Place(v);
                o.uv = v.uv;
                v.vertex = float4(o.p,1);
                v.normal = SafeUnit(lerp(v.normal, v.n1, _Mix));
                TRANSFER_SHADOW_CASTER_NORMALOFFSET(o)
                return o;
            }
            float4 frag(V i) : SV_Target
            {
                Grain(i.p, tex2D(_MainTex, i.uv).a);
                SHADOW_CASTER_FRAGMENT(i)
            }
            ENDCG
        }
    }
}
