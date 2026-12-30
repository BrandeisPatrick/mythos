Shader "Mythos/Encounter" {
 Properties {
  _Home("Player inlay", Color)=(.78,.25,.22,1)
  _Away("Rival inlay", Color)=(.1,.5,.78,1)
  _Dusk("Daylight", Range(0,1))=0
  _Unfold("Deployment",Range(0,1))=1
  _Region("Local stone", Color)=(.39,.43,.48,1)
  _Metal("Local alloy", Color)=(.82,.65,.42,1)
  _Enamel("Local enamel", Color)=(.56,.82,.83,1)
  _Cut("Grain, atlas row and origin", Vector)=(.29,.9375,0,0)
  _Inlay("Engraving, alloy and enamel", 2D)="black" {}
 }
 SubShader {
  Tags { "RenderType"="Opaque" "Queue"="Geometry-1" }
  Pass {
   Cull Off
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   half4 _Home, _Away, _Region, _Metal, _Enamel;
   sampler2D _Inlay;
   float4 _Cut;
   half _Dusk,_Station,_Unfold;
   struct V {
    float4 vertex : SV_POSITION;
    float3 world : TEXCOORD0;
    half3 normal : TEXCOORD1;
    half4 stock : COLOR;
   };
   V vert(float4 pos:POSITION, float3 normal:NORMAL, half4 col:COLOR) {
    V o;
    o.world=mul(unity_ObjectToWorld,pos).xyz;
    o.vertex=UnityObjectToClipPos(pos);
    o.normal=UnityObjectToWorldNormal(normal);
    o.stock=col;
    return o;
   }
   float grain(float2 p) {
    float3 q=frac(p.xyx*float3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return frac((q.x+q.y)*q.z);
   }
   float stone(float2 p) {
    float2 i=floor(p), t=frac(p);
    t=t*t*(3.-2.*t);
    return lerp(lerp(grain(i),grain(i+float2(1,0)),t.x),lerp(grain(i+float2(0,1)),grain(i+1),t.x),t.y);
   }
   half4 frag(V i):SV_Target {
    float2 p=i.world.xz;
    float wave=14.*_Unfold-.13-length(p);
    clip(wave);
    // The two wings end before the field sockets. The dark margins keep mip levels separate.
    float2 wing=float2((abs(p.x)-1.44)/5.33,p.y/2.48+.5);
    float2 uv=saturate(wing);
    uv.y=_Cut.y+(uv.y-.5)*.125;
    half3 inlay=tex2D(_Inlay,uv).rgb;
    half sky=saturate(dot(i.normal,half3(-.58,.76,-.29)));
    half3 hue=i.stock.rgb;
    half material=i.stock.a;
    if(material<.15) {
     float2 q=p+_Cut.zw;
     float2 cut=q+float2(q.y,-q.x)*_Cut.x;
     half coarse=stone(cut*2.12);
     half grainA=stone(cut*float2(4.4,21.6)+coarse);
     float vein=abs(stone(cut*float2(.53,1.72)+.47*coarse)-.48);
     half trace=1-smoothstep(0,.024,vein);
     // Recolour the mesh relative to the original #646e7b flagstone.
     hue*=_Region.rgb*half3(2.55,2.318,2.073);
     hue*=.836+.193*coarse+.091*grainA+.106*trace;
     // The rear recesses are narrower. Follow the clipped corners of each cut.
     float back=step(4.9,abs(p.y));
     float2 cell=float2(abs(frac(p.x/3.+.5)*3.-1.5),abs(abs(p.y)-3.1-back*3.6));
     float2 d=cell-float2(1.095,1.46)+back*float2(.10,.13);
     float rim=max(max(d.x,d.y),.7071*(d.x+d.y+.17));
     if(abs(p.x)<7.5)hue*=1-.24*(1-smoothstep(.0,.17,abs(rim+.022)));
     if(abs(wing.x-.5)<.5 && abs(wing.y-.5)<.5) {
      hue*=1-.54*inlay.r;
      hue=lerp(hue,_Metal.rgb,.53*inlay.g);
      hue=lerp(hue,_Enamel.rgb,.52*inlay.b);
     }
     // Seat the raised compass on the centre course.
     if(i.world.y<.017)hue*=.54+.46*smoothstep(1.44,1.64,length(p-float2(.038,.023)));
     hue*=.828+.235*sky;
    } else if(material<.45) {
     half shine=.57+.42*sky+.086*stone(p*32.);
     hue=lerp(hue,_Metal.rgb*(1.22*hue.r),.88);
     hue=hue*shine+.065*saturate(sin(p.x*1.53+p.y*.87+1.63));
    } else if(material>.7) {
     half3 livery=material>.84?_Away.rgb:_Home.rgb;
     hue=lerp(livery,half3(1,.93,.75),.25);
    } else hue=lerp(_Enamel.rgb,half3(1,1,1),.28);
    // The street's crossed swords stay visible when the brass platform opens.
    if(_Station>.5 && dot(p,p)<1.44) {
     float2 blade=float2(abs(p.x)-abs(p.y),abs(p.x)+abs(p.y))*.7071;
     blade.y*=sign(p.y);
     float edge=max(abs(blade.x)-min(.104,.944-blade.y),-blade.y-.58);
     float guard=max(abs(blade.x)-.302,abs(blade.y+.544)-.074);
     float handle=max(abs(blade.x)-.072,abs(blade.y+.734)-.20);
     float aa=clamp(fwidth(p.x)*.63,.012,.082);
     half3 steel=lerp(half3(.98,.72,.34),half3(.89,.995,1.),smoothstep(-.53,-.41,blade.y));
     float mark=1.-smoothstep(-aa,aa,min(edge,min(guard,handle)));
     hue=lerp(half3(.095,.167,.235),steel,mark);
     hue=lerp(hue,half3(.25,.98,1.),1.-smoothstep(.027,.027+aa,abs(length(p)-1.114)));
    }
    // Both duelists cast to the same side, away from the island sun.
    float2 feet=float2(p.x-sign(p.x)*10.18,p.y);
    float2 body=(feet-float2(.38,.17))*float2(.88,1.46);
    feet.y*=1.45;
    hue*=1-.43*(1-smoothstep(.01,.43,dot(feet,feet)))-.25*(1-smoothstep(.02,.50,dot(body,body)));
    hue*=lerp(half3(1,1,1),half3(1.12,.91,.87),_Dusk);
    hue+=_Enamel.rgb*(1.-smoothstep(.0,.29,wave))*.59*(1.-smoothstep(.83,1.,_Unfold));
    return half4(hue,1);
   }
   ENDCG
  }
 }
}
