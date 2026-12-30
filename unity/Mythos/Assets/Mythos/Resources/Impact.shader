Shader "Mythos/Impact" {
 Properties {
  _Color("Spark",Color)=(1,.58,.24,1)
  _Burst("Impact",Float)=0
 }
 SubShader {
  Tags { "Queue"="Transparent+1" "RenderType"="Transparent" }
  Pass {
   Cull Off
   ZTest Always
   ZWrite Off
   Blend SrcAlpha One
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   half4 _Color;
   half _Burst;
   struct Data { float4 position:SV_POSITION; float2 uv:TEXCOORD0; };
   Data vert(float4 pos:POSITION,float2 uv:TEXCOORD0) {
    Data o;
    o.position=UnityObjectToClipPos(pos);
    o.uv=uv*2-1;
    return o;
   }
   half4 frag(Data i):SV_Target {
    half r=length(i.uv);
    half c=saturate(1-r);
    half flare=saturate(1-abs(i.uv.y)*17)*c+saturate(1-abs(i.uv.x)*21)*c;
    half wave=1-smoothstep(.0,.047,abs(r-.18-_Burst*.61));
    half alpha=c*c*1.38+flare+.85*wave;
    return half4(_Color.rgb+.68*pow(c,5),min(.86,alpha)*(1-_Burst));
   }
   ENDCG
  }
 }
}
