// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC tex.c -o libtex.so -lm
#include "noise.h"
#include <string.h>
// wood: u along grain. out col (3 float linear), h (height 0..1), ro (roughness)
void wood(int W,int H,float cmW,float cmH,float plank,float ringw,const float*lt,const float*dk,float porek,float gapk,int seed,float*col,float*h,float*ro){
#pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<H;j++) for(int i=0;i<W;i++){
  float u=(i+0.5f)/W*cmW, v=(j+0.5f)/H*cmH; int p=0; float vl=v, edge=1e9f;
  if(plank>0){ p=(int)floorf(v/plank); vl=v-p*plank; edge=fminf(vl,plank-vl); vl-=plank*0.5f; }
  int s=seed+p*101; float uo=u+hsh(p,3,seed)*300; float cy=(hsh(p,1,seed)-0.5f)*plank*1.1f, cz=1.2f+hsh(p,2,seed)*7;
  float yw=vl+0.55f*(fbm(uo*0.05f,vl*0.25f,3,s)-0.5f)*2+0.05f*(fbm(uo*0.5f,vl*2.5f,3,s+5)-0.5f)*2;
  float r=sqrtf((yw-cy)*(yw-cy)+cz*cz)+0.5f*(fbm(uo*0.035f,3.3f,3,s+9)-0.5f);
  float rr=r/ringw+1.2f*(fbm(r*0.7f,uo*0.02f,2,s+11)-0.5f); float fr=rr-floorf(rr); int ri=(int)floorf(rr);
  float late=sst(0.25f,0.92f,fr)*(1-sst(0.95f,1.0f,fr)); late*=0.55f+0.45f*hsh(ri,7,s);
  float fib=fbm(uo*0.6f,v*38,3,s+21), fib2=vn(uo*2.2f,v*140,s+33), fib3=fbm(uo*0.12f,v*9,3,s+35);
  float early=1-sst(0.05f,0.55f,fr);
  float pn=vn(uo*1.1f,v*62,s+41)*0.65f+vn(uo*2.7f,v*95,s+43)*0.35f; float pore=sst(0.70f-0.07f*early,0.80f-0.05f*early,pn)*porek*(0.35f+0.65f*early);
  float k=0.10f+0.62f*late+0.30f*(fib3-0.5f)*2*0.6f+0.28f*(fib-0.5f)+0.10f*(fib2-0.5f); k=clampf(k,0,1);
  float tint=0.86f+0.28f*hsh(p,5,seed), warm=(hsh(p,6,seed)-0.5f)*0.10f;
  float gap=plank>0?1-sst(0.02f,0.07f,edge):0; gap*=gapk; float rnd=plank>0?1-sst(0.03f,0.16f,edge):0; rnd*=gapk;
  for(int c=0;c<3;c++){ float x=mixf(lt[c],dk[c],k)*tint*(1+(c==0?warm:c==2?-warm:0)); x*=1-0.62f*pore; x*=0.93f+0.14f*fib2; x*=1-0.9f*gap; col[(j*W+i)*3+c]=x; }
  h[j*W+i]=clampf(0.62f+0.10f*(fib-0.5f)+0.06f*(fib2-0.5f)-0.36f*pore-0.05f*late-0.55f*gap-0.14f*rnd,0,1);
  ro[j*W+i]=clampf(0.42f+0.16f*(fib3-0.5f)+0.10f*(fib-0.5f)+0.28f*pore+0.3f*gap,0.1f,1);
 }}
// generic fbm field
void field(int W,int H,float sx,float sy,int oct,int seed,float*o){
#pragma omp parallel for
 for(int j=0;j<H;j++) for(int i=0;i<W;i++) o[j*W+i]=fbm(i*sx/W,j*sy/H,oct,seed); }
// denim 3x1 right-hand twill. n = yarns across; px size. col linear, h height
void denim(int W,int H,int n,int seed,float*col,float*h){
 int m=(int)((float)n*H/W);
#pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<H;j++) for(int i=0;i<W;i++){
  float x=(float)i/W*n, y=(float)j/H*m; x+=0.25f*(fbm(x*0.08f,y*0.08f,2,seed+3)-0.5f); y+=0.25f*(fbm(x*0.07f,y*0.09f,2,seed+4)-0.5f);
  int xi=(int)floorf(x), yi=(int)floorf(y); float fx=x-xi-0.5f, fy=y-yi-0.5f; int ph=((xi+yi)%4+4)%4; 
  // warp (vertical, indigo) floats over 3 wefts; weft shows when ph==0
  float slubW=0.75f+0.5f*fbm(xi*7.13f,y*0.18f,2,seed+5), slubF=0.8f+0.4f*fbm(yi*5.31f,x*0.2f,2,seed+6);
  float cw=sqrtf(fmaxf(0,1-fx*fx*4/(slubW*slubW*1.05f))), cf=sqrtf(fmaxf(0,1-fy*fy*4/(slubF*slubF*1.05f)));
  float yy=(y-floorf(y)); int k=ph; float pos=(k==0)?0:((k-1)+yy)/3.0f; float arch=(k==0)?0:sinf(3.14159f*clampf(pos,0.02f,0.98f));
  float hw=(k==0)?0.15f*cw:cw*(0.45f+0.5f*powf(arch,0.6f)); float hf=(k==0)?cf*(0.5f+0.28f*cosf(fx*3.1f)):0.18f*cf;
  int warp=hw>=hf; float hh=warp?hw:hf;
  float tw=vn(x*9+(warp?y*5:0),y*9+(warp?0:x*5),seed+8), fuzz=vn(i*0.7f,j*0.7f,seed+9);
  float ydye=0.75f+0.5f*hsh(xi,11,seed); float fadeL=fbm(x*0.03f,y*0.03f,3,seed+12); float crown=warp?sst(0.72f,1.0f,hh):0;
  float R,G,B; if(warp){ R=0.030f*ydye;G=0.062f*ydye;B=0.150f*ydye; float w=clampf(0.10f+0.42f*crown*(0.4f+fadeL)+0.20f*(tw-0.5f),0,1); R=mixf(R,0.42f,w);G=mixf(G,0.50f,w);B=mixf(B,0.60f,w);} 
  else { float t=0.75f+0.25f*tw; R=0.46f*t;G=0.47f*t;B=0.46f*t; }
  float ao=0.35f+0.65f*sst(0.05f,0.75f,hh); float g=0.88f+0.24f*fuzz;
  col[(j*W+i)*3]=R*ao*g; col[(j*W+i)*3+1]=G*ao*g; col[(j*W+i)*3+2]=B*ao*g; h[j*W+i]=clampf(hh*0.9f+0.1f*tw,0,1);
 }}
