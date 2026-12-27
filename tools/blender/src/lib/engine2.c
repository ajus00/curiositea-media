// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC engine2.c -o libengine2.so -lm
#include "/home/claude/work/match/lib/engine.c"
static inline void xf(const double*T,double*X){ double a=X[0],b=X[1],c=X[2]; X[0]=T[0]*a+T[1]*b+T[2]*c+T[3]; X[1]=T[4]*a+T[5]*b+T[6]*c+T[7]; X[2]=T[8]*a+T[9]*b+T[10]*c+T[11]; }
// depth + object id of keyframe s, every object moved from its pose there to its pose at the target time (T: nid x 12), z-buffered into the target
void splat_id(const CamT*s,int SW,int SH,const float*zs,const uint8_t*id,const uint8_t*ramp,const double*T,const CamT*t,int TW,int TH,float*zt,uint8_t*it){
  float*U=malloc(sizeof(float)*3*SW*SH);
#pragma omp parallel for
  for(int j=0;j<SH;j++) for(int i=0;i<SW;i++){ double X[3],px,py; double z=zs[j*SW+i]; if(z>1e6) z=1e6; toworld(s,i+0.5,j+0.5,z,X); int d=id[j*SW+i]; if(d) xf(T+12*d,X); double w=tocam(t,X,&px,&py); float*u=U+3*(j*SW+i); if(w<1e-2||px<-1e6||px>1e6||py<-1e6||py>1e6){ u[0]=u[1]=-1e6f; u[2]=1e6f; continue; } u[0]=px;u[1]=py;u[2]=w; }
#define PUT(x,y,zz,d) { float*q=zt+(y)*TW+(x); if(*q==0||(zz)<*q){ *q=(zz); it[(y)*TW+(x)]=(d); } }
  for(int j=0;j<SH-1;j++) for(int i=0;i<SW-1;i++){ int p=j*SW+i; float*a=U+3*p,*b=a+3,*c=a+3*SW,*d=c+3; float z0=fminf(fminf(a[2],b[2]),fminf(c[2],d[2])),z1=fmaxf(fmaxf(a[2],b[2]),fmaxf(c[2],d[2])); int e=id[p]; int same=e==id[p+1]&&e==id[p+SW]&&e==id[p+SW+1];
    int rq=ramp&&ramp[p]&&ramp[p+1]&&ramp[p+SW]&&ramp[p+SW+1];   /* inside the soft edge of a blurred object: always a closed surface */ if(!same||(z1-z0>0.03f*z0&&!rq)){ if(a[0]>=0&&a[1]>=0){ int x=(int)a[0],y=(int)a[1]; if(x<TW&&y<TH) PUT(x,y,a[2],e) } continue; }
    float x0=fminf(fminf(a[0],b[0]),fminf(c[0],d[0])),x1=fmaxf(fmaxf(a[0],b[0]),fmaxf(c[0],d[0])),y0=fminf(fminf(a[1],b[1]),fminf(c[1],d[1])),y1=fmaxf(fmaxf(a[1],b[1]),fmaxf(c[1],d[1]));
    int ix0=(int)ceilf(x0-0.5f),ix1=(int)floorf(x1-0.5f),iy0=(int)ceilf(y0-0.5f),iy1=(int)floorf(y1-0.5f); if(ix1<0||iy1<0||ix0>=TW||iy0>=TH) continue; if(ix1-ix0>12||iy1-iy0>12) continue; if(ix0<0) ix0=0; if(iy0<0) iy0=0; if(ix1>=TW) ix1=TW-1; if(iy1>=TH) iy1=TH-1; float zz=0.25f*(a[2]+b[2]+c[2]+d[2]);
    for(int y=iy0;y<=iy1;y++) for(int x=ix0;x<=ix1;x++) PUT(x,y,zz,e) }
  free(U); }
