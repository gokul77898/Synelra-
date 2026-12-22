#include "experiments/diversity.cpp"
#include <cassert>
namespace united {
constexpr int N=12, NC=12, S=36, B=524, F=B+NC*S+24, W=4*F;
enum {STATIC=1, NO_TIME=2, NO_PRED=4, NO_REC=8, BLIND=16, DISABLED=32, SHUFFLE=64, RANDOM_ACT=128};
inline double bound(double x,double r){return std::clamp(x,-r,r);}
struct Learned{
 double weights[W],mask[W],utility[W],support[W],model[4*N*N],counter,swaps,adapt[180];
};
struct Activity{
 double voltage[N],fatigue[N],loop[N],on[N],a[N],b[N],u[4],prev[N],pred[N],error[N];
 double pool,feedback,density,tag[W],novel,context[NC];
};
struct Brain{
 Learned l;
 Activity t;
 // Three integration ticks. Subthreshold membrane, inhibitory fatigue and recurrent
 // current persist across every frame, including passive environmental activity.
 void sense(const int*o,int flags){
   for(int i=0;i<N;i++){
     double count=0;
     for(int tick=0;tick<3;tick++){
       double I=o[i/3]==i%3?.81:-.74;
       double drive=(flags&NO_REC)?0:.48*t.loop[i]-.28*t.fatigue[i];
       t.voltage[i]=std::min(2.,std::max(0.,.62*t.voltage[i]+I+drive));
       double fired=t.voltage[i]>=1;
       if(fired)t.voltage[i]-=1;
       count+=fired;
       t.loop[i]=.66*t.loop[i]+.34*fired;
       t.fatigue[i]=.96*t.fatigue[i]+.04*fired;
     }
     t.on[i]=count/3.;
   }
 }
 void listen(bool learn,const uint8_t*stream,const double*projection,int flags){
   double history[24][3]{},c[15]{};
   for(int j=0;j<24;j++){
     int o[4];
     for(int i=0;i<4;i++)o[i]=(flags&BLIND)?-1:stream[4*j+i];
     sense(o,flags);
     for(int i=0;i<N;i++)history[j][i%3]+=(t.on[i]>0)*.25;
     for(int i=0;i<3;i++)c[i]+=history[j][i]/24;
   }
   for(int lag=1;lag<=12;lag++)
    for(int j=lag;j<24;j++)for(int k=0;k<3;k++)
     c[lag+2]+=std::abs(history[j][k]-history[j-lag][k])/(24-lag);
   for(int j=0;j<NC;j++){
      auto v=projection+j*16;
      double local[16];
      if(flags&65536){
       for(int h=0;h<15;h++) local[h]=v[h]+l.adapt[j*15+h];
       local[15]=v[15];v=local;
       double y=tanh(dot(local,c,15));
       if(learn)for(int h=0;h<15;h++)l.adapt[j*15+h]=bound(l.adapt[j*15+h]+.0002*y*(c[h]-y*local[h]),.5);
      }
      t.context[j]= (flags&BLIND)?0:.44*cos(dot(c,v,15)+v[15]); if(flags&16384)t.context[j]*=1+t.pred[j];
   }
   // Common inter-trial relaxation. No task-specific reset. Learned state is untouched.
   for(int i=0;i<N;i++){t.a[i]*=.0005;t.b[i]*=.0005;t.prev[i]*=.0005;}
   for(auto&v:t.u)v*=.0005;
   t.feedback*=.0005;t.density*=.0005;t.pool=1-.0005*(1-t.pool);
   for(auto&e:t.tag)e*=.0005;
 }
 void observe(int*o,bool learn,int flags,double*metrics){
   sense(o,flags);
   double mse=0;
   for(int j=0;j<N;j++){
     double expected=0;
     for(int a=0;a<4;a++)if(t.u[a]>.5){
       double*row=l.model+(a*N+j)*N;
       expected=dot(row,t.prev,N);
       double d=t.on[j]-expected;
       mse+=d*d;
       if(learn&&!(flags&NO_PRED))for(int i=0;i<N;i++)
         row[i]=bound(row[i]+.045*d*t.prev[i],1.);
     }
     t.pred[j]=(flags&NO_PRED)?0:bound(expected,1.);
     t.error[j]=(flags&NO_PRED)?0:bound(t.on[j]-expected,1.);
   }
   if(*std::max_element(t.u,t.u+4)>.5){metrics[3]+=mse/N;metrics[4]++;}
   t.novel=.88*t.novel+.12*mse/N;
 }
 void features(double*x,int flags){
   double y[N],energy=0;
   for(int i=0;i<N;i++){
      double m=0;
      for(int j=i%3;j<N;j+=3)m+=.25*(t.on[j]>0);
      double z=(t.on[i]>0)-m;
      x[i]=z;energy+=z*z;
      x[12+i]=flags&NO_TIME?0:t.a[i]; x[24+i]=flags&NO_TIME?0:t.b[i];
      y[i]=.62*((t.on[i]>0)-1./3);
      x[B+S*NC+i]=.48*t.pred[i];
      x[B+S*NC+12+i]=(flags&NO_REC)?0:.55*(t.loop[i]-t.fatigue[i]);
   }
   for(int i=0;i<24;i++)for(int j=0;j<N;j++)x[36+N*i+j]=x[12+i]*(y[j]+.70*x[j]);
   for(int a=0;a<4;a++){
      x[324+a]=t.u[a];
      for(int i=0;i<24;i++)x[328+24*a+i]=.6*t.u[a]*x[12+i];
   }
   for(int i=0;i<100;i++)x[424+i]=x[324+i]*t.feedback;
   for(int j=0;j<NC;j++)for(int i=0;i<S;i++)x[B+j*S+i]=x[i]*t.context[j];
   for(int i=0;i<F;i++){
     double z=t.context[(i*7+i/13)%12];
     if(flags&256)x[i]*=1+1.6*z;
     if(flags&512)x[i]=tanh(x[i]*(1+z));
     if(flags&1024)x[i]*=1+.6*t.fatigue[i%12];
     if((flags&2048)&&z<-.2)x[i]=0;
   }
   double g=energy/(energy+.12);
   for(int i=0;i<N;i++){
     t.a[i]=bound(.998*t.a[i]+t.pool*x[i],1);
     t.b[i]=.998*(1-g)*t.b[i]+g*x[i];
     t.prev[i]=t.on[i];
   }
   t.pool=.002+.998*(1-g)*t.pool;
 }
 int decide(const double*x,const double*clock,double*p,int flags){
   double y[4]{},best=INFINITY,z=0;int winner=0;
   for(int i=0;i<F;i++)if(x[i])for(int a=0;a<4;a++)y[a]+=l.weights[4*i+a]*x[i];
   double orig[4];std::copy_n(y,4,orig);for(int a=0;a<4;a++){
      if(flags&131072)for(int h=0;h<4;h++)if(a!=h)y[a]-=.12*std::max(0.,orig[h]);
      if(flags&8192)y[a]*=1.25; p[a]=flags&(RANDOM_ACT|32768)?1:exp(bound(y[a],20));
      z+=p[a];
      if(clock[a]/p[a]<best){best=clock[a]/p[a];winner=a;}
   }
   for(int a=0;a<4;a++){p[a]/=z;t.u[a]=winner==a;}
   return winner;
 }
 void receive(const double*x,const double*p,double r,bool learn,int flags,double eta,double*metrics){
   if(learn){
     double lambda=((flags&4096)?.94/(1+t.novel):.94)*(1-t.density);
     for(int i=0;i<F;i++){
       for(int a=0;a<4;a++){
         int j=i*4+a;
         double drive=x[i]*(t.u[a]-p[a]);
         double e=t.tag[j]=lambda*t.tag[j]+drive;
         l.support[j]=.99*l.support[j]+.01*std::abs(e*r);
         l.utility[j]=.998*l.utility[j]+.002*std::abs(l.weights[j]*drive);
         if(l.mask[j])l.weights[j]=bound(l.weights[j]+eta*r*e,4);
       }
     }
     l.counter++;
     if(!(flags&STATIC)&&int(l.counter)%128==0){
        int drop=-1,add=-1;double high=0,low=INFINITY;
        for(int j=0;j<W;j++){
           if(!l.mask[j]&&l.support[j]>high){add=j;high=l.support[j];}
           if(l.mask[j]&&l.utility[j]+l.support[j]<low){drop=j;low=l.utility[j]+l.support[j];}
        }
        if(add>=0&&drop>=0&&high>low){
          l.mask[drop]=0;l.mask[add]=1;l.weights[drop]=l.weights[add]=0;
          t.tag[drop]=t.tag[add]=0;
          l.support[drop]=l.utility[drop]=0;l.swaps++;
        }
     }
   }
   t.feedback=bound(r,1);t.density=std::max(.9*t.density,std::abs(t.feedback));
 }
};
}
extern "C" int state(int arg){return arg==0?sizeof(united::Brain)/8:arg==1?sizeof(united::Learned)/8:united::W;}
extern "C" int window(int n,const uint8_t*q,const uint8_t*rows,const uint8_t*actions,uint8_t*out){
 for(int i=0;i<n;i++){
   int done=0;
   for(int z=0;done<24;z++){
     if(z>=12)return -1;
     World env(rows+96*(i*12+z),q[i]);
     for(int j=0;j<env.n&&done<24;j++,done++){
       int o[4];env.observe(j,o);
       std::copy_n(o,4,out+96*i+4*done);
       if(!std::isfinite(env.step(j,actions[24*i+done])))return -2;
     }
   }
 }
 return n;
}
extern "C" int execute(united::Brain*b,int n,int training,int flags,double eta,const uint8_t*q,const uint8_t*rows,
 const uint8_t*stim,const double*clocks,const double*projection,int16_t*log,double*m,float*trace,double*use){
 using namespace united;
 bool learn=training&&!(flags&(RANDOM_ACT|united::DISABLED));
 Learned before=b->l;double start=cpu();double prev[24]{};
 for(int i=0;i<n;i++){
   World env(rows+96*i,q[i]);b->listen(learn,stim+96*i,projection,flags);
   for(int j=0;j<env.n;j++){
     int o[4],idx=i*24+j;
     if(q[i]==8){
       int code=rows[96*i+1+j];
       for(int z=0;z<4;z++){o[z]=code%3;code/=3;}
     }
     else env.observe(j,o);
     double x[F],p[4];
     b->observe(o,learn,flags,m);b->features(x,flags);
     int a=b->decide(x,clocks+4*idx,p,flags);
     double r;
     if(q[i]==8){
       // Separate brightness-band discrimination world for the unrelated prior.
       int rank=(o[0]+o[1]+o[2]+o[3])%4;
       r=a==rows[96*i+80+rank];
     }else r=env.step(j,a);
     if(!std::isfinite(r+p[a]))return -1;
     double delivered=flags&SHUFFLE?prev[j]:r;prev[j]=r;
     b->receive(x,p,delivered,learn,flags,eta,m);
     if(!learn&&memcmp(&before,&b->l,sizeof(before)))return -2;
     if(use)for(int k=0;k<F;k++)for(int h=0;h<4;h++)
       use[4*k+h]+=std::abs(x[k]*b->l.weights[4*k+h]*((a==h)-p[h]));
     auto dst=log+idx*3;
     dst[0]=o[0]+3*o[1]+9*o[2]+27*o[3];dst[1]=a;dst[2]=std::lround(100*r);
     if(trace&&i<8){
       auto z=trace+idx*80;
       std::copy_n(x,36,z);std::copy_n(p,4,z+36);
       std::copy_n(b->t.on,N,z+40);std::copy_n(b->t.pred,N,z+52);
       std::copy_n(b->t.context,NC,z+64);z[76]=delivered;z[77]=b->t.density;z[78]=b->l.swaps;z[79]=b->t.novel;
     }
     m[1]+=r;m[2]++;
   }
 }
 m[0]=cpu()-start;
 return n;
}
