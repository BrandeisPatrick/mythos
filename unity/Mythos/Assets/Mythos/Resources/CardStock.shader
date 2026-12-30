Shader "Mythos/CardStock" {
 Properties {
  _MainTex("Picture",2D)="white" {}
  _Frame("Rim",2D)="black" {}
  _Mask("Silhouette",2D)="white" {}
  _Cut("Projecting art",2D)="black" {}
  _CutUV("Art bounds",Vector)=(0,0,0,0)
  _Mute("Unavailable",Range(0,1))=0
  _PrintUV("Art scale and offset", Vector)=(1,1,0,0)
  _Tint("Tint",Color)=(1,1,1,1)
  _Printed("Face",Float)=1
  _World("Projected card",Float)=0
 }
 SubShader {
  Tags { "Queue"="Overlay" "RenderType"="Transparent" }
  Pass {
   ZWrite Off
   ZTest Always
   Cull Off
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   sampler2D _MainTex,_Mask,_Frame,_Cut;
   float4 _PrintUV,_CutUV;
   half4 _Tint;
   half _Printed,_World,_Mute;
   float4x4 _Project;
   struct Output { float4 pos:SV_POSITION; float2 uv:TEXCOORD0; };
   Output vert(float4 p:POSITION,float2 uv:TEXCOORD0) {
    Output o;
    o.pos=UnityObjectToClipPos(p);
    if(_World>.5) o.pos=mul(_Project,float4(uv-.5,0,1));
    // A flying card already has a separate mesh for the part outside the rim.
    o.uv=_World>.5 ? uv : lerp(min(_CutUV.xy,0),max(_CutUV.xy+_CutUV.zw,1),uv);
    return o;
   }
   half4 frag(Output i):SV_Target {
    if(_Printed<.5) return tex2D(_MainTex,i.uv)*_Tint;
    float2 sampleUV=saturate(i.uv*_PrintUV.xy+_PrintUV.zw);
    half4 art=tex2D(_MainTex,sampleUV);
    half4 frame=tex2D(_Frame,i.uv);
    half4 face=half4(lerp(art.rgb,frame.rgb,frame.a),tex2D(_Mask,i.uv).a);
    if(_World>.5) return face*_Tint;
    if(_CutUV.z>0) {
     float2 uv=(i.uv-_CutUV.xy)/_CutUV.zw;
     half4 ink=tex2D(_Cut,uv);
     if(any(uv<0)||any(uv>1)) ink.a=0;
     if(any(i.uv<0)||any(i.uv>1)) face.a=0;
     half under=face.a*(1-ink.a);
     face.a=under+ink.a;
     face.rgb=(face.rgb*under+ink.rgb*ink.a)/max(.0001,face.a);
    }
    half grey=dot(face.rgb,half3(.2126,.7152,.0722));
    face.rgb=lerp(face.rgb,grey.xxx,_Mute);
    face.a*=1-_Mute;
    return face*_Tint;
   }
   ENDCG
  }
 }
}
