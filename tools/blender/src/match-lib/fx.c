// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC fx.c -o libfx.so -lm
#include "noise.h"
#include <string.h>
static inline float n1(float t,int s){ return vn(t,0.5f*s,s)*2-1; }
// small diffusion flame, light summed along the line of sight. (x0,y0)=base point, S=pixels per flame height unit, angle = lean
void flame(float*buf,int W,int H,float x0,float y0,float hh,float ww,float t,float power,float turb,float flare,float blue,int seed,float*mask){
  float puff=0.5f+0.5f*n1(t*9.0f,seed+1), slow=n1(t*2.1f,seed+2), sw=n1(t*1.55f,seed+3)*0.75f+n1(t*3.7f,seed+4)*0.25f; float h=hh*(1+0.055f*slow+0.05f*(puff-0.5f)); 
  int X0=(int)(x0-ww*2.2f-hh*0.35f),X1=(int)(x0+ww*2.2f+hh*0.35f),Y0=(int)(y0-h*1.25f),Y1=(int)(y0+hh*0.16f); if(X0<0)X0=0; if(Y0<0)Y0=0; if(X1>W)X1=W; if(Y1>H)Y1=H;
#pragma omp parallel for schedule(dynamic,8)
  for(int j=Y0;j<Y1;j++) for(int i=X0;i<X1;i++){
    float v=(y0-(j+0.5f))/h; // 0 base, 1 tip
    float wx=0,wy=0; if(turb>0){ float q=clampf(v+0.15f,0,1.4f); wx=turb*ww*q*((fbm(i*0.9f/ww+3.1f,(j+t*hh*3.2f)*0.9f/ww,3,seed+7)-0.5f)*2.2f); wy=turb*0.10f*((fbm(i*0.7f/ww-5.f,(j+t*hh*3.0f)*0.7f/ww,3,seed+9)-0.5f)*2.f); }
    v+=wy; if(v<-0.12f||v>1.12f) continue; float vc=clampf(v,0.0f,1.0f);
    float cx=x0+ww*(sw*0.85f*powf(vc,1.7f)+0.16f*sinf(vc*5.2f-t*11.f+seed)*vc*vc)+wx; float bulge=1+0.07f*sinf(vc*7.5f-t*17.0f+seed*1.7f)*vc;
    float R=ww*0.5f*bulge*(1.0f+0.05f*(puff-0.5f)); float y2=v+0.085f; float pr; if(y2<=0) continue; { float a=clampf(y2/0.36f,0,1); float up=0.30f*sqrtf(a*(2-a))+0.70f*powf(sinf(a*1.5708f),0.72f); float dn=v>0.28f?1-powf((v-0.28f)/0.74f,1.55f):1; if(dn<=0) continue; pr=up*powf(dn,0.92f); } R*=pr; if(R<0.5f) continue;
    float x=((i+0.5f)-cx)/R; float ax=fabsf(x); if(ax>1.6f) continue;
    float lum=0,core=0; for(int k=0;k<10;k++){ float s=(k+0.5f)/10*1.35f; float r=sqrtf(x*x+s*s); lum+=expf(-(r-0.55f)*(r-0.55f)/(0.30f*0.30f))*(r<1.25f?1:0); core+=expf(-(r-0.95f)*(r-0.95f)/(0.10f*0.10f)); } lum*=0.135f; core*=0.135f;
    float S=sst(0.02f,0.34f,v)*(1-0.55f*sst(0.80f,1.04f,v)); float dark=1-0.72f*expf(-((v-0.10f)*(v-0.10f))/(0.115f*0.115f)-x*x/(0.55f*0.55f)); S*=dark;
    float I=power*lum*S*(1+0.10f*slow+0.10f*(puff-0.5f)); float e=sst(0.35f,1.15f,ax); // edges redder
    float hot=clampf(flare,0,3); float r_=1.0f,g_=mixf(0.505f,0.25f,e),b_=mixf(0.105f,0.028f,e); g_=mixf(g_,0.80f,hot*0.30f); b_=mixf(b_,0.52f,hot*0.30f); g_*=1-0.16f*sst(0.6f,1.0f,v);
    float bl=0.11f*blue*core*(1-sst(0.02f,0.34f,v))*sst(-0.085f,0.06f,v);
    float*p=buf+3*(j*W+i); p[0]+=I*r_*(1+hot)+bl*0.10f; p[1]+=I*g_*(1+hot)+bl*0.22f; p[2]+=I*b_*(1+hot)+bl*0.95f; if(mask){ float m=clampf(lum*S*1.1f,0,0.55f); if(m>mask[j*W+i]) mask[j*W+i]=m; }
  }}
