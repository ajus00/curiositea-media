// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC engine.c -o libengine.so -lm
#include "noise.h"
#include <string.h>
typedef struct { double M[12]; double f,cx,cy; } CamT; // M: cam->world 3x4 row major. pixel x right,y down; looks along -Z
static inline void toworld(const CamT*c,double px,double py,double z,double*X){ double x=(px-c->cx)/c->f*z,y=-(py-c->cy)/c->f*z,w=-z; for(int i=0;i<3;i++) X[i]=c->M[i*4]*x+c->M[i*4+1]*y+c->M[i*4+2]*w+c->M[i*4+3]; }
static inline double tocam(const CamT*c,const double*X,double*px,double*py){ double d[3]={X[0]-c->M[3],X[1]-c->M[7],X[2]-c->M[11]}; double x=c->M[0]*d[0]+c->M[4]*d[1]+c->M[8]*d[2],y=c->M[1]*d[0]+c->M[5]*d[1]+c->M[9]*d[2],w=c->M[2]*d[0]+c->M[6]*d[1]+c->M[10]*d[2]; double z=-w; if(z<1e-6) z=1e-6; *px=c->cx+c->f*x/z; *py=c->cy-c->f*y/z; return z; }
// forward splat source depth into target view (quad mesh, z-buffer). out zt = 0 where empty
void splat(const CamT*s,int SW,int SH,const float*zs,const CamT*t,int TW,int TH,float*zt){
  memset(zt,0,sizeof(float)*TW*TH); float*U=malloc(sizeof(float)*3*SW*SH);
#pragma omp parallel for
  for(int j=0;j<SH;j++) for(int i=0;i<SW;i++){ double X[3],px,py; double z=zs[j*SW+i]; if(z>1e6) z=1e6; toworld(s,i+0.5,j+0.5,z,X); double w=tocam(t,X,&px,&py); float*u=U+3*(j*SW+i); u[0]=px;u[1]=py;u[2]=w; }
  for(int j=0;j<SH-1;j++) for(int i=0;i<SW-1;i++){
    float*a=U+3*(j*SW+i),*b=a+3,*c=a+3*SW,*d=c+3; float z0=fminf(fminf(a[2],b[2]),fminf(c[2],d[2])),z1=fmaxf(fmaxf(a[2],b[2]),fmaxf(c[2],d[2]));
    if(z1-z0>0.03f*z0) { // discontinuity: splat the 4 points alone
      if(a[0]>=0&&a[1]>=0){ int x=(int)a[0],y=(int)a[1]; if(x<TW&&y<TH){ float*q=zt+y*TW+x; if(*q==0||a[2]<*q) *q=a[2]; } } continue; }
    float x0=fminf(fminf(a[0],b[0]),fminf(c[0],d[0])),x1=fmaxf(fmaxf(a[0],b[0]),fmaxf(c[0],d[0])),y0=fminf(fminf(a[1],b[1]),fminf(c[1],d[1])),y1=fmaxf(fmaxf(a[1],b[1]),fmaxf(c[1],d[1]));
    int ix0=(int)ceilf(x0-0.5f),ix1=(int)floorf(x1-0.5f),iy0=(int)ceilf(y0-0.5f),iy1=(int)floorf(y1-0.5f); if(ix1<0||iy1<0||ix0>=TW||iy0>=TH) continue; if(ix1-ix0>12||iy1-iy0>12) continue;
    if(ix0<0) ix0=0; if(iy0<0) iy0=0; if(ix1>=TW) ix1=TW-1; if(iy1>=TH) iy1=TH-1; float zz=0.25f*(a[2]+b[2]+c[2]+d[2]);
    for(int y=iy0;y<=iy1;y++) for(int x=ix0;x<=ix1;x++){ float*q=zt+y*TW+x; if(*q==0||zz<*q) *q=zz; } }
  free(U);
}
// fill holes: propagate the farther neighbour
void fillz(float*z,int W,int H,int iters){ float*b=malloc(sizeof(float)*W*H); for(int k=0;k<iters;k++){ int n=0; memcpy(b,z,sizeof(float)*W*H);
#pragma omp parallel for reduction(+:n)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++) if(b[j*W+i]==0){ float m=0; for(int dj=-1;dj<=1;dj++) for(int di=-1;di<=1;di++){ int x=i+di,y=j+dj; if(x<0||y<0||x>=W||y>=H) continue; float v=b[y*W+x]; if(v>m) m=v; } if(m>0){ z[j*W+i]=m; n++; } }
  if(!n) break; } free(b); }
