Shader "Mythos/Enamel" {
 Properties {
  _MainTex("Paint", 2D) = "white" {}
  _Slope("Painted normals", 2D) = "bump" {}
  _Color("Color", Color) = (1,1,1,1)
  _Surface("Surface",Float) = 1
  _Relief("Depth", Range(0,1)) = 0
  [HideInInspector] _Finish("Base material",Float)=0
  [HideInInspector] _PaintScale("Painted surface",Float)=0
  [HideInInspector] _Transfer("From print",Vector)=(0,0,0,0)
  [HideInInspector] _Departing("Travel fade",Float)=0
  [HideInInspector] _Dissolve("Return to ink",Vector)=(0,1,0,0)
 }
 SubShader {
  Tags { "RenderType"="Opaque" }
  UsePass "Mythos/Painted/SHADOW"
  Pass {
   Name "EDGE"
   Cull Front
   Offset 1,1
   CGPROGRAM
   #pragma vertex border
   #pragma fragment trace
   #include "UnityCG.cginc"
   half _Departing;
   half4 _Dissolve, _Transfer;
   struct V {float4 position:SV_POSITION; half shade:COLOR;};
   V border(float4 vertex:POSITION,float3 normal:NORMAL) {
    V o;
    float3 view=UnityObjectToViewPos(vertex);
    float4 p=UnityViewToClipPos(view);
    float3 n=mul((float3x3)UNITY_MATRIX_V,UnityObjectToWorldNormal(normal));
    float length2=max(dot(n.xy,n.xy),.00001);
    o.shade=saturate(dot(n,half3(-.48,.66,.717)));
    // A finer lit edge in portraits, a stronger silhouette at table distance.
    float farRow=smoothstep(19.,32.,-view.z);
    float ink=lerp(.9,1.16,farRow)*clamp(_ScreenParams.y/720.,.76,1.75);
    ink*=.95-.23*o.shade;
    float reveal=lerp(1.,smoothstep(.59,.91,_Transfer.x),_Transfer.w);
    ink*=reveal;
    // Sink the stroke behind adjacent armor plates, teeth and other small faces.
    float4 behind=UnityViewToClipPos(view-float3(0.,0.,.076));
    p.z=behind.z*p.w/behind.w;
    p.xy+=n.xy*rsqrt(length2)*p.w*ink*2./_ScreenParams.xy;
    // Hide the whole pass together. Stroke width varies by vertex and
    // clipping one corner before its neighbours draws a long black triangle.
    if(_Dissolve.x>.001 || _Departing>.001 || reveal<.03) p=float4(0.,-2.,0.,1.);
    o.position=p;
    return o;
   }
   half4 trace(V i):SV_Target {
    return half4(lerp(half3(.049,.034,.087),half3(.147,.133,.18),i.shade),1.);
   }
   ENDCG
  }
  UsePass "Mythos/Painted/COLOUR"
 }
 Fallback "Mythos/Painted"
}
