Shader "Mythos/Veil" {
 Properties { _Color("Tint", Color) = (1,1,1,1) }
 SubShader {
  Tags { "Queue"="Transparent" "RenderType"="Transparent" }
  Pass {
   Cull Off
   ZWrite Off
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   half4 _Color;
   float4 _ShotStart, _ShotDirection;
   float3 _ShotCorrection;
   struct V { float4 p:SV_POSITION; half4 tint:COLOR; };
   V vert(float4 p:POSITION,half4 col:COLOR,float3 n:NORMAL) {
    V o;
    float3 world=mul(unity_ObjectToWorld,p).xyz;
    float along=dot(world-_ShotStart.xyz,_ShotDirection.xyz);
    float flight=saturate((along-_ShotStart.w)*_ShotDirection.w);
    o.p=UnityWorldToClipPos(world+flight*_ShotCorrection);
    float facing=abs(dot(normalize(ObjSpaceViewDir(p)),normalize(n)));
    o.tint=half4(saturate(col.rgb*1.2+.09)*_Color.rgb,col.a*(.24+.42*(1-facing)));
    return o;
   }
   half4 frag(V i):SV_Target { return i.tint; }
   ENDCG
  }
 }
}