// gaps opened by the camera move belong to whatever is farthest around them: look out in 16 directions, keep the far ones
void fillfar(float*z,int W,int H,int R){ float*b=malloc(sizeof(float)*W*H); memcpy(b,z,sizeof(float)*W*H);
#pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++) if(b[j*W+i]==0){ float v[16],d[16],mx=0; int n=0;
    for(int k=0;k<16;k++){ float cx=cosf(k*0.392699f),sy=sinf(k*0.392699f); for(int r=1;r<=R;r++){ int x=(int)floorf(i+cx*r+0.5f),y=(int)floorf(j+sy*r+0.5f); if(x<0||y<0||x>=W||y>=H) break; float q=b[y*W+x]; if(q>0){ v[n]=q; d[n]=r; if(q>mx) mx=q; n++; break; } } }
    if(!n) continue; float a=0,w=0; for(int k=0;k<n;k++) if(v[k]>0.72f*mx){ float g=1.0f/(d[k]*d[k]); a+=g/v[k]; w+=g; } z[j*W+i]=w/a; }
  free(b); }
static inline void cr(float t,float*w){ float t2=t*t,t3=t2*t; w[0]=-0.5f*t3+t2-0.5f*t; w[1]=1.5f*t3-2.5f*t2+1; w[2]=-1.5f*t3+2*t2+0.5f*t; w[3]=0.5f*t3-0.5f*t2; }
static inline void samp(const float*im,int W,int H,float x,float y,float*o){ x-=0.5f;y-=0.5f; int xi=(int)floorf(x),yi=(int)floorf(y); float wx[4],wy[4]; cr(x-xi,wx); cr(y-yi,wy); float r=0,g=0,b=0,mn[3]={1e9,1e9,1e9},mx[3]={-1e9,-1e9,-1e9};
  for(int j=0;j<4;j++){ int yy=yi+j-1; yy=yy<0?0:yy>=H?H-1:yy; for(int i=0;i<4;i++){ int xx=xi+i-1; xx=xx<0?0:xx>=W?W-1:xx; const float*p=im+3*(yy*W+xx); float w=wx[i]*wy[j]; r+=w*p[0];g+=w*p[1];b+=w*p[2]; if((i==1||i==2)&&(j==1||j==2)) for(int c=0;c<3;c++){ if(p[c]<mn[c])mn[c]=p[c]; if(p[c]>mx[c])mx[c]=p[c]; } } }
  float v[3]={r,g,b}; for(int c=0;c<3;c++){ float e=0.15f*(mx[c]-mn[c]); o[c]=clampf(v[c],mn[c]-e,mx[c]+e); if(o[c]<0)o[c]=0; } }
