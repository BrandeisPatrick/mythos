// LZMA, read: the stream without a header. out must have the full length.
function unlzma(src,out,lc,lp,pb){
  const N=out.length,P=new Uint16Array(1984+(768<<(lc+lp))).fill(1024);let at=5,range=0xffffffff,code=((src[1]<<24|src[2]<<16|src[3]<<8|src[4])>>>0);
  const bit=i=>{const p=P[i],b=(range>>>11)*p;let r;if(code<b){range=b;P[i]=p+((2048-p)>>>5);r=0}else{range-=b;code-=b;P[i]=p-(p>>>5);r=1}if(range<16777216){range=(range<<8)>>>0;code=((code<<8)|src[at++])>>>0}return r};
  const tree=(o,n)=>{let m=1;for(let i=0;i<n;i++)m=m<<1|bit(o+m);return m-(1<<n)};
  const back=(o,n)=>{let m=1,s=0;for(let i=0;i<n;i++){const b=bit(o+m);m=m<<1|b;s|=b<<i}return s};
  const IsMatch=0,IsRep=192,G0=204,G1=216,G2=228,Long=240,Slot=432,Spec=688,Align=816,Len=832,Rep=1346,Lit=1984; // tables
  const length=(o,ps)=>!bit(o)?tree(o+2+(ps<<3),3):!bit(o+1)?8+tree(o+130+(ps<<3),3):16+tree(o+258,8);
  const pm=(1<<pb)-1,lm=(1<<lp)-1;let s=0,r0=0,r1=0,r2=0,r3=0,n=0;
  while(n<N){const ps=n&pm;
    if(!bit(IsMatch+(s<<4)+ps)){const prev=n?out[n-1]:0,o=Lit+768*(((n&lm)<<lc)+(prev>>(8-lc)));let m=1;if(s>=7){let b=out[n-r0-1];do{const q=b>>7&1;b<<=1;const x=bit(o+((1+q)<<8)+m);m=m<<1|x;if(q!==x)break}while(m<256)}while(m<256)m=m<<1|bit(o+m);out[n++]=m;s=s<4?0:s<10?s-3:s-6;continue}
    let len;
    if(bit(IsRep+s)){if(!bit(G0+s)){if(!bit(Long+(s<<4)+ps)){s=s<7?9:11;out[n]=out[n-r0-1];n++;continue}}else{let d;if(!bit(G1+s))d=r1;else{if(!bit(G2+s))d=r2;else{d=r3;r3=r2}r2=r1}r1=r0;r0=d}len=length(Rep,ps);s=s<7?8:11}
    else{r3=r2;r2=r1;r1=r0;len=length(Len,ps);s=s<7?7:10;const k=tree(Slot+(Math.min(len,3)<<6),6);if(k<4)r0=k;else{const f=(k>>1)-1;r0=(2|k&1)<<f;if(k<14)r0+=back(Spec+r0-k,f);else{let d=0;for(let i=f-4;i;i--){range>>>=1;let b=0;if(code>=range){code-=range;b=1}d=d*2+b;if(range<16777216){range=(range<<8)>>>0;code=((code<<8)|src[at++])>>>0}}r0=r0+d*16+back(Align,4)}}if(r0===0xffffffff)break}
    len+=2;const d=r0+1;if(d>n)throw new Error('broken pack');if(d>=len&&len>24){out.copyWithin(n,n-d,n-d+len);n+=len}else for(let e=Math.min(N,n+len);n<e;n++)out[n]=out[n-d];
  }
  return n;
}
