Shader "Mythos/DirectGuard" {
 Properties {
  _MainTex("Crest",2D)="white" {}
  _Color("Enamel",Color)=(1.,.48,.23,1.)
  _Burst("Impact age",Float)=0
 }
 SubShader {
  Tags { "Queue"="Transparent-4" "RenderType"="Transparent" }
  Pass {
   ZWrite Off
   Cull Off
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   sampler2D _MainTex;
   half4 _Color;
   half _Burst;
   struct V { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; };
   V vert(float4 p:POSITION,float2 uv:TEXCOORD0) {
    V o;
    o.pos=UnityObjectToClipPos(p);
    o.uv=uv;
    return o;
   }
   half4 frag(V i):SV_Target {
    half2 p=i.uv*2.-1.;
    half r=length(p);
    half4 seal=tex2D(_MainTex,saturate(p*.62+.5));
    half edge=1.-smoothstep(.006,.048,abs(r-.83));
    half halo=1.-smoothstep(.0,.16,abs(r-.83));
    half3 c=lerp(_Color.rgb*.42,seal.rgb,seal.a)+half3(.89,.71,.43)*edge+halo*.14;
    half a=.54*(1.-smoothstep(.70,.84,r))+.36*seal.a+.9*edge+.3*halo;
    return half4(c,saturate(a)*(1.-_Burst));
   }
   ENDCG
  }
 }
}
