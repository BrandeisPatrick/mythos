Shader "Mythos/Summon" {
 Properties {
  _Color("Accent",Color)=(1,.38,.14,1)
  _Progress("Time",Float)=0
  _Aspect("Aspect",Float)=1.78
  _Sides("Shape",Float)=0
 }
 SubShader {
  Tags { "Queue"="Overlay" "RenderType"="Transparent" }
  Pass {
   ZTest Always
   ZWrite Off
   Cull Off
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   float4 _Color;
   float _Progress,_Aspect,_Sides;
   struct V { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; };
   V vert(float4 p:POSITION,float2 uv:TEXCOORD0) {
    V o;
    o.pos=UnityObjectToClipPos(p);o.uv=uv;
    return o;
   }
   float beam(float v,float width) { return 1.-smoothstep(width*.14,width,abs(v)); }
   half4 frag(V i):SV_Target {
    float t=_Progress;
    float2 q=(i.uv-.5)*float2(_Aspect,1);
    float a=atan2(q.y,q.x);
    float r=length(q);
    float burst=smoothstep(.30,.48,t);
    float spread=lerp(.61,.335,smoothstep(0,.32,t))+burst*.138;
    float shape=r;
    if(_Sides==5) {
     // Rounded lower face and two high shoulders follow the ritual shield.
     float2 k=float2(abs(q.x),q.y);
     shape=max(k.x*1.08,k.y+k.x*.32);
     shape=max(shape,-k.y+k.x*.29+max(0,k.x-.19)*.42);
    } else if(_Sides>0){
     float stepAngle=6.283185/_Sides;
     float theta=a+(_Sides==4?.785398:t*.33);
     shape*=cos(floor(.5+theta/stepAngle)*stepAngle-theta);
     if(_Sides==4)shape*=1.31;
    }
    float crest=beam(shape-spread,.004)+beam(shape-spread+.018,.0019);
    float arcs=step(.36,cos(a*6-t*8))*beam(r-spread-.034,.007);
    float ticks=step(.91,cos(a*78+t*3))*beam(r-spread+.045,.02);
    float whirl=beam(sin(a*3+8*r-10*t),.33)*saturate(1-r*1.84);
    float stars=pow(max(0.,cos(a*27+t*.4)*.42+cos(a*11)*.58),8.)*saturate(1-r*1.7);
    float focus=beam(t-.48,.197)*saturate(.84-1.72*r);
    half3 primary=lerp(_Color.rgb,half3(1,.75,.34),.33);
    half3 c=half3(.014,.024,.062)+primary*.24*saturate(1-r*1.54);
    if(_Sides==0){
     float swirl=sin(a+6.5*r-5.5*t);
     c+=lerp(half3(.28,.61,.96),primary,.5+.5*swirl)*beam(abs(swirl)-.74,.22)*.73*saturate(1.32-2.*r);
     c+=primary*stars*.73;
    } else if(_Sides==4) {
     for(int n=0;n<3;n++){
      float u=frac(t+n/3.);
      float d=length(float2(q.x,(q.y+.46-.92*u)*3.65));
      c+=half3(.23,.93,.75)*beam(d-.322,.012)*sin(3.14159*u)*.73;
     }
    } else if(_Sides==6) {
     float orbit=length(float2(q.x,q.y*1.48));
     c+=primary*beam(orbit-.375,.006);
     c+=half3(.41,.78,1.)*beam(orbit-.374,.037)*pow(max(0.,cos(3.*atan2(q.y*1.48,q.x)-t*8.)),13.);
     c+=primary*(stars+whirl*.38);
    } else {
     float rise=frac(1.31*t+sin(floor(q.x*56.)*36.471))-.5;
     c+=primary*beam(abs(q.x)-.338,.114)*beam(q.y-rise,.148)*(.42+.32*cos(q.x*352.));
     c+=half3(.55,.85,.97)*beam(length(float2(q.x,(q.y+.366)*4.))-.389,.014);
    }
    c+=primary*(crest+arcs+ticks+.29*beam(shape-spread,.065));
    c+=half3(.38,.84,1)*beam(r-.32-.23*burst,.006)*step(.4,cos(a*3+6*t));
    c+=primary*.56*focus;
    half stats=1-smoothstep(.027,.068,abs(q.y+.361));
    half nameBand=1-smoothstep(.033,.067,abs(q.y+.273));
    half method=1-smoothstep(.029,.065,abs(q.y-.369));
    half label=max(method,max(stats,nameBand*smoothstep(.39,.46,t)));
    c*=1-.88*label*(1-smoothstep(.205,.317,abs(q.x)));
    return half4(c,.91*smoothstep(0,.12,t)*(1-smoothstep(.88,1,t)));
   }
   ENDCG
  }
 }
}
