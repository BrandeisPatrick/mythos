Shader "Mythos/Fragments" {
 SubShader {
  Tags { "Queue"="Transparent+6" "RenderType"="Transparent" }
  Pass {
   Cull Off
   ZWrite Off
   ZTest LEqual
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma target 3.0
   #include "UnityCG.cginc"
   struct V { float4 pos:SV_POSITION; half4 uv:TEXCOORD0; half4 color:COLOR; };
   V vert(float4 p:POSITION,float4 uv:TEXCOORD0,half4 c:COLOR) {
    V o;
    o.pos=UnityObjectToClipPos(p);
    o.uv=uv;
    o.color=c;
    return o;
   }
   half4 frag(V v):SV_Target {
    half2 q=v.uv.xy;
    half k=v.uv.z,t=v.uv.w;
    half3 c=v.color.rgb;
    half a=v.color.a;
    half r=length(q), x=abs(q.x),y=abs(q.y);
    half edge=clamp(fwidth(r),.07,.45);
    if(k>10.5) {
     // A bright edge on one side of the cut and dark enamel on the other.
     half aa=clamp(fwidth(q.x)*.52,.03,.42);
     half rim=smoothstep(.54-aa,.61+aa,x);
     half light=1.-smoothstep(.11,.49,abs(q.x+.17));
     c=lerp(c,half3(1.,.98,.87),light*.89)*(1.-rim*.53);
     a*=1.-smoothstep(.92-aa,1.,x);
    } else if(k<.5) {
     // Uneven edge and cooler underside on a soft cloud of disturbed dust.
     half cap=r+.13*sin(5*q.x+q.y+2*t)*cos(4*q.y-q.x)+.072*cos(9*q.x-5*q.y+3*t);
     a*=smoothstep(0.,.14,t)*(1.-smoothstep(.08,1.,cap));
     c*=.82+.26*q.y+.12*(1.-cap);
    } else if(k<1.5) {
     half plane=x+abs(q.y+.33*q.x)*.84;
     a*=1.-smoothstep(.71-edge,.71+edge,plane);
     c=c*(q.x<0?.74:1.17)+.26*step(.24,q.y+q.x*.5);
    } else if(k<2.5) {
     a*=1.-smoothstep(.0,.98,r);
     c+=.85*saturate(1.-r*2.);
    } else if(k<3.5 || k>9.5) {
     half edgeLine=k>9.5?abs(q.x+.27*q.y*q.y):x;
     a*=saturate(1.-edgeLine)*(1.-smoothstep(.07,1.,y));
     c+=.53*saturate(1.-edgeLine*2.);
    } else if(k<4.5) {
     a*=1.-smoothstep(.63,.91,max(y,abs(q.x+.24*q.y*q.y)));
     c*=.89+.25*q.y;
     c*=1.-.45*step(.3,sin(12.*q.y))*step(x,.43);
    } else if(k<5.5) {
     a*=1.-smoothstep(.56,.83,x+.73*y*y);
     c=lerp(c,half3(.18,.51,.13),.64);
     c*=.83+.4*step(q.x,0.);
    } else if(k<6.5) {
     a*=1.-smoothstep(.68,.87,max(x,y));
     c+=step(.43,q.y)*.24;
    } else if(k<7.5) {
     a*=1.-smoothstep(.59,.89,r+.25*q.y);
     c=c*(.68+.56*r)+.74*(1.-smoothstep(.05,.36,length(q-half2(-.26,.23))));
    } else if(k<8.5) {
     half core=length(half2(q.x+q.y*q.y*.4,q.y+.17))+.38*q.y;
     a*=1.-smoothstep(.13,.93,core);
     c+=half3(.9,.77,.35)*saturate(1.-core*2.);
    } else {
     a*=1.-smoothstep(.55,.83,max(y-.23*q.x,x+.26*y));
     c*=.8+.32*step(.06,q.y-.22*q.x);
    }
    return half4(c,a);
   }
   ENDCG
  }
 }
}