// additive soft streaks (sparks): n x (x0,y0,x1,y1,r,R,G,B)
void streaks(float*buf,int W,int H,const float*s,int n){ for(int k=0;k<n;k++){ const float*q=s+8*k; float r=q[4],m=r*2.2f+1.5f; int X0=(int)(fminf(q[0],q[2])-m),X1=(int)(fmaxf(q[0],q[2])+m)+1,Y0=(int)(fminf(q[1],q[3])-m),Y1=(int)(fmaxf(q[1],q[3])+m)+1; if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>W)X1=W;if(Y1>H)Y1=H; float dx=q[2]-q[0],dy=q[3]-q[1],L=dx*dx+dy*dy+1e-6f;
  for(int j=Y0;j<Y1;j++) for(int i=X0;i<X1;i++){ float px=i+0.5f-q[0],py=j+0.5f-q[1]; float t=clampf((px*dx+py*dy)/L,0,1); float ex=px-t*dx,ey=py-t*dy; float d=sqrtf(ex*ex+ey*ey); float a=1-sst(r*0.55f,r*1.25f+0.9f,d); a+=0.12f*expf(-d/(r*1.1f)); if(a<=0.002f) continue; a*=L<1.0f?1.0f:0.35f+0.65f*t; float*p=buf+3*(j*W+i); p[0]+=a*q[5];p[1]+=a*q[6];p[2]+=a*q[7]; } } }
// shaded grains drawn back to front: n x (x,y,r,blur,R,G,B,alpha,seed)
void grains(float*buf,int W,int H,const float*s,int n,const float*L){ for(int k=0;k<n;k++){ const float*q=s+9*k; float r=q[2],b=q[3]+0.8f,m=r+b+1; int X0=(int)(q[0]-m),X1=(int)(q[0]+m)+1,Y0=(int)(q[1]-m),Y1=(int)(q[1]+m)+1; if(X1<0||Y1<0||X0>=W||Y0>=H) continue; if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>W)X1=W;if(Y1>H)Y1=H; float cov=r*r/((r+b*0.5f)*(r+b*0.5f)); if(cov>1)cov=1; float an=q[8]*6.28f;
  for(int j=Y0;j<Y1;j++) for(int i=X0;i<X1;i++){ float x=(i+0.5f-q[0]),y=(j+0.5f-q[1]); float th=atan2f(y,x); float rr=r*(1+0.13f*sinf(th*2+an*3.1f)+0.07f*sinf(th*3+an*5.3f)+0.045f*sinf(th*5+an*2.3f)); float d=sqrtf(x*x+y*y); float a=(1-sst(rr-b*0.6f,rr+b*0.6f,d))*q[7]*cov; if(a<=0.003f) continue; float nx=x/(rr+1e-3f),ny=y/(rr+1e-3f); float nn=nx*nx+ny*ny; float nz=sqrtf(fmaxf(0.02f,1-nn)); float l=nx*L[0]-ny*L[1]+nz*L[2]; l=0.30f+0.95f*fmaxf(0,l); float*p=buf+3*(j*W+i); for(int c=0;c<3;c++) p[c]=p[c]*(1-a)+q[4+c]*l*a; } } }
