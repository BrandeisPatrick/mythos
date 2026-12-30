Shader "Mythos/Impact" {
 Properties {
  _Color("Spark",Color)=(1,.58,.24,1)
  _Burst("Impact",Float)=0
 }
 SubShader {
  Tags { "Queue"="Transparent+3" "RenderType"="Transparent" }
  Pass {
   Cull Off
   ZTest LEqual
   ZWrite Off
   Blend SrcAlpha One
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   half4 _Color;
   half _Burst;
   struct Data { float4 position:SV_POSITION; half2 uv:TEXCOORD0; };
   Data vert(float4 pos:POSITION,float2 uv:TEXCOORD0) {
    Data o;
    o.position=UnityObjectToClipPos(pos);
    o.uv=uv*2-1;
    return o;
   }
   half4 frag(Data i):SV_Target {
    half t=_Burst;
    // Two broken crescents peel away across the direction of impact.
    half2 p=i.uv;
    half r=length(p);
    half width=.037+fwidth(p.x);
    half travel=1.-(1.-t)*(1.-t);
    half seamOffset=p.x+.69*abs(p.y*p.y)-.35*travel;
    half wing=saturate(1.-abs(p.y))*(.54+.46*smoothstep(0.,.16,abs(p.y)));
    half leading=1.-smoothstep(.01,width,abs(seamOffset));
    half trail=1.-smoothstep(.0,.032+width,abs(seamOffset+.21+t*.19));
    half light=1.-smoothstep(.0,.61-.26*t,r);
    half core=light*light*(1.-smoothstep(.04,.62,t));
    half alpha=core+.72*(leading+.4*trail)*wing*smoothstep(.03,.17,t);
    return half4(lerp(_Color.rgb,half3(1.,.95,.79),.35+.54*core),saturate(alpha)*(1.-t));
   }
   ENDCG
  }
 }
}
