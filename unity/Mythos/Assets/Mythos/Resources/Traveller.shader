Shader "Mythos/Traveller" {
 Properties {
  _Accent("Livery", Color)=(.75,.12,.12,1)
  _Hair("Hair", Color)=(.11,.16,.26,1)
  _Badge("Embroidered deck badge", 2D)="white" {}
 }
 SubShader {
  Tags { "RenderType"="Opaque" }
  Pass {
   Cull Front
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   struct V { float4 pos:SV_POSITION; };
   V vert(float4 pos:POSITION,float3 normal:NORMAL,half4 color:COLOR) {
    V o;
    float width=clamp(unity_OrthoParams.y/_ScreenParams.y*.86,.003,.026);
    float3 p=mul(unity_ObjectToWorld,pos).xyz+UnityObjectToWorldNormal(normal)*width;
    o.pos=UnityWorldToClipPos(p);
    if(abs(color.a*255.-8.)<.5) o.pos=float4(-2,-2,0,1);
    return o;
   }
   half4 frag(V i):SV_Target { return half4(.034,.038,.086,1); }
   ENDCG
  }
  Pass {
   Cull Off
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   half4 _Accent, _Hair;
   sampler2D _Badge;
   struct V { float4 pos:SV_POSITION; half3 n:TEXCOORD0; half4 c:COLOR; half2 uv:TEXCOORD1; };
   V vert(float4 pos:POSITION,float3 normal:NORMAL,half4 color:COLOR,float2 uv:TEXCOORD0) {
    V o;
    o.pos=UnityObjectToClipPos(pos);
    o.n=UnityObjectToWorldNormal(normal);
    o.c=color;
    o.uv=uv;
    return o;
   }
   half4 frag(V i):SV_Target {
    half3 n=normalize(i.n);
    half3 c=i.c.rgb;
    half type=floor(255*i.c.a+.5);
    if(type==8) {
     half4 badge=tex2D(_Badge,i.uv);
     clip(badge.a-.33);
     return half4(badge.rgb,1);
    }
    if(type==1) c=_Accent.rgb;
    if(type==2) c=_Accent.rgb*half3(.66,.58,.63);
    if(type==3) c=_Accent.rgb*1.12+.07;
    if(type==7) c=_Hair.rgb;
    half key=dot(n,half3(-.47,.76,-.45));
    half rim=1-abs(dot(n,UNITY_MATRIX_V[2].xyz));
    half3 light=lerp(half3(.48,.52,.68),half3(1.12,1.08,1.02),smoothstep(.11,.15,key));
    light+=smoothstep(.81,.85,key)*.14;
    if(type==4) light=lerp(half3(.85,.69,.73),half3(1.09,1.07,1.09),smoothstep(.03,.11,key));
    if(type==5) return half4(c*1.22,1);
    if(type==6) light+=.39*step(.63,key);
    if(type==9) {
     half reflection=dot(n,normalize(half3(-.44,.82,-.36)+UNITY_MATRIX_V[2].xyz));
     light+=half3(.73,.78,.88)*smoothstep(.90,.927,reflection);
    }
    c*=light;
    c+=half3(.21,.37,.40)*smoothstep(.62,.91,rim)*saturate(key+.3);
    if(type==7) c+=half3(.079,.151,.23)*smoothstep(.76,.86,key);
    return half4(c,1);
   }
   ENDCG
  }
 }
}
