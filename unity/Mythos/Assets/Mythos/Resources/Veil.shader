Shader "Mythos/Veil" {
 Properties {
  _Color("Tint", Color) = (1,1,1,1)
  [HideInInspector] _Transfer("From print", Vector)=(0,0,0,0)
  [HideInInspector] _Dissolve("Guard break",Vector)=(0,1,0,0)
 }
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
   half4 _Transfer;
   half4 _Dissolve;
   float4 _ShotStart, _ShotDirection;
   float4 _ShotCorrection;
   struct V { float4 p:SV_POSITION; half4 tint:COLOR; };
   V vert(float4 p:POSITION,half4 col:COLOR,float3 n:NORMAL) {
    V o;
    float3 world=mul(unity_ObjectToWorld,p).xyz;
    float along=dot(world-_ShotStart.xyz,_ShotDirection.xyz);
    float flight=saturate((along-_ShotStart.w)*_ShotDirection.w);
    float3 move=flight*_ShotCorrection.xyz;
    if(_ShotCorrection.w>0.)
     move.y*=smoothstep(.3,.8,(world.y-_ShotStart.y)*_ShotCorrection.w);
    o.p=UnityWorldToClipPos(world+move);
    float facing=abs(dot(normalize(ObjSpaceViewDir(p)),normalize(n)));
    o.tint=half4(saturate(col.rgb*1.2+.09)*_Color.rgb,col.a*(.24+.42*(1-facing)));
    return o;
   }
   half4 frag(V i):SV_Target {
    half4 shade=i.tint;
    shade.a*=lerp(1.,smoothstep(.13,.95,_Transfer.x),_Transfer.w);
    shade.a*=1.-saturate(_Dissolve.z);
    half beam=saturate(_ShotDirection.w*20.)*smoothstep(.05,.38,shade.a);
    shade.rgb+=beam*.29;
    shade.a=min(.96,shade.a*(1.+beam*.48));
    return shade;
   }
   ENDCG
  }
 }
}
