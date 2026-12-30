Shader "Mythos/CardStock" {
 Properties {
  _MainTex("Picture",2D)="white" {}
  _Frame("Rim",2D)="black" {}
  _Mask("Silhouette",2D)="white" {}
  _Tint("Tint",Color)=(1,1,1,1)
  _Printed("Face",Float)=1
  _World("Projected card",Float)=0
 }
 SubShader {
  Tags { "Queue"="Overlay" "RenderType"="Transparent" }
  Pass {
   ZWrite Off
   ZTest Always
   Cull Off
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   sampler2D _MainTex,_Mask,_Frame;
   half4 _Tint;
   half _Printed,_World;
   float4x4 _Project;
   struct Output { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; };
   Output vert(float4 p:POSITION,float2 uv:TEXCOORD0) {
    Output o;
    o.pos=UnityObjectToClipPos(p);
    if(_World>.5) o.pos=mul(_Project,float4(uv-.5,0,1));
    o.uv=uv;
    return o;
   }
   half4 frag(Output i):SV_Target {
    if(_Printed<.5) return tex2D(_MainTex,i.uv)*_Tint;
    // The cutout was painted against a 2.7-unit inset on a 100 x 145.8 face.
    float2 sampleUV=saturate((i.uv-.5)*float2(1.05708,1.03852)+.5);
    half4 art=tex2D(_MainTex,sampleUV);
    half4 frame=tex2D(_Frame,i.uv);
    return half4(lerp(art.rgb,frame.rgb,frame.a),tex2D(_Mask,i.uv).a)*_Tint;
   }
   ENDCG
  }
 }
}
