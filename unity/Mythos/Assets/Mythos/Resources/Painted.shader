Shader "Mythos/Painted" {
 Properties {
  _MainTex("Paint", 2D) = "white" {}
  _Slope("Painted normals", 2D) = "bump" {}
  _Frame("Frame", 2D) = "black" {}
  _Framed("Visible face",Float)=0
  _Wrapped("Wrapped",Float)=0
  _Spell("Spell",Float)=0
  _Color("Color", Color) = (1,1,1,1)
  _Flat("Flat", Range(0,1)) = 0
  _Surface("Surface",Float) = 0
  _Relief("Depth", Range(0,1)) = 0
  _Radiance("Light",Color) = (1,1,1,1)
 }
 SubShader {
  Tags { "RenderType"="Opaque" }
  Pass {
   // Project animated silhouettes onto the table. The stencil keeps overlapping parts one shadow.
   Cull Off
   ZWrite Off
   Blend DstColor Zero
   ColorMask RGB
   Stencil { Ref 1 ReadMask 1 WriteMask 1 Comp NotEqual Pass Replace }
   CGPROGRAM
   #pragma vertex project
   #pragma fragment shadow
   #include "UnityCG.cginc"
   half _Surface,_CastShadows;
   struct Shadow { float4 pos:SV_POSITION; half lift:TEXCOORD0; };
   Shadow project(float4 p:POSITION){
    Shadow o;
    float3 w=mul(unity_ObjectToWorld,p).xyz;
    o.lift=w.y;
    w.xz+=max(0,w.y)*float2(.47,.38);
    w.y=.096;
    o.pos=(_CastShadows>0 && _Surface>.5 && _Surface<3.5)
        ? UnityWorldToClipPos(w) : float4(-2,-2,0,1);
    return o;
   }
   half4 shadow(Shadow i):SV_Target {
    clip(i.lift+.01);
    return half4(lerp(half3(.57,.59,.69),half3(.92,.93,.96),saturate(i.lift*.21)),1);
   }
   ENDCG
  }
  Pass {
   Cull Off
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   sampler2D _MainTex,_Slope,_Frame;
   half4 _Color,_Radiance,_TableHue;
   half _Flat,_Surface,_Relief,_TableLight,_Framed,_Wrapped,_Spell;
   struct Input { float4 pos:POSITION; float3 n:NORMAL; float4 t:TANGENT; float2 uv:TEXCOORD0; half4 col:COLOR; };
   struct Vary { float4 pos:SV_POSITION; half3 normal:TEXCOORD0; float2 uv:TEXCOORD1; half4 col:COLOR;
                 half4 tangent:TEXCOORD2; float3 world:TEXCOORD3; };
   Vary vert(Input v) {
    Vary o;
    float3 w=mul(unity_ObjectToWorld,v.pos).xyz;
    if(_Surface>5.5 && _Surface<6.5) {
     float f=sin(4.7*_Time.y+1.7*w.x+3.8*w.z);
     w.x+=.037*f*f;
     w.y+=.045*f;
    }
    o.pos=UnityWorldToClipPos(w);
    o.world=w;
    o.normal=UnityObjectToWorldNormal(v.n);
    o.tangent=half4(mul((float3x3)unity_ObjectToWorld,v.t.xyz),v.t.w*unity_WorldTransformParams.w);
    o.uv=v.uv;
    o.col=v.col;
    return o;
   }
   half4 frag(Vary i):SV_Target {
    half4 ink=tex2D(_MainTex,i.uv)*_Color;
    clip(ink.a-.35);
    if(_Flat>1.5) return half4(i.col.rgb*(.85+.22*saturate(i.normal.y)),1);
    if(_Flat>.5) {
     if(_Framed<.5) return half4(ink.rgb,1);
     half4 frame=tex2D(_Frame,i.uv);
     return half4(lerp(ink.rgb,frame.rgb,frame.a),1);
    }
    if(_Wrapped>.5) {
     half winding=frac(8*i.world.y+1.55*i.world.x+sin(3*i.world.z));
     half crossband=frac(5.4*i.world.y-2.1*i.world.x+.42*i.world.z);
     half seam=min(winding,crossband);
     half tone=(.68+.28*saturate(i.normal.y))*(.71+.29*smoothstep(.035,.16,seam));
     return half4(half3(.91,.78,.56)*tone,1);
    }
    half3 base=ink.rgb*lerp(1.0h,i.col.rgb,.32h);
    if(_Surface>5.5) {
     float f=sin(4.3*_Time.y+2*i.world.x+6*i.world.z+i.world.y*6);
     if(_Surface<6.5) return half4(ink.rgb*1.25+half3(.39,.24,.07)*(.6+.35*f),1);
     return half4(ink.rgb*(1.02+.15*f)+.14*smoothstep(.83,1.,f),1);
    }
    if(_Surface>3.5) {
     // The authored floor has its own painted highlights, joints and occlusion.
     float2 p=i.world.xz;
     half edge=smoothstep(7.,14.,length(p*float2(.94,1.1)));
     half sun=.5+.5*clamp(p.y*.19,-1.,1.)*_TableLight;
     half3 light=lerp(half3(.88,.94,1.03),half3(1.10,1.08,1.03),sun);
     base=lerp(base,dot(base,half3(.21,.72,.07)),-.14);
     base*=light*(1.05-.29*edge);
     base+=_TableHue.rgb*.058*edge;
     return half4(base,1);
    }
    if(_Spell>.5 && _Surface>2.5){
     half t=.73+.16*saturate(dot(i.normal,half3(-.44,.8,-.4)));
     return half4(half3(1.,.92,.75)*saturate(base*.75+_Radiance.rgb*.28)*t,1);
    }
    if(_Surface>2.5) return half4(saturate(base*1.43+.41*_Radiance.rgb),1);
    half3 n=normalize(i.normal);
    half3 v=normalize(_WorldSpaceCameraPos-i.world);
    if(_Relief>0 && abs(i.tangent.w)>.1){
     half3 t=normalize(i.tangent.xyz);
     half3 b=cross(n,t)*i.tangent.w;
     half2 relief=(tex2D(_Slope,i.uv).xy*2.-1.)*_Relief;
     n=normalize(n+t*relief.x+b*relief.y);
    }
    half3 key=half3(-.448,.799,-.400);
    half l=dot(n,key);
    half3 shade=lerp(half3(.55,.61,.77),half3(.98,.973,.968),smoothstep(-.13,.04,l));
    shade+=half3(.18,.135,.084)*smoothstep(.68,.87,l);
    half3 lit=base*shade;
    half angle=saturate(1-abs(dot(n,v)));
    half rim=angle*angle*angle;
    half shadow=1-smoothstep(.08h,.37h,max(base.r,max(base.g,base.b)));
    lit+=rim*half3(.125,.218,.292)+shadow*half3(.037,.048,.069);
    half glint=dot(n,normalize(key+v));
    if(_Surface>1.5h) {
     lit+=half3(.34,.39,.46)*smoothstep(.918,.956,glint);
     lit+=.15*smoothstep(.982,.995,glint);
    } else {
     lit+=half3(.071,.064,.048)*smoothstep(.907,.965,glint);
    }
    return half4(lit,1);
   }
   ENDCG
  }
 }
}
