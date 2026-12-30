Shader "Mythos/Painted" {
 Properties {
  _MainTex("Paint", 2D) = "white" {}
  _Slope("Painted normals", 2D) = "bump" {}
  _Frame("Frame", 2D) = "black" {}
  _Mask("Card silhouette",2D)="white" {}
  _PrintUV("Art scale and offset", Vector)=(1,1,0,0)
  _Framed("Visible face",Float)=0
  _Wrapped("Wrapped",Float)=0
  _Spell("Spell",Float)=0
  _Color("Color", Color) = (1,1,1,1)
  _Flat("Flat", Range(0,1)) = 0
  _Surface("Surface",Float) = 0
  _Relief("Depth", Range(0,1)) = 0
  [HideInInspector] _Finish("Base material",Float)=0
  [HideInInspector] _PaintScale("Painted surface",Float)=0
  _Radiance("Light",Color) = (1,1,1,1)
  [HideInInspector] _Transfer("From print", Vector)=(0,0,0,0)
  [HideInInspector] _Departing("Travel fade",Float)=0
  [HideInInspector] _Dissolve("Return to ink",Vector)=(0,1,0,0)
 }
 SubShader {
  Tags { "RenderType"="Opaque" }
  Pass {
   Name "SHADOW"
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
   half4 _Dissolve;
   half4 _Transfer;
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
    half3 tint=lerp(half3(.57,.59,.69),half3(.92,.93,.96),saturate(i.lift*.21));
    half fade=max(_Transfer.w*(1.-smoothstep(0.,.7,_Transfer.x)),_Dissolve.x);
    return half4(lerp(tint,half3(1,1,1),fade),1);
   }
   ENDCG
  }
  Pass {
   Name "COLOUR"
   Cull Off
   Blend SrcAlpha OneMinusSrcAlpha, One OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #pragma require 2darray
   #include "UnityCG.cginc"
   sampler2D _MainTex,_Slope,_Frame,_Mask;
   float4 _PrintUV;
   UNITY_DECLARE_TEX2DARRAY(_SurfaceTiles);
   half _PaintScale,_Finish,_StageNear;
   half4 _Color,_Radiance,_TableHue;
   half4 _Dissolve,_MythosGlowTint;
   float4 _MythosGlowOrigin;
   half4 _Transfer;
   half _Departing;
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
   half4 paint(Vary i) {
    half4 ink=tex2D(_MainTex,i.uv)*_Color;
    clip(ink.a-.35);
    if(_Flat>1.5) return half4(i.col.rgb*(.85+.22*saturate(i.normal.y)),1);
    if(_Flat>.5) {
     if(_Framed<.5) return half4(ink.rgb,1);
     clip(tex2D(_Mask,i.uv).a-.42);
     ink=tex2D(_MainTex,saturate(i.uv*_PrintUV.xy+_PrintUV.zw))*_Color;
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
    half3 form=n;
    half cavity=0.,wear=0.,rough=.5;
    half2 grain=0.;
    if(_PaintScale>0.){
     // Painted meshes encode broad occlusion, edge curvature, a material
     // byte and close occlusion in the four vertex channels respectively.
     half code=floor(i.col.b*255.+.5);
     half layer=floor(code/16.);
     half variation=code-layer*16.;
     half exposed=saturate(i.col.r*1.6);
     half bent=i.col.g*2.-1.;
     cavity=saturate((1.-exposed)*.7+(1.-saturate(i.col.a*1.3))*.6-.22*min(bent,0.));
     wear=smoothstep(.19,.56,bent*exposed);
     half tone=0.;
     // The plain flag preserves unpatterned enamel and original hand-painted markings.
     // Use the skinned UV chart so grain follows the pose and never slides over a limb.
     if(variation<7.5){
      half scale=layer<.5?2.5:layer==2.?1.79:layer==3.?1.39:layer==10.?1.67:1.14;
      half4 tile=UNITY_SAMPLE_TEX2DARRAY(_SurfaceTiles,float3(i.uv*(_PaintScale*scale),layer));
      grain=(128./255.-tile.rg)*(layer==3.?1.52:.86);
      tone=tile.b-.5;
      rough=tile.a;
     }
     half tint=frac(variation*.125)-.375;
     half value=dot(ink.rgb,half3(.25,.64,.11));
     base=saturate(lerp(value,ink.rgb,1.11))*(1.+tone*.21+tint*.048);
     base=lerp(base,base*1.18+.035,wear*.76);
    }
    if(_Relief>0 && abs(i.tangent.w)>.1){
     half3 t=normalize(i.tangent.xyz);
     half3 b=cross(n,t)*i.tangent.w;
     half2 relief=(tex2D(_Slope,i.uv).xy*2.-1.)*_Relief+grain;
     n=normalize(n+t*relief.x+b*relief.y);
    }
    if(_PaintScale>.0){
     half3 sunDir=normalize(half3(-.56,.84,-.54));
     half3 back=normalize(half3(.63,.48,.74));
     half3 halfLight=normalize(sunDir+v);
     half fineSun=dot(n,sunDir);
     half3 reflection=reflect(-v,n);
     half warm=smoothstep(.085,.45,base.r-base.b);
     half metal=1.-step(.4,abs(_Finish-1.));
     half gem=1.-step(.4,abs(_Finish-2.));
     half skin=1.-step(.4,abs(_Finish-4.));
     half3 glintColor=lerp(half3(.69,.93,1.),half3(1.,.80,.4),warm);
     half flank=saturate(dot(n,back));
     half edge=1.-abs(dot(form,v));
     half sheen=saturate(dot(n,halfLight));
     half luma=dot(base,half3(.24,.62,.14));
     half3 cream=half3(1.,.962,.87);
     half3 inkBlue=half3(.045,.034,.114);
     half3 sky=half3(.42,.75,1.);
     // Keep large shadow shapes and ease the transition over curved skin.
     half3 dye=saturate(lerp(luma,base,1.153)*1.036);
     half plane=dot(normalize(form+n*.36),sunDir)-.38*cavity;
     half softness=clamp(fwidth(plane)*.71,.046+.099*skin,.201);
     half light=smoothstep(-.049-softness,-.049+softness,plane);
     half high=smoothstep(.52,.88,fineSun);
     half3 dusk=lerp(half3(.451,.525,.80),half3(.689,.387,.31),warm);
     half3 dark=lerp(dye*dusk+.041*sky,dye*.92,smoothstep(.54,.99,luma)*.59);
     half3 sun=dye*.99+.029*cream;
     half3 lacquer=lerp(dark,sun,light);
     lacquer+=high*(.085*dye+.043*cream);
     // A single broad studio strip travels with the turning metal.
     half reflected=dot(reflection,normalize(half3(.308,.878,.297)))+.1*(.5-rough);
     half gloss=smoothstep(.08,.21,reflected)-smoothstep(.27,.38,reflected);
     half clipLight=smoothstep(.93-.033*metal,.986-.015*metal,sheen);
     lacquer+=glintColor*gloss*(.29*metal+.19*gem);
     lacquer+=lerp(cream,glintColor,metal*.53)*clipLight*(.079+.53*metal+.38*gem+.035*skin);
     half contour=smoothstep(.806,.99,edge)*(1.-flank*.87);
     lacquer=lerp(lacquer,inkBlue,.42*max(contour,smoothstep(.72,.96,cavity)));
     lacquer+=sky*smoothstep(.51,.92,edge)*(.29*flank+.073);
     lacquer+=half3(.84,.67,.53)*wear*high*.129;
     lacquer*=1.-.39*cavity;
     lacquer*=.813+.187*smoothstep(.037,.67,i.world.y);
     return half4(lacquer,1);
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
   half4 frag(Vary i):SV_Target {
    // Keep high scenery between the lens and the table out of the play area.
    // The camera swings past the ribs of the hall on a side-on bite.
    if(_Surface>4.5) {
     float depth=dot(_WorldSpaceCameraPos-i.world,UNITY_MATRIX_V[2].xyz);
     clip(depth-_StageNear);
    }
    half4 shade=paint(i);
    shade.a=1.-_Departing;
    // Local, short-lived light on the receiving surface. No exposure changes.
    if(_Flat<.5){
     float3 offset=_MythosGlowOrigin.xyz-i.world;
     half amount=saturate(1.-dot(offset,offset)*_MythosGlowOrigin.w);
     half facing=.25+.75*saturate(dot(i.normal,offset)+.22);
     shade.rgb+=_MythosGlowTint.rgb*amount*amount*facing;
    }
    if(_Dissolve.x>.001) {
     float3 q=i.world*float3(10,13,11);
     float ink=sin(q.x+q.y*.46)*sin(q.z+.22*q.y)+sin(q.y+.34*q.x)*.45;
     float seamOffset=(1.-_Dissolve.x)*1.47-.26-i.world.y*_Dissolve.y+.078*ink;
     clip(seamOffset);
     shade.rgb+=half3(.63,.39,.15)*(1.-smoothstep(.0,.095,seamOffset));
     shade.a*=1.-smoothstep(.84,.99,_Dissolve.x);
    }
    if(_Transfer.w>.5){
     half t=_Transfer.x;
     half above=saturate((i.world.y-.075)/max(.1,_Transfer.y));
     shade.a*=smoothstep(0.,.77,t)*smoothstep(-.02,.32,above+t*t);
     shade.rgb+=half3(.19,.123,.048)*(1.-above)*4.*t*(1.-t);
    }
    // Preserve painted edges on pale cloth, sails and wings under the key light.
    if(_PaintScale>0.){
     half peak=max(shade.r,max(shade.g,shade.b));
     half hot=max(0.,peak-.79);
     shade.rgb*=1.-(hot-hot/(1.+4.45*hot))/max(.01,peak);
    }
    return shade;
   }
   ENDCG
  }
 }
}