// smoke: 2D stable fluid (semi-Lagrangian + vorticity), density on a finer grid
typedef struct{int w,h,k; float*u,*v,*u0,*v0,*p,*d,*c,*c0,*t,*t0;} Sm;
Sm*sm_new(int w,int h,int k){ Sm*s=calloc(1,sizeof(Sm)); s->w=w;s->h=h;s->k=k; int n=w*h; s->u=calloc(n,4);s->v=calloc(n,4);s->u0=calloc(n,4);s->v0=calloc(n,4);s->p=calloc(n,4);s->d=calloc(n,4);s->t=calloc(n,4);s->t0=calloc(n,4);s->c=calloc(n*k*k,4);s->c0=calloc(n*k*k,4);return s;}
static inline float bs(const float*a,int w,int h,float x,float y){ x=clampf(x,0,w-1.001f);y=clampf(y,0,h-1.001f);int i=(int)x,j=(int)y;float fx=x-i,fy=y-j;const float*p=a+j*w+i;return (p[0]*(1-fx)+p[1]*fx)*(1-fy)+(p[w]*(1-fx)+p[w+1]*fx)*fy;}
static inline float bc(const float*a,int w,int h,float x,float y){ x=clampf(x,1,w-2.001f);y=clampf(y,1,h-2.001f);int i=(int)x,j=(int)y;float fx=x-i,fy=y-j,wx[4],wy[4];float f=fx,f2=f*f,f3=f2*f;wx[0]=-0.5f*f3+f2-0.5f*f;wx[1]=1.5f*f3-2.5f*f2+1;wx[2]=-1.5f*f3+2*f2+0.5f*f;wx[3]=0.5f*f3-0.5f*f2;f=fy;f2=f*f;f3=f2*f;wy[0]=-0.5f*f3+f2-0.5f*f;wy[1]=1.5f*f3-2.5f*f2+1;wy[2]=-1.5f*f3+2*f2+0.5f*f;wy[3]=0.5f*f3-0.5f*f2;float r=0;for(int q=0;q<4;q++)for(int p=0;p<4;p++)r+=a[(j+q-1)*w+i+p-1]*wx[p]*wy[q];float m0=a[j*w+i],m1=a[j*w+i+1],m2=a[(j+1)*w+i],m3=a[(j+1)*w+i+1];float lo=fminf(fminf(m0,m1),fminf(m2,m3)),hi=fmaxf(fmaxf(m0,m1),fmaxf(m2,m3));return clampf(r,lo,hi);}
// sources: n x (x,y,r,density,heat,vx) in coarse cells. y down. 
void sm_step(Sm*s,float dt,const float*src,int n,float buoy,float vort,float decay,float amb,float time,int seed){ int w=s->w,h=s->h,k=s->k,W=w*k,H=h*k; float*u=s->u,*v=s->v;
  for(int q=0;q<n;q++){const float*g=src+6*q; for(int j=(int)(g[1]-3*g[2]);j<=(int)(g[1]+3*g[2]);j++)for(int i=(int)(g[0]-3*g[2]);i<=(int)(g[0]+3*g[2]);i++){ if(i<1||j<1||i>=w-1||j>=h-1)continue; float d2=((i-g[0])*(i-g[0])+(j-g[1])*(j-g[1]))/(g[2]*g[2]); float a=expf(-d2); s->t[j*w+i]+=a*g[4]*dt; u[j*w+i]+=a*g[5]*dt; }
    float cx=g[0]*k,cy=g[1]*k,cr=g[2]*k*0.62f; for(int j=(int)(cy-3*cr);j<=(int)(cy+3*cr);j++)for(int i=(int)(cx-3*cr);i<=(int)(cx+3*cr);i++){ if(i<1||j<1||i>=W-1||j>=H-1)continue; float d2=((i-cx)*(i-cx)+(j-cy)*(j-cy))/(cr*cr); float nn=0.55f+0.9f*vn(i*0.21f,j*0.21f-time*9,seed+3); s->c[j*W+i]+=expf(-d2)*g[3]*dt*nn; } }
  for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){ int c=j*w+i; v[c]-=buoy*s->t[c]*dt; u[c]+=amb*dt*((vn(i*0.045f+time*0.35f,j*0.045f,seed)-0.5f)*2); v[c]+=amb*0.5f*dt*((vn(i*0.05f,j*0.05f+time*0.3f,seed+1)-0.5f)*2); s->d[c]=0.5f*((v[c+1]-v[c-1])-(u[c+w]-u[c-w])); }
  for(int j=2;j<h-2;j++)for(int i=2;i<w-2;i++){ int c=j*w+i; float gx=0.5f*(fabsf(s->d[c+1])-fabsf(s->d[c-1])),gy=0.5f*(fabsf(s->d[c+w])-fabsf(s->d[c-w]));float l=sqrtf(gx*gx+gy*gy)+1e-5f; s->u0[c]=vort*gy/l*s->d[c]*dt; s->v0[c]=-vort*gx/l*s->d[c]*dt; }
  for(int j=2;j<h-2;j++)for(int i=2;i<w-2;i++){int c=j*w+i;u[c]+=s->u0[c];v[c]+=s->v0[c];}
  for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++) s->d[j*w+i]=-0.5f*(u[j*w+i+1]-u[j*w+i-1]+v[(j+1)*w+i]-v[(j-1)*w+i]);
  for(int it=0;it<46;it++){ for(int col=0;col<2;col++)
    for(int j=1;j<h-1;j++)for(int i=1+((j+col)&1);i<w-1;i+=2){int c=j*w+i;float np=(s->d[c]+s->p[c-1]+s->p[c+1]+s->p[c-w]+s->p[c+w])*0.25f; s->p[c]+=1.72f*(np-s->p[c]);} }
  for(int j=1;j<h-1;j++)for(int i=1;i<w-1;i++){int c=j*w+i;u[c]-=0.5f*(s->p[c+1]-s->p[c-1]);v[c]-=0.5f*(s->p[c+w]-s->p[c-w]);}
  memcpy(s->u0,u,w*h*4);memcpy(s->v0,v,w*h*4);memcpy(s->t0,s->t,w*h*4);memcpy(s->c0,s->c,W*H*4);

  for(int j=0;j<h;j++)for(int i=0;i<w;i++){int c=j*w+i;float x=i-dt*s->u0[c],y=j-dt*s->v0[c];u[c]=bs(s->u0,w,h,x,y)*0.998f;v[c]=bs(s->v0,w,h,x,y)*0.998f;s->t[c]=bs(s->t0,w,h,x,y)*(1-1.1f*dt);}
#pragma omp parallel for
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){float gx=(i+0.5f)/k-0.5f,gy=(j+0.5f)/k-0.5f;float ux=bs(s->u0,w,h,gx,gy),vy=bs(s->v0,w,h,gx,gy);float mx=gx-0.5f*dt*ux,my=gy-0.5f*dt*vy;ux=bs(s->u0,w,h,mx,my);vy=bs(s->v0,w,h,mx,my);s->c[j*W+i]=bc(s->c0,W,H,i-dt*ux*k,j-dt*vy*k)*(1-decay*dt);}
}
void sm_get(Sm*s,float*o){memcpy(o,s->c,(size_t)s->w*s->h*s->k*s->k*4);}
