Shader "Mythos/Formation" {
 Properties {
  _MainTex("Print",2D)="white" {}
  _Frame("Frame",2D)="black" {}
  _Mask("Card silhouette",2D)="white" {}
  _PrintUV("Art scale and offset", Vector)=(1,1,0,0)
  _Framed("Visible face",Float)=0
  _Color("Tint",Color)=(1,1,1,1)
  _Impression("Seat and lift", Vector)=(0,0,0,0)
 }
 SubShader {
  Tags { "Queue"="Geometry+4" "RenderType"="Transparent" }
  Pass {
   ZWrite Off
   Cull Off
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma target 3.0
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   sampler2D _MainTex,_Frame,_Mask;
   float4 _PrintUV;
   half4 _Color,_Impression;
   half _Framed;
   struct V { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; };
   V vert(float4 p:POSITION,float2 uv:TEXCOORD0)
   {
    V o;
    // Space for the penumbra without changing the apparent size of the face.
    const float2 margin=float2(1.20,1.1372);
    p.xy*=margin;
    o.pos=UnityObjectToClipPos(p);
    o.uv=(uv-.5)*margin+.5;
    return o;
   }
   float border(float2 xy)
   {
    float2 q=abs(xy)-float2(.468,.697);
    return length(max(q,0.))+min(max(q.x,q.y),0.)-.032;
   }
   half4 frag(V v):SV_Target
   {
    float t=_Impression.x, lift=_Impression.y;
    float2 uv=v.uv;
    float2 xy=(uv-.5)*float2(1,1.458);
    float d=border(xy);
    float aa=max(.004,.75*fwidth(d));
    float2 paperUV=uv*_PrintUV.xy+_PrintUV.zw;
    half4 art=tex2D(_MainTex,saturate(lerp(uv,paperUV,_Framed)))*_Color;
    half mask=lerp(1.,tex2D(_Mask,saturate(uv)).a,_Framed);
    half4 stock=tex2D(_Frame,saturate(uv));
    half3 ink=lerp(art.rgb,stock.rgb,_Framed*stock.a);
    float edge=1.-smoothstep(-aa,aa,d);
    float coverage=mask*edge*smoothstep(.19,.5,art.a);
    float contact=smoothstep(-.23,0.,t);
    float offset=lerp(.046,.009,contact);
    float shade=1.-smoothstep(-.004,lerp(.074,.030,contact),border(xy-float2(offset,.45*offset)));

    // Travel from the centre of the near edge around the two long sides.
    float along=(abs(xy.x)+max(0.,xy.y+.729)+saturate((xy.y-.66)*14.)*(1.-2.*abs(xy.x)))/2.458;
    float drawn=smoothstep(-.05,.04,smoothstep(-.23,.08,t)-along);
    float inside=tex2D(_Mask,saturate(.5+(uv-.5)*1.043)).a;
    float rim=lerp(1.-smoothstep(.002,.012+aa,abs(d)),mask*saturate(1.-inside+1.-smoothstep(.002,.012+aa,abs(d))),_Framed);
    float trace=drawn*(1.-smoothstep(.045,.19,t))*smoothstep(-.23,-.16,t);
    // Match the moving face as it seats, then let the last edge of the ink fill in.
    float physical=.88*smoothstep(-.016,0.,t)+.12*smoothstep(-.01,.085,t);
    if(_Impression.z>.5) {
     // A token has no incoming card to cover this surface. Let the pigment
     // follow the pen stroke up the stock before the figure leaves the ink.
     float sweep=(uv.y-.5)*.11+abs(uv.x-.5)*.045;
     physical=smoothstep(-.221,.056,t-sweep);
    }

    ink=lerp(ink,half3(.82,.83,.86),.26*(1.-physical));
    // A single raking reflection crosses the varnish as the print is pressed flat.
    float seamOffset=abs(xy.y+.39*xy.x+1.02-2.1*smoothstep(-.024,.233,t));
    float glint=1.-smoothstep(.025,.23,seamOffset);
    ink+=half3(.27,.22,.13)*glint*(.58+stock.a)*physical;
    float image=coverage*physical*(1.-lift);
    float light=rim*(trace*.74+sin(lift*3.14159)*.63);
    float dark=shade*.29*contact*(1.-lift)*lerp(1.,tex2D(_Mask,saturate(uv-float2(offset,.4*offset))).a,_Framed);
    float alpha=light+(1.-light)*(image+dark*(1.-image));
    half3 col=lerp(half3(.060,.057,.077)*dark,ink,image);
    col=lerp(col,half3(1.,.956,.849),light);
    return half4(col/max(alpha,.001),alpha);
   }
   ENDCG
  }
 }
}
