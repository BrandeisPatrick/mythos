Shader "Mythos/Island" {
 Properties {
  _ShoreLight("Sun, trails and depth", 2D) = "white" {}
 }
 SubShader {
  Tags { "RenderType"="Opaque" }
  Pass {
   Cull Off
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   sampler2D _ShoreLight;
   float3 _Player;
   float4 _Walkers[10];
   float4 _Spindles[4];
   float _SafeRadius, _NextRadius, _Evening, _Intro, _Follow, _Arena, _FigureScale;
   float _Tram,_Unfold;
   float4 _Near,_Companion;
   struct V { float4 pos:SV_POSITION; half4 c:COLOR; float3 world:TEXCOORD0; half sun:TEXCOORD1; };
   V vert(float4 pos:POSITION, float3 normal:NORMAL, half4 color:COLOR) {
    V o;
    // Shore light, windmills and cloud shadows stay in island coordinates during a duel.
    o.world=_Arena>.5?pos.xyz:mul(unity_ObjectToWorld,pos).xyz;
    if(color.a>.615 && color.a<.64) {
     float f=sin(o.world.x*1.3+o.world.z*.46+_Time.y*1.31);
     o.world.x+=.018*f*min(3.,max(0.,o.world.y));
    }
    float3 n=UnityObjectToWorldNormal(normal);
    int rotor=(int)floor(color.a*255.+.5)-199;
    if(rotor==7 || rotor==8)o.world.x+=_Tram;
    if(rotor>=0 && rotor<4){
     float4 hub=_Spindles[rotor];
     float s,c;
     sincos(_Time.y*hub.w,s,c);
     float2x2 turn=float2x2(c,-s,s,c);
     o.world.xy=hub.xy+mul(turn,o.world.xy-hub.xy);
     n.xy=mul(turn,n.xy);
    }
    o.sun=saturate(dot(n,float3(-.594,.762,-.259)));
    o.c=color;
    if(_Arena>.5) {
     float3 p=mul(unity_ObjectToWorld,float4(o.world,1)).xyz;
     o.pos=UnityWorldToClipPos(p);
     // Keep depth between trees and terrain, reserving the near range for the
     // stage. A canopy in front of the table must never mask a card or target.
     #if defined(UNITY_REVERSED_Z)
      o.pos.z*=.09;
     #else
      o.pos.z=lerp(o.pos.w,o.pos.z,.09);
     #endif
    } else o.pos=UnityWorldToClipPos(o.world);
    return o;
   }

   float hash(float2 p) {
    float3 v=frac(float3(p.xyx)*.1031);
    v+=dot(v,v.yzx+33.33);
    return frac((v.x+v.y)*v.z);
   }
   float grain(float2 p) {
    float2 f=frac(p);
    f=f*f*(3.-2.*f);
    float2 i=floor(p);
    return lerp(lerp(hash(i),hash(i+float2(1,0)),f.x),lerp(hash(i+float2(0,1)),hash(i+1),f.x),f.y);
   }

   half3 sea(float2 p,half depth,half sun) {
    float time=_Time.y;
    float a=grain(p*float2(1.4,5.5)+time*float2(.57,-1.21));
    float b=grain(p*float2(4.1,8.9)-time*float2(.76,.42)+a);
    float swell=sin(4.6*p.y+2.1*p.x+1.15*time+3.6*a);
    float glint=smoothstep(.78,1.01,a*.42+b*.58+.063*swell);
    float current=grain(p*.49+float2(a+.18*time,-.041*time));
    half3 c=lerp(half3(.09,.72,.667),half3(.022,.183,.319),smoothstep(.03,.95,depth+.152*(current-.5)));
    float wash=frac(depth*5.37+.30*time+.24*a+.07*b);
    float crest=(1.-smoothstep(.026,.128,abs(wash-.29)))*(1.-smoothstep(.16,.51,depth));
    float foam=1.-smoothstep(.014,.074,abs(depth-.049-.042*swell-.036*a));
    c+=.046*(b+a-1)+.022*swell+.063*(current-.5);
    c=lerp(c,half3(.84,.98,.91),saturate(foam*(.44+.51*b)+crest*(.16+.48*a)));
    return c*(.57+.43*sun)+glint*half3(.61,.67,.54)*(.3+.7*sun);
   }
   half contact(float3 pos) {
    float shade=1;
    [unroll] for(int j=0;j<10;j++) {
     float2 v=(pos.xz-_Walkers[j].xy)/_FigureScale;
     float t=saturate(dot(v,float2(.62,.27)));
     float2 offset=v-t*float2(1.58,.69);
     float d=dot(offset,offset);
     float core=1-smoothstep(.012,.24,dot(v,v));
     float body=(1-smoothstep(.042,.246,d))*(.8-.36*t);
     float reach=1-smoothstep(.24,.81,abs(pos.y-_Walkers[j].z)/_FigureScale);
     shade=min(shade,1-(core*.29+body*.38)*reach);
    }
    return shade;
   }

   half3 underfoot(half3 c,float3 world) {
    if(_Arena>.5)return c;
    c*=contact(world);
    float rim=abs(distance(_Player.xz,world.xz)/_FigureScale-.92);
    return lerp(c,half3(1.,.895,.446),.88*(1-smoothstep(.032,.096,rim)));
   }

   // Only the trees and roofs between the lens and a walker should
   // dissolve. Measure the coat in the current orthographic camera plane.
   float sightline(float3 gap,float height) {
    float y=dot(UNITY_MATRIX_V[1].xyz,gap)/height;
    float top=max(.13,.95*UNITY_MATRIX_V[1].y);
    float2 d=float2(gap.x/height,y-clamp(y,.13,top));
    // Keep the ground intact, including the swords painted on the quay.
    float above=smoothstep(.04,.145,gap.y)*smoothstep(-.156,-.016,y);
    return above*(1.-smoothstep(.084,.216,dot(d,d)))*smoothstep(.055,.19,-gap.z);
   }

   half4 frag(V i):SV_Target {
    float2 p=i.world.xz;
    half4 baked=tex2D(_ShoreLight,p/104.+.5);
    half3 c=i.c.rgb;
    float radius=length(p);
    if(i.c.a<.2) {
     c=sea(p,baked.b,baked.r);
    } else if(i.c.a<.3) {
     float q=grain(float2(p.x*8,p.y*4+i.world.y*2+_Time.y*2.4));
     c=lerp(c,half3(.68,.97,1),smoothstep(.53,.87,q)*.56);
     c*=.91+.12*sin(i.world.y*18+_Time.y*8+q*4);
    } else {
     // In the close view, the lens sits just inside the street. Fade the
     // row behind the camera, keeping nearer roofs and their silhouettes whole.
     if(_Arena<.5 && _Follow>.5 && _Intro<.5 && i.c.a>.58) {
      float nearPlane=_Player.z-i.world.z;
      float behind=i.c.a<.68?smoothstep(1.58,2.06,nearPlane):smoothstep(2.05,2.90,nearPlane)*_Near.y;
      float coverage=behind*smoothstep(.18,.97,_Near.x)*smoothstep(.035,.24,i.world.y-_Player.y);
      if(_Near.z>0.)coverage=max(coverage,sightline(i.world-_Player,_Near.z));
      if(_Companion.w>0.)coverage=max(coverage,sightline(i.world-_Companion.xyz,_Companion.w));
      if(coverage>.01)clip(hash(floor(i.pos.xy))-coverage*smoothstep(.5,.95,_Follow));
     }
     half detail=grain(p*8.6+i.world.y*.65)-.5;
     if(i.c.a<.58) {
      half t=grain(p*1.83+detail*.43);
      half grass=smoothstep(.021,.136,c.g-c.r);
      half path=smoothstep(.035,.939,baked.g+.22*detail);
      half blades=grain(float2(p.x*26.+p.y*5.,p.y*11.8));
      c*=lerp(half3(1,1,1),half3(.85,1.044,.967),grass);
      c=lerp(c,half3(.754,.591,.39)+.11*(t-.5),.94*path);
      c*=.911+.203*t+.125*detail+.126*(blades-.52)*grass;
      c*=lerp(half3(.42,.49,.621),half3(1.14,1.104,1.004),baked.r*(.41+.73*i.sun));
      c*=.615+.406*baked.a;
      c=underfoot(c,i.world);
     } else if(i.c.a>.844 && i.c.a<.873){
      float fire=grain(p*5.+float2(.51*_Time.y,-1.62*_Time.y)+i.world.y*1.65);
      c=lerp(half3(.72,.149,.041),half3(1.20,.89,.26),smoothstep(.08,1.,fire+.12*detail));
     } else if((i.c.a>.874 && i.c.a<.89) || abs(i.c.a*255.-207.)<.47){
      c*=1.03+.31*i.sun+.19*_Evening;
      c+=.10+.064*sin(1.6*_Time.y+i.world.y*1.25);
     } else {
      float fine=grain(float2(p.x*9.+p.y*8.4, i.world.y*22.+detail));
      c*=half3(.55,.626,.754)+i.sun*half3(.662,.542,.334)+.12*detail+.068*(fine-.5);
      if(abs(i.c.a*255.-177.)<.47) c=underfoot(c,i.world);
      else if(i.c.a<.67) c*=half3(.91,1.073,1.011)+half3(.094,.12,.05)*detail;
      else if(_Arena<.5 && i.world.y<1.22 && baked.g>.05) c*=contact(i.world);
     }
    }
    if(i.world.y<2.12 && p.x< -3. && p.x> -15. && abs(p.y-1.33)<2.) {
     float2 under=abs(p-float2(-12.90+_Tram,1.33)-float2(.57,.22))-float2(1.34,.38);
     c*=1.-.27*(1.-smoothstep(-.08,.41,max(under.x,under.y)));
    }
    // Cloud shadows move in world coordinates, independent of camera zoom.
    float clouds=grain(p*.133+_Time.y*float2(.028,-.021));
    c*=lerp(half3(.844,.88,.956),half3(1.01,1.01,1.),smoothstep(.09,.55,clouds));
    c*=lerp(half3(1,1,1),half3(1.107,.837,.77),_Evening);
    float range=mul((float3x3)UNITY_MATRIX_V,i.world-_Player).z;
    c=lerp(c,half3(.567,.726,.893),smoothstep(3.,14.,-range)*.235*_Follow);
    if(_Arena>.5) {
     float3 local=mul(unity_ObjectToWorld,float4(i.world,1)).xyz;
     float2 q=abs(local.xz-float2(.45,.34))-float2(10.31,8.43);
     half shade=smoothstep(-.55,1.59,max(q.x,q.y));
     c*=lerp(half3(1.,1.,1.),lerp(half3(.48,.49,.60),half3(.92,.96,1.),shade),_Unfold);
     c=lerp(c,half3(.48,.64,.82),smoothstep(8.,25.,local.z)*.31);
    }
    // The moving boundaries follow cliffs, trails and the waterline.
    float d=abs(radius-_SafeRadius);
    float border=max(.066,fwidth(radius)*.84);
    float danger=smoothstep(_SafeRadius,_SafeRadius+.52,radius);
    c=lerp(c,c*half3(.43,.47,.77)+half3(.062,.05,.094),danger);
    c+=half3(.02,.29,.49)*(1-smoothstep(0,.46,d));
    c=lerp(c,half3(.66,1,1),1-smoothstep(border,1.8*border,d));
    if((i.c.a<.58 || _Follow<.5) && abs(radius-_NextRadius)<border*2.6 && sin(atan2(p.y,p.x)*62)>-.27) {
     half path=1-smoothstep(border*.81,1.64*border,abs(radius-_NextRadius));
     c=lerp(c*.74,half3(1,.84,.36),path);
    }
    return half4(c*lerp(1.,.39,_Intro),1);
   }
   ENDCG
  }
 }
}
