#include "credit.cpp"
namespace series{
using namespace tmnet;
constexpr int D=324,L=4*(D+1),ReservoirCapacity=128;
struct State{
 double w[L],anchor[L],fish[L],sum[L],replay[ReservoirCapacity][D+4];
 double ticks,episodes,seen;
 void after(Cells &m,int a,int mode,double sample,double replace){
    if(mode==1){
       for(int i=0;i<=D;i++)for(int j=0;j<4;j++){
           int u=i*4+j;
           double y=(i==D?1:m.x[i])*((a==j)-m.p[j]);
           sum[u]+=y*y;
           w[u]=clip(w[u]-.055*fish[u]*(w[u]-anchor[u]),5);
       }
       ticks++;
    }
    if(mode==2){
       if(seen>0){
          auto entry=replay[int(sample*std::min(seen,double(ReservoirCapacity)))];
          double p[4],z=0;
          for(int j=0;j<4;j++){
             double h=w[D*4+j];
             for(int i=0;i<D;i++)h+=entry[i]*w[4*i+j];
             p[j]=exp(clip(h,24));z+=p[j];
          }
          for(int j=0;j<4;j++){
             double signal=.025*(entry[D+j]-p[j]/z);
             for(int i=0;i<=D;i++){
                auto& u=w[4*i+j];
                u=clip(u+signal*(i==D?.15:entry[i]),5);
             }
          }
       }
       int id=seen<ReservoirCapacity?int(seen):int(replace*(seen+1));
       if(id<ReservoirCapacity){std::copy_n(m.x,D,replay[id]);std::copy_n(m.p,4,replay[id]+D);}
       seen++;
    }
 }
 void finish(int mode){
    if(mode==1&&++episodes==127){
       for(int i=0;i<L;i++){
          anchor[i]=w[i];fish[i]=.9*fish[i]+sum[i]/ticks;sum[i]=0;
       }
       episodes=ticks=0;
    }
 }
};
}
extern "C" int state_size(){return sizeof(series::State)/8;}
extern "C" double stream(series::State*b,int mode,int q,int n,const uint8_t*rows,const double*clocks,const double*random,int16_t*log){
    double tic=cpu();
    for(int i=0;i<n;i++){
       World env(rows+i*96,q);tmnet::Cells m{};
       for(int t=0;t<env.n;t++){
          int o[4],j=24*i+t;env.observe(t,o);
          int a=m.step(b->w,18,324,o,clocks+4*j,true,0);double r=env.step(t,a);
          m.reward(b->w,18,324,a,r,.055,.94);
          b->after(m,a,mode,random[2*j],random[2*j+1]);
          log[3*j]=o[0]+3*o[1]+9*o[2]+27*o[3];log[3*j+1]=a;log[3*j+2]=std::lround(100*r);
       }
       b->finish(mode);
    }
    return cpu()-tic;
}