// target -> keyframe lookup with per-object motion. T: pose at target -> pose at keyframe
void warp_id(const CamT*sc,int SW,int SH,const float*im,const float*zs,const uint8_t*ids,const double*T,const CamT*t,int TW,int TH,const float*zt,const uint8_t*it,const float*ns,const float*nt,float fd,float ap,float*col,float*val,float*pxy,const uint8_t*mv,int nid,const uint8_t*ramp,const float*fs,const float*ft){
  double bx=sc->M[3]-t->M[3],by=sc->M[7]-t->M[7],bz=sc->M[11]-t->M[11]; float B0=(float)sqrt(bx*bx+by*by+bz*bz),F=(float)t->f;
#pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<TH;j++) for(int i=0;i<TW;i++){ int q=j*TW+i; float z=zt[q]; if(z<=0) z=1e5; double X[3],px,py; toworld(t,i+0.5,j+0.5,z,X); int d=it[q]; if(d) xf(T+12*d,X); double zz=tocam(sc,X,&px,&py); if(zz<0.02*z||zz<1e-2||px<-4.0*SW||px>5.0*SW||py<-4.0*SH||py>5.0*SH){ col[3*q]=col[3*q+1]=col[3*q+2]=0; val[q]=0; if(pxy){pxy[2*q]=pxy[2*q+1]=0;} continue; } float B=fmaxf(B0,0.02f*(float)zz);
    int xi=(int)floor(px),yi=(int)floor(py); int in=xi>=1&&yi>=1&&xi<SW-1&&yi<SH-1; xi=xi<0?0:xi>=SW?SW-1:xi; yi=yi<0?0:yi>=SH?SH-1:yi;
    float best=1e9f,near=1e9f; for(int a=-1;a<=1;a++) for(int b=-1;b<=1;b++){ int x=xi+b,y=yi+a; if(x<0||y<0||x>=SW||y>=SH) continue; float zk=zs[y*SW+x]; if(zk<near) near=zk; float e=fabsf(1.0f/zk-1.0f/(float)zz)*F*B; { int ie=ids[y*SW+x]; if(ie!=d&&!(mv&&d<nid&&ie<nid&&!mv[d*nid+ie])) e+=40.0f; } if(e<best) best=e; }
    float zc=zs[yi*SW+xi],coc=fminf(fabsf(1.0f/(float)zz-1.0f/fd),fabsf(1.0f/zc-1.0f/fd))*ap*F,tl=1.3f+0.40f*coc,v=1-sst(tl,tl*2.5f,best); 
    float v0=v; near=ns[yi*SW+xi]; float cq=fabsf(1.0f/near-1.0f/fd)*ap*F,eq=(1.0f/near-1.0f/(float)zz)*F*B,occ=sst(1.2f,3.5f,eq)*(1-sst(3.0f,8.0f,cq)); float et=(1.0f/nt[q]-1.0f/z)*F*B,oct=sst(0.40f,0.75f,et/fmaxf(eq,1e-4f)); v*=1-0.985f*occ*(1-oct); { float ec=(1.0f/zc-1.0f/(float)zz)*F*B; v*=1-0.90f*sst(1.2f,3.5f,eq)*(1-sst(3.0f,8.0f,cq))*sst(0.35f,0.70f,ec/fmaxf(eq,1e-4f)); }
    if(ramp&&ramp[yi*SW+xi]){ v=v0; if(v<0.999f){ float lo=1e30f,hi=0; for(int a=-2;a<=2;a++) for(int b=-2;b<=2;b++){ int x=xi+b,y=yi+a; if(x<0||y<0||x>=SW||y>=SH||ids[y*SW+x]!=d) continue; float k=zs[y*SW+x]; if(k<lo) lo=k; if(k>hi) hi=k; } if(zz>=0.98*lo&&zz<=1.02*hi){ float tr=1-sst(5.0f,14.0f,(1.0f/lo-1.0f/hi)*F*B); if(tr>v) v=tr; } } }   /* not where near and far have moved well apart: that would leave flakes of a roof in the sky */   /* soft edge of a blurred object: neighbours at another depth are part of the same blur, not something in front */
    if(fs&&ft){ float a=fs[yi*SW+xi]/(float)zz,b=ft[q]/z; if(a>1.15f&&b<1.12f) v*=1-0.97f*sst(1.15f,1.45f,a); }   /* was at the border of something with a far, maybe bright, background there, but is not at a border here */
    float bd=(float)fmin(fmin(px,SW-px),fmin(py,SH-py)); v*=in?sst(0.5f,10.0f,bd)*0.999f+0.001f:0.001f;
    if(mv&&in&&d<nid){ /* never read the colour of a thing that moves differently: step to the closest pixel of the right thing */
      int bx0=(int)floor(px-0.5),by0=(int)floor(py-0.5),mix=0; for(int a=0;a<2;a++) for(int b=0;b<2;b++){ int x=bx0+b,y=by0+a; if(x<0||y<0||x>=SW||y>=SH) continue; int e=ids[y*SW+x]; if(e!=d&&e<nid&&mv[d*nid+e]) mix=1; }
      if(mix){ float bd2=1e9f; int fx=-1,fy=-1; for(int a=-2;a<=2;a++) for(int b=-2;b<=2;b++){ int x=xi+b,y=yi+a; if(x<0||y<0||x>=SW||y>=SH||ids[y*SW+x]!=d) continue; float e=fabsf(1.0f/zs[y*SW+x]-1.0f/(float)zz)*F*B; if(e>tl*2.5f) continue; float dx=(float)(x+0.5-px),dy=(float)(y+0.5-py),r2=dx*dx+dy*dy; if(r2<bd2){ bd2=r2; fx=x; fy=y; } }
        if(fx>=0){ px=fx+0.5; py=fy+0.5; v*=0.25f; } else v*=0.02f; } }
    samp(im,SW,SH,px,py,col+3*q); val[q]=v; if(pxy){ pxy[2*q]=(float)px; pxy[2*q+1]=(float)py; } } }
