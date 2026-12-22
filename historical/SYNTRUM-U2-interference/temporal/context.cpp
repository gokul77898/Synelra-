#include "cells.cpp"
// A previous episode's final receptor spikes modulate every motor feature in the same way.
extern "C" int prior(double*weights,double*memory,int n,int train,int mode,const uint8_t*tasks,
 const uint8_t*rows,const double*clocks,int16_t*log,float*diag){
 constexpr int D=324,L=1300;
 for(int i=0;i<n;i++){
    tmnet::Cells m{};World env(rows+96*i,tasks[i]);
    double h[4]={.5,.5*memory[0],.5*memory[1],.5*memory[2]},w[L];
    if(mode==0)for(int j=0;j<4;j++)h[j]=.5;
    if(mode==2){h[0]=.5;h[1]=h[2]=h[3]=0;}
    std::copy_n(h,4,diag+i*8);
    for(int j=0;j<L;j++)w[j]=h[0]*weights[j]+h[1]*weights[L+j]+h[2]*weights[2*L+j]+h[3]*weights[3*L+j];
    for(int t=0;t<env.n;t++){
        int j=i*24+t,o[4];env.observe(t,o);
        int a=m.step(w,18,D,o,clocks+4*j,train,0);
        double r=env.step(t,a);
        if(!t)std::copy_n(m.p,4,diag+i*8+4);
        if(train){
          m.reward(w,18,D,a,r,.055,.94);
          for(int k=0;k<4;k++)for(int b=0;b<L;b++){
            auto& u=weights[k*L+b];u=tmnet::clip(u+.055*r*h[k]*(b>=L-4?m.bias[b%4]:m.credits[b]),5);
          }
          for(int j=0;j<L;j++)w[j]=h[0]*weights[j]+h[1]*weights[L+j]+h[2]*weights[2*L+j]+h[3]*weights[3*L+j];
        }
        log[3*j]=o[0]+3*o[1]+9*o[2]+27*o[3];log[3*j+1]=a;log[3*j+2]=std::lround(100*r);
    }
    for(int u=0;u<3;u++){
        double z=0;
        for(int j=0;j<4;j++)z=std::max(z,m.spikes[3*j+u]);
        memory[u]=2*z-1;
    }
 }
 return n;
}
