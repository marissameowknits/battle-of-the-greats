#include <math.h>
#include <stdlib.h>
// prims: ax ay az bx by bz ra rb s k op  (11 floats). smooth union in order, op 1 carves. w: per bone influence, d: nearest prim
static float prim(const float*q,float x,float y,float z){float s=q[8],zc=(q[2]+q[5])*.5f;z=zc+(z-zc)/s;float az=zc+(q[2]-zc)/s,bz=zc+(q[5]-zc)/s;
 float bx=q[3]-q[0],by=q[4]-q[1],bZ=bz-az,px=x-q[0],py=y-q[1],pz=z-az;float l=bx*bx+by*by+bZ*bZ,h=l>1e-9f?(px*bx+py*by+pz*bZ)/l:0;h=h<0?0:h>1?1:h;
 float dx=px-bx*h,dy=py-by*h,dz=pz-bZ*h;return (sqrtf(dx*dx+dy*dy+dz*dz)-(q[6]+(q[7]-q[6])*h))*(s<1?.5f+.5f*s:1);}
float field(const float*P,int n,float x,float y,float z){float d=9;for(int i=0;i<n;i++){const float*q=P+i*11;float e=prim(q,x,y,z),k=q[9];if(q[10]>.5f){e=-e;float h=fmaxf(k-fabsf(d-e),0)/k;d=fmaxf(d,e)+h*h*k*.25f;}else{float h=fmaxf(k-fabsf(d-e),0)/k;d=fminf(d,e)-h*h*k*.25f;}}return d;}
void grid(const float*P,int n,const float*o,float st,int nx,int ny,int nz,float*out){for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int k=0;k<nz;k++)out[(i*ny+j)*nz+k]=field(P,n,o[0]+i*st,o[1]+j*st,o[2]+k*st);}
void pts(const float*P,int n,const float*V,int m,float*d){for(int i=0;i<m;i++)d[i]=field(P,n,V[i*3],V[i*3+1],V[i*3+2]);}
void near_(const float*P,int n,const float*V,int m,float*d){for(int i=0;i<m;i++)for(int j=0;j<n;j++)d[i*n+j]=prim(P+j*11,V[i*3],V[i*3+1],V[i*3+2]);}