// motion blur (pixels per shutter). own: velocity of the pixel, dom: strongest velocity close by. a moving thing smears past its outline, what stands still keeps its colour
static inline void bil3(const float*im,int W,int H,float x,float y,float*o){ x=clampf(x,0,W-1.001f);y=clampf(y,0,H-1.001f);int xi=(int)x,yi=(int)y;float fx=x-xi,fy=y-yi;const float*p=im+3*(yi*W+xi);for(int c=0;c<3;c++) o[c]=(p[c]*(1-fx)+p[3+c]*fx)*(1-fy)+(p[3*W+c]*(1-fx)+p[3*W+3+c]*fx)*fy; }
// bg (optional): the picture without the moving thing. what shows through its smeared outline is then the background at that very place, not background colour dragged along
void vblur2(const float*im,const float*own,const float*dom,int W,int H,int nmax,float*out,const float*bg,const uint8_t*id){
#pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++){ int q=j*W+i; float u=dom[2*q],v=dom[2*q+1],ou=own[2*q],ov=own[2*q+1]; float md=sqrtf(u*u+v*v),mo=sqrtf(ou*ou+ov*ov); float*o=out+3*q; if(mo*1.25f>md){u=ou;v=ov;md=mo;} if(md<0.7f){ memcpy(o,im+3*q,12); continue; }
    int n=(int)(md/1.25f)+5; if(n>nmax) n=nmax; int stat=mo<0.5f*md; float a[3]={0,0,0},c0[3]={im[3*q],im[3*q+1],im[3*q+2]}; float h=hsh(i,j,3)-0.5f; int through=bg&&!stat;
    for(int k=0;k<n;k++){ float s=(k+0.5f+0.5f*h)/n-0.5f,x=i+u*s,y=j+v*s; if(through){ int xi=(int)(x+0.5f),yi=(int)(y+0.5f); if(xi>=0&&yi>=0&&xi<W&&yi<H){ const float*w=own+2*(yi*W+xi); if(id[yi*W+xi]==0&&w[0]*w[0]+w[1]*w[1]<0.25f*md*md){ a[0]+=bg[3*q];a[1]+=bg[3*q+1];a[2]+=bg[3*q+2]; continue; } } } if(stat){ int xi=(int)(x+0.5f),yi=(int)(y+0.5f); if(xi<0||yi<0||xi>=W||yi>=H){ a[0]+=c0[0];a[1]+=c0[1];a[2]+=c0[2]; continue; } const float*w=own+2*(yi*W+xi); if(w[0]*w[0]+w[1]*w[1]<0.25f*md*md){ a[0]+=c0[0];a[1]+=c0[1];a[2]+=c0[2]; continue; } }
      float p[3]; bil3(im,W,H,x,y,p); a[0]+=p[0];a[1]+=p[1];a[2]+=p[2]; }
    for(int c=0;c<3;c++) o[c]=a[c]/n; } }

