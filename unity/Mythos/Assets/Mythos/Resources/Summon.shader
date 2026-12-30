Shader "Mythos/Summon" {
 Properties {
  _Color("Enamel",Color)=(1,.38,.14,1)
  _Progress("Time",Float)=0
  _Aspect("Aspect",Float)=1.78
  _Sides("Shape",Float)=0
  _Stage("Safe center, scale, pixel",Vector)=(.5,.55,1,.0015)
  _Motion("Join, replace, lift",Vector)=(0,0,0,0)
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
   #pragma target 3.0
   #include "UnityCG.cginc"
   half4 _Color;
   float _Progress,_Aspect,_Sides;
   float4 _Stage,_Motion;
   struct V { float4 pos:SV_POSITION; float2 p:TEXCOORD0; float2 axis:TEXCOORD1; };
   V vert(float4 p:POSITION,float2 uv:TEXCOORD0) {
    V o;
    o.pos=UnityObjectToClipPos(p);
    o.p=(uv-_Stage.xy)*float2(_Aspect,1)*_Stage.z;
    float angle=.38+1.46*_Motion.x+.51*_Motion.z;
    o.axis=float2(cos(angle),sin(angle));
    return o;
   }

   float hexagon(float2 p) {
    p=abs(p);
    return max(p.x-.282,dot(p,float2(.496,.868))-.279);
   }
   // Distances in safe-area heights. The shoulders and curved lower edge follow the ritual crest.
   float contour(float2 p) {
    if(_Sides==0)return length(p)-.313;
    if(_Sides==4)return dot(abs(p),float2(.625,.781))-.249;
    if(_Sides==6)return hexagon(p);
    float shoulder=(p.y+.33*abs(p.x)-.312)*.95;
    float hull=length(float2(abs(p.x)+.125,min(0.,p.y-.01)*1.18))-.411;
    return max(shoulder,hull);
   }
   float cut(float d,float aa) { return 1-smoothstep(-aa,aa,d); }
   float stroke(float d,float width,float aa) { return cut(abs(d)-width,aa); }
   float soft(float d,float width) { return 1-smoothstep(0,width,abs(d)); }

   half4 frag(V i):SV_Target {
    float t=_Progress;
    float2 p=i.p;
    half fade=smoothstep(0,.12,t)*(1-smoothstep(.88,1,t));
    half3 ink=half3(.024,.039,.079);
    half dark=1-smoothstep(.14,.82,dot(p,p));
    half opacity=.65+.255*dark;
    // Outside the cast shadow only the table dimmer remains.
    if(abs(p.x)>.52 || abs(p.y)>.44)return half4(ink,opacity*fade);

    float seat=smoothstep(0,.31,t);
    float2 q=(p+float2(0,.013)*(1-seat))/(.946+.054*seat);
    float aa=.72*_Stage.w;
    float d=contour(q);
    float below=contour(q+float2(-.003,.012));
    float face=cut(d,aa),edge=cut(below,aa);
    float join=_Motion.x,lift=_Motion.z;
    float trace=d+.062;
    float sweep;
    if(_Sides==0) {
     // Two curved channels close into a single circular cut.
     sweep=dot(q,i.axis);
     trace+=.73*sweep*sweep*(1-lift);
    } else if(_Sides==4) {
     sweep=abs(q.x)-.403*(1-join);
     trace+=.126*join*(1-lift);
    } else if(_Sides==6) {
     // A second hexagonal plate seats under the upper one.
     sweep=q.y-lerp(.31,-.34,join);
     trace=hexagon(q+float2(0,.052*(1-join)))+.064;
    } else {
     // Light climbs from the keel to both shoulders.
     sweep=q.y-.32*abs(q.x)-lerp(-.38,.32,join);
     trace+=.065*(1-join);
    }

    half3 ivory=half3(1,.912,.723);
    half3 deck=_Color.rgb;
    half3 enamel=lerp(deck,half3(.49,.61,.79),.11);
    half key=saturate(.51-1.25*q.x+1.23*q.y);
    half charge=soft(sweep,.134)*(1-lift);
    float foil=q.x+.65*q.y-.43*lift+.19;
    half glint=soft(foil,.074);
    half3 brass=lerp(half3(.39,.22,.115),half3(.98,.765,.447),key);
    brass=lerp(brass,ivory,saturate(.68*charge+.42*glint));
    half3 wall=lerp(half3(.124,.067,.052),half3(.39,.239,.138),key);
    half3 color=ink*(1-.56*soft(max(below,0),.065));
    color=lerp(color,wall,edge);
    color=lerp(color,brass*.72,stroke(below,.0019,aa));

    // Recessed enamel, a cut line and reflected light from the moving cards.
    half pool=soft(d+.085,.14);
    half3 bed=lerp(ink,enamel,.124+.22*pool+.096*key);
    bed+=enamel*(.18*charge*pool+.15*soft(trace,.039));
    half reflection=soft(foil+.052,.032)+.45*soft(foil-.004,.012);
    bed+=ivory*(.061*reflection*pool+.052*charge);
    bed=lerp(bed,ink,.52*soft(d+.027,.028));
    bed=lerp(bed,ink,.65*stroke(trace+.004,.0027,aa));
    bed=lerp(bed,lerp(enamel,ivory,.18+.47*charge),stroke(trace,.00175,aa));
    // A narrow inlaid band between two bevels. Keep the one-pixel edges on phones.
    half3 band=lerp(enamel*.34,enamel,.34*key+.36*charge);
    band=lerp(band,ink,.68*stroke(d+.011,.0019,aa));
    float clasp=abs(abs(q.y)-.059)+1.33*abs(d+.0165);
    band=lerp(band,brass,.85*cut(clasp-.009,aa));
    band=lerp(band,brass,stroke(d+.0053,.0043,aa));
    band=lerp(band,ivory,(.37+.40*key)*stroke(d+.002,.0013,aa));
    band=lerp(band,brass,stroke(d+.024,.0022,aa));
    bed=lerp(bed,band,cut(-d-.027,aa));
    color=lerp(color,bed,face);
    color=lerp(color,ivory,.16*charge*soft(d+.013,.061));
    half rim=soft(q.y,.16)*(1-face);
    color=lerp(color,enamel,.14*rim*soft(d-.011,.076));
    color=lerp(color,brass,.17*rim*soft(d-.011,.025));

    // The print shades the metal as it lifts. Its chamfer follows the stock silhouette.
    float width=lerp(.09,.16,lift);
    float2 card=abs(p-float2(.006,-.019)*(.5+.5*lift))-width*float2(1,1.46);
    float shadow=max(max(card.x,card.y),(card.x+card.y+.29*width)*.707);
    color*=1-.61*_Motion.y*(1-smoothstep(-.012,.034,shadow));
    return half4(color,lerp(opacity,1.,max(face,edge))*fade);
   }
   ENDCG
  }
 }
}