static inline float bil(const float*z,int W,int H,float x,float y){ x-=0.5f;y-=0.5f; x=clampf(x,0,W-1.001f); y=clampf(y,0,H-1.001f); int xi=(int)x,yi=(int)y; float fx=x-xi,fy=y-yi; const float*p=z+yi*W+xi; return (p[0]*(1-fx)+p[1]*fx)*(1-fy)+(p[W]*(1-fx)+p[W+1]*fx)*fy; }
// blend n keyframes into the target. imgs: n*ng pointers (SW*SH*3). gains: ng*3. zt: n target depth maps; zs: n soft source depths.
void blend(int n,int ng,const CamT*sc,int SW,int SH,const float**imgs,const float**zs,const float**zn,const CamT*t,int TW,int TH,const float**zt,const float*wk,const float*gain,float fd,float ap,float*out){
#pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<TH;j++) for(int i=0;i<TW;i++){ float acc[3]={0,0,0},wa=0,fb[3]={0,0,0},wf=0,om=0;
    for(int k=0;k<n;k++){ if(wk[k]<=0) continue; float z=zt[k][j*TW+i]; if(z<=0) z=1e5; double X[3],px,py; toworld(t,i+0.5,j+0.5,z,X); double zz=tocam(&sc[k],X,&px,&py);
      float zk=bil(zs[k],SW,SH,px,py); double bx=sc[k].M[3]-t->M[3],by=sc[k].M[7]-t->M[7],bz=sc[k].M[11]-t->M[11]; float B=(float)sqrt(bx*bx+by*by+bz*bz); float F=(float)t->f;
      float coc=fminf(fabsf(1.0f/(float)zz-1.0f/fd),fabsf(1.0f/zk-1.0f/fd))*ap*F; float ep=fabsf(1.0f/zk-1.0f/(float)zz)*F*B, tl=1.5f+0.45f*coc; float v=1-sst(tl,tl*2.5f,ep); float zq=bil(zn[k],SW,SH,px,py); float cq=fabsf(1.0f/zq-1.0f/fd)*ap*F; float eq=(1.0f/zq-1.0f/(float)zz)*F*B; float occ=sst(1.5f,4.0f,eq)*(1-sst(3.0f,8.0f,cq)); if(occ>om) om=occ; v*=1-0.9995f*occ; float vf=0.0002f+0.015f*(1-occ)+(1-occ); { float bd=(float)fmin(fmin(px,SW-px),fmin(py,SH-py)); float wb=0.004f+0.996f*sst(0.5f,46.0f,bd); v*=wb; vf*=wb; } 
      float c[3]={0,0,0}; for(int g=0;g<ng;g++){ const float*G=gain+3*g; if(G[0]+G[1]+G[2]<=0) continue; float s[3]; samp(imgs[k*ng+g],SW,SH,px,py,s); for(int q=0;q<3;q++) c[q]+=G[q]*s[q]; }
      float w=wk[k]*v; for(int q=0;q<3;q++){ acc[q]+=w*c[q]; fb[q]+=wk[k]*vf*c[q]; } wa+=w; wf+=wk[k]*vf; }
    float*o=out+3*(j*TW+i); float m=sst(0.01f+(0.0004f-0.01f)*om,0.12f+(0.006f-0.12f)*om,wa); for(int q=0;q<3;q++) o[q]=(wa>1e-6f?acc[q]/wa:0)*m+fb[q]/(wf+1e-9f)*(1-m); }
}
// weighted sum of the light groups of one keyframe
void combine(int ng,const float**im,const float*G,int n,float*out){
#pragma omp parallel for
  for(int b=0;b<n;b+=4096){ int e=b+4096<n?b+4096:n; float*o=out+3*b; int m=(e-b)*3; for(int i=0;i<m;i++) o[i]=0;
    for(int g=0;g<ng;g++){ const float*p=im[g]+3*b; float r=G[3*g],q=G[3*g+1],u=G[3*g+2]; if(r+q+u<=0) continue; if(r==q&&q==u) for(int i=0;i<m;i++) o[i]+=r*p[i]; else for(int i=0;i<m;i+=3){ o[i]+=r*p[i]; o[i+1]+=q*p[i+1]; o[i+2]+=u*p[i+2]; } } } }
// one keyframe warped into the target: colour + validity (0..1) + occluded-by-something-sharp (0..1)
void warp1(int ng,const CamT*sc,int SW,int SH,const float**imgs,const float*zs,const float*zn,const float*zw,const CamT*t,int TW,int TH,const float*zt,const float*gain,float fd,float ap,float*col,float*val,float*vsoft){
  double bx=sc->M[3]-t->M[3],by=sc->M[7]-t->M[7],bz=sc->M[11]-t->M[11]; float B=(float)sqrt(bx*bx+by*by+bz*bz),F=(float)t->f;
#pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<TH;j++) for(int i=0;i<TW;i++){ float z=zt[j*TW+i]; if(z<=0) z=1e5; double X[3],px,py; toworld(t,i+0.5,j+0.5,z,X); double zz=tocam(sc,X,&px,&py);
    float zk=bil(zs,SW,SH,px,py),coc=fminf(fabsf(1.0f/(float)zz-1.0f/fd),fabsf(1.0f/zk-1.0f/fd))*ap*F,ep=fabsf(1.0f/zk-1.0f/(float)zz)*F*B,tl=1.5f+0.45f*coc,v=1-sst(tl,tl*2.5f,ep);
    float zq=bil(zn,SW,SH,px,py),cq=fabsf(1.0f/zq-1.0f/fd)*ap*F,eq=(1.0f/zq-1.0f/(float)zz)*F*B,occ=sst(1.5f,4.0f,eq)*(1-sst(3.0f,8.0f,cq)); v*=1-occ;
    float bd=(float)fmin(fmin(px,SW-px),fmin(py,SH-py)); v*=sst(0.5f,46.0f,bd)*0.999f+0.001f*(bd>-1);
    float c[3]={0,0,0}; for(int g=0;g<ng;g++){ const float*G=gain+3*g; if(G[0]+G[1]+G[2]<=0) continue; float s[3]; samp(imgs[g],SW,SH,px,py,s); for(int q=0;q<3;q++) c[q]+=G[q]*s[q]; }
    float*o=col+3*(j*TW+i); o[0]=c[0];o[1]=c[1];o[2]=c[2]; val[j*TW+i]=v; float ew=(1.0f/bil(zw,SW,SH,px,py)-1.0f/(float)zz)*F*B; vsoft[j*TW+i]=v*(1-sst(2.0f,6.0f,ew)); }
}
// a source pixel close to a blurred nearer object carries some of its colour: use it only when the other keyframe is no cleaner
void prefer(float*va,float*vb,const float*sa,const float*sb,int n){
#pragma omp parallel for
  for(int i=0;i<n;i++){ float t=fmaxf(sa[i],sb[i]),m=sst(0.15f,0.75f,t); va[i]=va[i]*(1-m)+sa[i]*m; vb[i]=vb[i]*(1-m)+sb[i]*m; } }