// hairline gaps (1-3 px) that open where neighbouring pixels of a depth ramp move apart: bridge them from the two sides instead of looking through them
void cracks(float*z,uint8_t*id,int W,int H,int reach){
  float*b=malloc(sizeof(float)*W*H); uint8_t*d=malloc(W*H); memcpy(b,z,sizeof(float)*W*H); memcpy(d,id,W*H); static const int DX[4]={1,0,1,1},DY[4]={0,1,1,-1};
#pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++) if(b[j*W+i]==0){ float br=1e9f,bz=0; int bd=0;
    for(int k=0;k<4;k++){ float v[2]={0,0}; int e[2]={0,0},g=0; for(int s=0;s<2;s++) for(int r=1;r<=reach;r++){ int x=i+(s?-r:r)*DX[k],y=j+(s?-r:r)*DY[k]; if(x<0||y<0||x>=W||y>=H) break; float q=b[y*W+x]; if(q>0){ v[s]=q; e[s]=d[y*W+x]; g+=r; break; } }
      if(v[0]<=0||v[1]<=0||g>reach+1) continue; float hi=v[0]>v[1]?v[0]:v[1],lo=v[0]>v[1]?v[1]:v[0],ra=hi/lo+0.02f*g; if(ra<br){ br=ra; if(hi<1.35f*lo){ bz=2.0f/(1.0f/v[0]+1.0f/v[1]); bd=e[0]; } else { bz=hi; bd=v[0]>v[1]?e[0]:e[1]; } } }
    if(bz>0){ z[j*W+i]=bz; id[j*W+i]=(uint8_t)bd; } }
  free(b); free(d); }

// colour of pixels that sit on the border between two things that move differently is a mix of both. replace it by the colour a little further inside the same thing (keyframe image, done once)
// mv[d*nid+e]=1: d and e move against each other
void clean_edges(const float*im,const uint8_t*id,int W,int H,const uint8_t*mv,int nid,int R,float*o){
  memcpy(o,im,sizeof(float)*3*W*H);
#pragma omp parallel for schedule(dynamic,8)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++){ int d=id[j*W+i],oth=0,sn=0; float sx=0,sy=0;
    for(int a=-R;a<=R;a++) for(int b=-R;b<=R;b++){ if(a*a+b*b>R*R+1) continue; int x=i+b,y=j+a; if(x<0||y<0||x>=W||y>=H) continue; int e=id[y*W+x]; if(e==d){ sx+=b; sy+=a; sn++; } else if(d<nid&&e<nid&&mv[d*nid+e]) oth++; }
    if(!oth||sn<4) continue; float l=sqrtf(sx*sx+sy*sy); if(l<1e-3f) continue; sx/=l; sy/=l; int done=0;
    for(int t=1;t<=R+3&&!done;t++){ int x=(int)lroundf(i+sx*t),y=(int)lroundf(j+sy*t); if(x<1||y<1||x>=W-1||y>=H-1) break; int ok=1; for(int a=-1;a<=1&&ok;a++) for(int b=-1;b<=1;b++) if(id[(y+a)*W+x+b]!=d){ ok=0; break; }
      if(ok){ float c[3]={0,0,0}; for(int a=-1;a<=1;a++) for(int b=-1;b<=1;b++){ const float*q=im+3*((y+a)*W+x+b); float w=(a?1:2)*(b?1:2)/16.0f; c[0]+=w*q[0]; c[1]+=w*q[1]; c[2]+=w*q[2]; } memcpy(o+3*(j*W+i),c,12); done=1; } } } }
// smooth the hard border that is left between them in the finished frame
void edge_aa(float*im,const uint8_t*id,int W,int H,const uint8_t*mv,int nid){
  float*o=malloc(sizeof(float)*3*W*H); memcpy(o,im,sizeof(float)*3*W*H);
#pragma omp parallel for schedule(dynamic,8)
  for(int j=1;j<H-1;j++) for(int i=1;i<W-1;i++){ int d=id[j*W+i],h=0; for(int a=-1;a<=1&&!h;a++) for(int b=-1;b<=1;b++){ int e=id[(j+a)*W+i+b]; if(e!=d&&d<nid&&e<nid&&mv[d*nid+e]){ h=1; break; } }
    if(!h) continue; float c[3]={0,0,0}; for(int a=-1;a<=1;a++) for(int b=-1;b<=1;b++){ const float*q=im+3*((j+a)*W+i+b); float w=(a?1:2)*(b?1:2)/16.0f; c[0]+=w*q[0]; c[1]+=w*q[1]; c[2]+=w*q[2]; } memcpy(o+3*(j*W+i),c,12); }
  memcpy(im,o,sizeof(float)*3*W*H); free(o); }
