// The open world: one table of materials for each land, one stack of pictures, all light live. Shared by its surfaces, glass, signs, ground and sky.
#ifndef MYTHOS_WORLD
#define MYTHOS_WORLD
#include "Common.cginc"
float4 _WBounce;           // light that comes back from the ground, a = strength of the sky's light
float4 _WLamp;             // colour of all lamps, a = how dark it is (0 day, 1 night)
sampler2D _LampTex; float4 _LampBox;   // light of the street lamps seen from above; where the map lies: x, z, 1/width, 1/depth
float3 Around(float3 n, float ao) { float u = n.y * .5 + .5; float3 s = lerp(_WA.rgb, _WC.rgb, .25 + .5 * u) * _WBounce.a; return lerp(_WBounce.rgb, s, smoothstep(0, 1, u)) * ao; }
float3 Lamps(float3 wp, float3 n)
{
    float2 uv = (wp.xz - _LampBox.xy) * _LampBox.zw; float4 t = tex2Dlod(_LampTex, float4(uv, 0, 0)); if (_WLamp.a < .01) return 0;
    float e = _LampBox.z * 1.5; float2 g = float2(dot(tex2Dlod(_LampTex, float4(uv + float2(e, 0), 0, 0)).rgb - tex2Dlod(_LampTex, float4(uv - float2(e, 0), 0, 0)).rgb, 1), dot(tex2Dlod(_LampTex, float4(uv + float2(0, _LampBox.w * 1.5), 0, 0)).rgb - tex2Dlod(_LampTex, float4(uv - float2(0, _LampBox.w * 1.5), 0, 0)).rgb, 1));
    float3 d = normalize(float3(g.x, .35 + .1 * dot(t.rgb, 1), g.y) + 1e-4); float h = max(0, wp.y - t.a * 128); return t.rgb * t.rgb * _WLamp.rgb * (.30 + .85 * saturate(dot(n, d) * .7 + .3)) * exp(-h * .16);
}
#endif