// A,B: warped keyframes; D: smooth estimate of A-B (so a patch seen by one keyframe only gets the colour the mix would have had). out + s = how trustworthy
void mix2(const float*A,const float*B,const float*va,const float*vb,const float*D,float wa,float wb,int n,float*out,float*s){
#pragma omp parallel for
  for(int i=0;i<n;i++){ float a=va[i],b=vb[i],ha=a+(1-a)*b,hb=b+(1-b)*a; const float*p=A+3*i,*q=B+3*i,*d=D+3*i; float*o=out+3*i; float t=a+b-a*b; s[i]=t; float ea=1/(ha+1e-6f),eb=1/(hb+1e-6f);
    for(int c=0;c<3;c++){ float x=(a*p[c]+(1-a)*b*clampf(q[c]+d[c],0.80f*q[c],1.25f*q[c]))*ea,y=(b*q[c]+(1-b)*a*clampf(p[c]-d[c],0.80f*p[c],1.25f*p[c]))*eb; float r=wa*x+wb*y; if(t<0.02f){ float m=t/0.02f; r=r*m+(wa*p[c]+wb*q[c])*(1-m); } o[c]=r<0?0:r; } }
}
// pixels no keyframe can see: average of the nearest visible pixels at the same depth or farther, 24 directions
void inpaint(float*im,const float*s,const float*z,int W,int H,int R){
  float*src=malloc(sizeof(float)*3*W*H); memcpy(src,im,sizeof(float)*3*W*H);
#pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++){ float v=s[j*W+i]; if(v>0.12f) continue; float z0=z[j*W+i],a[3]={0,0,0},wt=0;
    for(int k=0;k<24;k++){ float an=k*0.261799f,cx=cosf(an),sy=sinf(an); for(int r=1;r<=R;r++){ int x=(int)(i+cx*r+0.5f),y=(int)(j+sy*r+0.5f); if(x<0||y<0||x>=W||y>=H) break; int q=y*W+x; if(s[q]>0.25f&&z[q]>0.86f*z0){ // step a little further in, away from the antialiased rim
          int x2=(int)(i+cx*(r+2)+0.5f),y2=(int)(j+sy*(r+2)+0.5f); if(x2>=0&&y2>=0&&x2<W&&y2<H&&s[y2*W+x2]>0.25f&&z[y2*W+x2]>0.86f*z0) q=y2*W+x2; float w=1.0f/(r*r+2.0f); for(int c=0;c<3;c++) a[c]+=w*src[3*q+c]; wt+=w; break; } } }
    if(wt>0){ float m=1-sst(0.02f,0.12f,v); for(int c=0;c<3;c++) im[3*(j*W+i)+c]=src[3*(j*W+i)+c]*(1-m)+a[c]/wt*m; } }
  free(src);
}
// ---- foreground layer (premultiplied rgb + alpha). depth 0 = nothing there
void splatf(const CamT*s,int SW,int SH,const float*zs,const CamT*t,int TW,int TH,float*zt){
  float*U=malloc(sizeof(float)*3*SW*SH);
#pragma omp parallel for
  for(int j=0;j<SH;j++) for(int i=0;i<SW;i++){ float*u=U+3*(j*SW+i); double z=zs[j*SW+i]; if(z<=0){ u[2]=0; continue; } double X[3],px,py; toworld(s,i+0.5,j+0.5,z,X); double w=tocam(t,X,&px,&py); u[0]=px;u[1]=py;u[2]=w; }
  for(int j=0;j<SH-1;j++) for(int i=0;i<SW-1;i++){ float*a=U+3*(j*SW+i),*b=a+3,*c=a+3*SW,*d=c+3; int full=a[2]>0&&b[2]>0&&c[2]>0&&d[2]>0; float z0=0,z1=0; if(full){ z0=fminf(fminf(a[2],b[2]),fminf(c[2],d[2])); z1=fmaxf(fmaxf(a[2],b[2]),fmaxf(c[2],d[2])); }
    if(!full||z1-z0>0.03f*z0){ if(a[2]>0&&a[0]>=0&&a[1]>=0){ int x=(int)a[0],y=(int)a[1]; if(x<TW&&y<TH){ float*q=zt+y*TW+x; if(*q==0||a[2]<*q) *q=a[2]; } } continue; }
    float x0=fminf(fminf(a[0],b[0]),fminf(c[0],d[0])),x1=fmaxf(fmaxf(a[0],b[0]),fmaxf(c[0],d[0])),y0=fminf(fminf(a[1],b[1]),fminf(c[1],d[1])),y1=fmaxf(fmaxf(a[1],b[1]),fmaxf(c[1],d[1]));
    int ix0=(int)ceilf(x0-0.5f),ix1=(int)floorf(x1-0.5f),iy0=(int)ceilf(y0-0.5f),iy1=(int)floorf(y1-0.5f); if(ix1<0||iy1<0||ix0>=TW||iy0>=TH) continue; if(ix1-ix0>12||iy1-iy0>12) continue; if(ix0<0) ix0=0; if(iy0<0) iy0=0; if(ix1>=TW) ix1=TW-1; if(iy1>=TH) iy1=TH-1; float zz=0.25f*(a[2]+b[2]+c[2]+d[2]);
    for(int y=iy0;y<=iy1;y++) for(int x=ix0;x<=ix1;x++){ float*q=zt+y*TW+x; if(*q==0||zz<*q) *q=zz; } }
  free(U); }
