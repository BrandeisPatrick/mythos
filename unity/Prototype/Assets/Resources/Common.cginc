// Shared by everything that stands in a land. Values are linear; the baked light is stored as sqrt(light/4).
#ifndef MYTHOS_COMMON
#define MYTHOS_COMMON
#include "UnityCG.cginc"
#include "AutoLight.cginc"
// The project draws in gamma, like the game whose board stands in these lands. Light is reckoned in linear numbers all the same: pictures are turned when they are read, the finish turns the result back.
#ifdef UNITY_COLORSPACE_GAMMA
#define LIN(c) GammaToLinearSpace(c)
#else
#define LIN(c) (c)
#endif
float4 _SunCol;        // colour times strength over pi
float3 _SunDir;        // towards the sun
float4 _FarCol;        // the colour of the air, a = most it may cover
float4 _FarRange;      // start, end, density, height where it thins out
samplerCUBE _EnvCube; float _EnvK; sampler2D _NoiseTex; float _Clock;
float _Open; float4 _WA, _WB, _WC;      // 1 in the open world; its sky: at the horizon, between (a = where), above
float3 SkyCol(float3 d) { float t = saturate((max(0, d.y) + .15) / .9); return t < _WB.a ? lerp(_WA.rgb, _WB.rgb, t / max(.001, _WB.a)) : lerp(_WB.rgb, _WC.rgb, (t - _WB.a) / max(.001, 1 - _WB.a)); }
float3 Env(float3 d, float lod) { return _Open > .5 ? SkyCol(d) * lerp(1, .8, lod / 7) * smoothstep(-.9, .15, d.y) : texCUBElod(_EnvCube, float4(d, lod)).rgb * _EnvK; }   // what a surface mirrors
float3 Air(float3 c, float3 wp)
{
    float d = distance(wp, _WorldSpaceCameraPos) / (1 + max(0, _WorldSpaceCameraPos.y - 60) * .010);   // from high up one sees further
    float f = saturate((d - _FarRange.x) / max(.01, _FarRange.y - _FarRange.x)) * _FarCol.a;
    f = max(f, (1 - exp(-d * _FarRange.z)) * _FarCol.a);
    return lerp(c, _FarCol.rgb, f);
}
float3 Turned(float3 n)   // the axes of the object without its size
{
    float3x3 m = (float3x3)unity_ObjectToWorld; return normalize(normalize(float3(m._m00,m._m10,m._m20)) * n.x + normalize(float3(m._m01,m._m11,m._m21)) * n.y + normalize(float3(m._m02,m._m12,m._m22)) * n.z);
}
float _BakedK, _BakedE; float4 _FillCol; float3 Baked(float3 c) { return pow(max(c, .004), _BakedE) * 4 * _BakedK + _FillCol.rgb; } // 2 is the light as baked, less lifts the dark corners
#endif
