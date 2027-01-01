// People: three flat colours and an ink line, never a gradient. Between two frames of a movement the corners travel.
Shader "Mythos/Figure"
{
    Properties { _Pal("Palette",2D)="white"{} _PalN("Colours",Float)=1 _Ink("Ink",Vector)=(0,0,0,1) _Tint("Light of the place",Vector)=(1,1,1,1) _Key("Light from",Vector)=(.3,.7,-.5,0) _Cut("Steps",Vector)=(-.25,.28,0,0) _Mix("Between frames",Float)=0 _Breath("Breath",Vector)=(0,0,0,0) _InkK("Ink width",Float)=1 _Fade("Dissolve",Float)=0 }
    CGINCLUDE
    #include "Common.cginc"
    sampler2D _Pal; float _PalN, _Mix, _InkK, _Fade; float4 _Ink, _Tint, _Key, _Cut, _Breath; float4 _RimCol;
    struct I { float4 vertex:POSITION; float4 normal:NORMAL; float4 color:COLOR; float4 s0:TEXCOORD0; float4 p1:TEXCOORD1; float4 n1:TEXCOORD2; float4 s1:TEXCOORD3; };
    float3 Place(I v)
    {
        float3 w = mul(unity_ObjectToWorld, float4(lerp(v.vertex.xyz, v.p1.xyz, _Mix), 1)).xyz; float h = w.y - unity_ObjectToWorld._m13; float b = sin(_Clock * _Breath.y + _Breath.z);
        w.xz += _Breath.x * smoothstep(.7, 1.7, h) * float2(b, .4 * sin(_Clock * _Breath.y * .7 + _Breath.z * 2)); w.y += _Breath.x * .35 * smoothstep(.9, 1.4, h) * b;
        float s = v.color.b; if (s > .002) { float g = .65 + .35 * sin(_Clock * .6) * sin(_Clock * .23 + 1), a = _Clock * 2.1 - h * 3.4 + w.x * 1.7; w += s * s * g * float3(.13 * sin(a) + .05, .03 * sin(a * 1.7 + 1), .11 * sin(a * .8 + 1.9) + .04); } // robes and feathers of somebody who stands still move in the wind
        return w;
    }
    float3 Turn(float3 n) { n = mul((float3x3)unity_ObjectToWorld, n); return n / max(1e-5, length(n)); }
    ENDCG
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry+10" }
        Pass
        {
            Tags { "LightMode"="ForwardBase" } Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; float3 n:TEXCOORD1; nointerpolation float c:TEXCOORD2; SHADOW_COORDS(3) };
            V vert(I v) { V o; o.wp = Place(v); o.pos = UnityWorldToClipPos(o.wp); o.n = Turn(lerp(v.normal.xyz, v.n1.xyz, _Mix)); o.c = (floor(v.color.r * 255 + .5) + .5) / _PalN; TRANSFER_SHADOW(o); return o; }
            float4 frag(V i) : SV_Target
            {
                float3 n = normalize(i.n), v = normalize(_WorldSpaceCameraPos - i.wp); if (dot(n, v) < 0) n = -n;
                float4 sp = tex2Dlod(_Pal, float4(i.c, .875, 0, 0)); float l = dot(n, _Key.xyz); l -= (1 - lerp(1, SHADOW_ATTENUATION(i), _Key.w)) * .7;
                float w = max(.006, fwidth(l) * .7); float3 c = lerp(tex2Dlod(_Pal, float4(i.c, .125, 0, 0)).rgb, tex2Dlod(_Pal, float4(i.c, .375, 0, 0)).rgb, smoothstep(_Cut.x - w, _Cut.x + w, l)); c = lerp(c, tex2Dlod(_Pal, float4(i.c, .625, 0, 0)).rgb, smoothstep(_Cut.y - w, _Cut.y + w, l));
                if (sp.a > .6) { float h = dot(n, normalize(v + _Key.xyz)); float hw = max(.004, fwidth(h)); c = lerp(c, sp.rgb, smoothstep(.955 - hw, .955 + hw, h)); }
                if (sp.a > .2) { c *= _Tint.rgb; float e = 1 - abs(dot(n, v)), ew = max(.01, fwidth(e)); c += _RimCol.rgb * (.35 + .65 * tex2Dlod(_Pal, float4(i.c, .625, 0, 0)).rgb) * smoothstep(_RimCol.w - ew, _RimCol.w + ew, e) * smoothstep(-.25, .25, n.y + .35 * n.x); } // an edge of lamp light; what shines by itself keeps its light
                return float4(Air(c, i.wp), 1);
            }
            ENDCG
        }
        Pass
        {
            Cull Front
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct V { float4 pos:SV_POSITION; float3 wp:TEXCOORD0; };
            V vert(I v)
            {
                V o; o.wp = Place(v); float d = distance(o.wp, _WorldSpaceCameraPos);
                o.wp += Turn(lerp(v.s0.xyz, v.s1.xyz, _Mix)) * (v.color.g * .03 * _InkK * clamp(d / 5, .55, 2.2)); o.pos = UnityWorldToClipPos(o.wp); if (v.color.g < .002) o.pos = float4(2,2,2,1); return o;
            }
            float4 frag(V i) : SV_Target { return float4(Air(_Ink.rgb, i.wp), 1); }
            ENDCG
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" } Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_shadowcaster
            struct V { V2F_SHADOW_CASTER; };
            V vert(I v) { V o; v.vertex = mul(unity_WorldToObject, float4(Place(v),1)); TRANSFER_SHADOW_CASTER(o) return o; }
            float4 frag(V i) : SV_Target { SHADOW_CASTER_FRAGMENT(i) }
            ENDCG
        }
    }
}