static inline void samp4(const float*im,int W,int H,float x,float y,float*o){ x-=0.5f;y-=0.5f; int xi=(int)floorf(x),yi=(int)floorf(y); float wx[4],wy[4]; cr(x-xi,wx); cr(y-yi,wy); float v[4]={0,0,0,0},mn[4]={1e9,1e9,1e9,1e9},mx[4]={-1e9,-1e9,-1e9,-1e9};
  for(int j=0;j<4;j++){ int yy=yi+j-1; yy=yy<0?0:yy>=H?H-1:yy; for(int i=0;i<4;i++){ int xx=xi+i-1; xx=xx<0?0:xx>=W?W-1:xx; const float*p=im+4*(yy*W+xx); float w=wx[i]*wy[j]; for(int c=0;c<4;c++) v[c]+=w*p[c]; if((i==1||i==2)&&(j==1||j==2)) for(int c=0;c<4;c++){ if(p[c]<mn[c])mn[c]=p[c]; if(p[c]>mx[c])mx[c]=p[c]; } } }
  for(int c=0;c<4;c++) o[c]=clampf(v[c],mn[c],mx[c]); }
// n keyframes of the foreground over bg
void over(int n,const CamT*sc,int SW,int SH,const float**im,const float**zs,const float*wk,const CamT*t,int TW,int TH,const float*zt,float fd,float ap,float*bg,float*aout){
  float F=(float)t->f,B[4]; for(int k=0;k<n;k++){ double bx=sc[k].M[3]-t->M[3],by=sc[k].M[7]-t->M[7],bz=sc[k].M[11]-t->M[11]; B[k]=(float)sqrt(bx*bx+by*by+bz*bz); }
#pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<TH;j++) for(int i=0;i<TW;i++){ float z=zt[j*TW+i]; aout[j*TW+i]=0; if(z<=0) continue; double X[3],px,py; toworld(t,i+0.5,j+0.5,z,X); float a[4]={0,0,0,0},b[4]={0,0,0,0},wa=0,wb=0;
    for(int k=0;k<n;k++){ if(wk[k]<=0) continue; double zz=tocam(&sc[k],X,&px,&py); if(px<-2||py<-2||px>SW+2||py>SH+2) continue; int xi=(int)px,yi=(int)py; xi=xi<0?0:xi>=SW?SW-1:xi; yi=yi<0?0:yi>=SH?SH-1:yi; float zk=zs[k][yi*SW+xi],v=0.0f;
      if(zk>0){ float coc=fminf(fabsf(1.0f/(float)zz-1.0f/fd),fabsf(1.0f/zk-1.0f/fd))*ap*F,ep=fabsf(1.0f/zk-1.0f/(float)zz)*F*B[k],tl=1.5f+0.45f*coc; v=1-sst(tl,tl*2.5f,ep); } float bd=(float)fmin(fmin(px,SW-px),fmin(py,SH-py)); v*=0.02f+0.98f*sst(0.5f,40.0f,bd);
      float s[4]; samp4(im[k],SW,SH,px,py,s); float w=wk[k]*v; for(int c=0;c<4;c++){ a[c]+=w*s[c]; b[c]+=wk[k]*s[c]; } wa+=w; wb+=wk[k]; }
    if(wb<=0) continue; float m=sst(0.0005f,0.01f,wa); float al=0; for(int c=0;c<4;c++){ float x=(wa>1e-7f?a[c]/wa:0)*m+b[c]/wb*(1-m); a[c]=x<0?0:x; } al=a[3]>1?1:a[3]; float*o=bg+3*(j*TW+i); for(int c=0;c<3;c++) o[c]=o[c]*(1-al)+a[c]; aout[j*TW+i]=al; }
}
// AgX-like film curve, float linear -> uint8 rgb, with exposure per channel, contrast, saturation, dither
void tone(const float*in,int W,int H,const float*ex,float con,float sat,const float*vig,int seed,uint8_t*o){
  static float L[4097]; 
#pragma omp critical
  { for(int i=0;i<=4096;i++){ float v=i/4096.f,v2=v*v,v4=v2*v2; float y=15.5f*v4*v2-40.14f*v4*v+31.96f*v4-6.868f*v2*v+0.4298f*v2+0.1191f*v-0.00232f; L[i]=powf(y<0?0:y,con); } }
#pragma omp parallel for
  for(int j=0;j<H;j++) for(int i=0;i<W;i++){ const float*p=in+3*(j*W+i); float g=vig?vig[j*W+i]:1; float r=p[0]*ex[0]*g,gg=p[1]*ex[1]*g,b=p[2]*ex[2]*g; if(r<0)r=0;if(gg<0)gg=0;if(b<0)b=0;
    float a[3]={0.842479062f*r+0.0784336f*gg+0.0792237451f*b,0.0423282422f*r+0.8784686365f*gg+0.0791661275f*b,0.0423756549f*r+0.0784336f*gg+0.879142974f*b}; 
    for(int c=0;c<3;c++){ float v=(log2f(a[c]+1e-10f)+12.47393f)/(16.5f); v=clampf(v,0,1)*4096; int q=(int)v; if(q>4095)q=4095; a[c]=L[q]+(L[q+1]-L[q])*(v-q); }
    float l=0.2126f*a[0]+0.7152f*a[1]+0.0722f*a[2]; for(int c=0;c<3;c++) a[c]=l+(a[c]-l)*sat;
    float R=1.196879f*a[0]-0.0980208811f*a[1]-0.0990297441f*a[2],G=-0.0528968518f*a[0]+1.15190313f*a[1]-0.0989611768f*a[2],B=-0.0529716355f*a[0]-0.0980434501f*a[1]+1.151073673f*a[2];
    float d=hsh(i,j,seed)-0.5f; uint8_t*q=o+3*(j*W+i); q[0]=(uint8_t)clampf(R*255+0.5f+d,0,255); q[1]=(uint8_t)clampf(G*255+0.5f+d,0,255); q[2]=(uint8_t)clampf(B*255+0.5f+d,0,255); }
}
