Shader "Mythos/Landing" {
 Properties {
  _Progress("Time",Float)=0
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
   half _Progress;
   struct V { float4 position:SV_POSITION; float2 uv:TEXCOORD0; };
   V vert(float4 p:POSITION,float2 uv:TEXCOORD0) {
    V o;
    o.position=UnityObjectToClipPos(p);
    o.uv=uv*2-1;
    return o;
   }
   half4 frag(V i):SV_Target {
    half t=_Progress;
    // Under the card, a broad penumbra tightens and meets the edge of the stock.
    half drop=smoothstep(0.,.42,t);
    half2 q=abs(i.uv-half2(.083,.054)*(1.-.89*drop))-half2(.525,.779);
    half edge=length(max(q,0.))+min(max(q.x,q.y),0.)-.032;
    half shade=1.-smoothstep(-.12,lerp(.18,.042,drop),edge);
    half outwards=.043+.19*smoothstep(.39,1.,t);
    half rim=(1.-smoothstep(.003,.029,abs(edge-outwards)))*smoothstep(.34,.49,t);
    half corners=smoothstep(-.13,-.02,min(q.x,q.y));
    half light=rim*corners;
    half fade=smoothstep(0.,.16,t)*(1.-smoothstep(.52,1.,t));
    return half4(lerp(half3(.065,.046,.053),half3(.99,.79,.40),light),
      (.32*shade+.72*light)*fade);
   }
   ENDCG
  }
 }
}
