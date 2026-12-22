#include "experiments/diversity.cpp"
#include <cassert>
namespace united {
constexpr int N=12, NC=12, S=36, B=524, F=B+NC*S+24, W=4*F;
enum {STATIC=1, NO_TIME=2, NO_PRED=4, NO_REC=8, BLIND=16, DISABLED=32, SHUFFLE=64, RANDOM_ACT=128};
inline double bound(double x,double r){return std::clamp(x,-r,r);}
struct Learned{
 double weights[W],mask[W],utility[W],support[W],model[4*N*N],counter,swaps,avg[12],reward,credit[W], keys[64][48],values[64][4],seen,proto[192][10],freq[192];
};
struct Event{
 double x[36],gate[12],p[4],u[4],age,fast,slow;
};
struct Activity{
 double voltage[N],fatigue[N],loop[N],on[N],a[N],b[N],u[4],prev[N],pred[N],error[N];
 double pool,feedback,density,tag[W],novel,context[NC],gate[12],surprise,history5[6],acc,carry;Event events[4];double evidence,spare[243];
};
enum Regulation { HARD=256, ACC=512, PULSE=1024, OPEN=2048, STORE=8192, RECALL=16384, SHUFFLED=32768, FLEX=16777216, BOOST=33554432, CLEAR=67108864, STRONG=134217728, TRACK=268435456, ASSOC=1073741824, STABLE=8, SAFE=16, LONG=4, NOACC=2 };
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
   if(!(flags&536870912)){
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
      t.context[j]= (flags&BLIND)?0:.44*cos(dot(c,v,15)+v[15]); 
   }
   if(flags & (65536|131072|262144)){
     // Distribution of adjacent pairs of pooled spike-count patterns.
     double pair[625]{},out[25]{},phi[12]{};
     int prev=-1;
     for(auto &h:history){
       int now=int(h[0]*4)*5+int(h[1]*4);
       if(prev>=0){pair[25*prev+now]++;out[prev]++;}
       prev=now;
     }
     for(int i=0;i<625;i++)if(pair[i]){
       int h=i/25;
       bool uniform=h==0||h==4||h==20;
       double amp=uniform&&h==i%25?.45*pair[i]/23.:1./sqrt(1.+out[h]*.04);
       for(int j=0;j<12;j++){
         uint32_t z=uint32_t(i*13+j+1)*2654435761u;
         z=(z^(z>>16))*2246822519u;z^=z>>13;
         phi[j]+=amp*((z&1)?1.:-1.);
       }
     }
     for(int j=0;j<12;j++){
       double a=cos(1.15*phi[j]+projection[16*j+15]);
       double d=a;
       if(flags&131072){
         if(learn)l.avg[j]+=.002*(a-l.avg[j]);
         d-=.55*l.avg[j];
       }
       t.gate[j]=flags&BLIND?0:tanh(1.5*d);
       
     }
     if((flags&524288)&&!(flags&536870912)){
       uint32_t state=uint32_t(projection[15]*1.e8)+1;
       for(int h=11;h>0;h--){state=1664525u*state+1013904223u;std::swap(t.gate[h],t.gate[state%(h+1)]);}
     }
   }
   }
   // Common inter-trial relaxation. No task-specific reset. Learned state is untouched.
   for(int i=0;i<N;i++){t.a[i]*=.0005;t.b[i]*=.0005;t.prev[i]*=.0005;}
   for(auto&v:t.u)v*=.0005;
   t.feedback*=.0005;t.density*=.0005;t.pool=1-.0005*(1-t.pool);
   for(auto&e:t.tag)e*=.0005;
 }

 double surprise51(bool learn){
   // Recurrent coincidence memory of undirected population events and previous feedback
   double v[10]{};
   for(int i=0;i<N;i++)v[i%3]+=.25*(t.on[i]>0);
   for(int i=0;i<6;i++)v[3+i]=t.history5[i];
   v[9]=.6*t.feedback;
   double nearest=10;int winner=0;
   for(int j=0;j<192;j++){
     if(l.freq[j]==0){if(nearest>.012)winner=j;break;}
     double d=0;for(int i=0;i<10;i++){double a=v[i]-l.proto[j][i];d+=a*a;}
     if(d<nearest){winner=j;nearest=d;if(d<1e-10)break;}
   }
   if(learn){
     double lr=l.freq[winner]==0?1.:.015;
     for(int i=0;i<10;i++)l.proto[winner][i]+=lr*(v[i]-l.proto[winner][i]);
     l.freq[winner]++;
   }
   return nearest;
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
 // Online context formed before deciding, without a preview.
 void infer(bool learn,const double*projection,int flags){
   double c[15]{},p[3]{},last[3]{};
   double prev=0,change=0,pred=0,mem=0,rec=0;
   for(int i=0;i<N;i++){
     p[i%3]+=.25*(t.on[i]>0);
     last[i%3]+=.25*(t.prev[i]>.01);
     prev+=t.prev[i]*.25;
     change+=std::abs(t.on[i]-t.prev[i])/4;
     pred+=std::abs(t.error[i])/4;
     mem+=std::abs(t.a[i]-t.b[i])*.25;
     rec+=t.loop[i]*t.fatigue[i]*.25;
   }
   for(int j=0;j<3;j++){c[j]=p[j];c[3+j]=last[j];}
   c[6]=prev;c[7]=.5*change;c[8]=mem;c[9]=t.pool;
   c[10]=pred*.5;c[11]=t.novel;c[12]=t.feedback;c[13]=t.density;c[14]=rec;
   if(flags&256)for(int i=3;i<10;i++)c[i]=0;
   if(flags&512)c[10]=c[11]=0;
   if(flags&1024)c[12]=c[13]=0;
   if(flags&2048)c[14]=0;
   for(int j=0;j<12;j++){
     double y=cos(1.5*dot(c,projection+16*j,15)+projection[16*j+15]);
     if(learn&&!(flags&8192))l.avg[j]+=.0004*(y-l.avg[j]);
     double x=tanh(1.55*(y-.6*l.avg[j]));
     double h=t.context[j];if(flags&8388608)x=tanh(1.55*(y-.9*l.avg[j]));
     t.context[j]=.78*h+.22*x;
     t.gate[j]=flags&268435456?0:(flags&2048?x:.86*x+.14*h);
   }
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
   for(int i=0;i<24;i++)for(int j=0;j<N;j++)x[36+N*i+j]=x[12+i]*((flags&524288)?.35*y[j]+1.55*x[j]:((flags&1048576)?.7*y[j]+1.22*x[j]:y[j]+.70*x[j]));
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
   if(flags&(65536|131072|262144)){
     for(int i=0;i<F;i++){
       int j=(i*7+i/13)%12;
       if(i>=12&&i<B)x[i]/=1+1.9*t.novel;
       if(flags&16384)if(i>=36&&i<324)x[i]*=1.4;
       if(flags&2097152)if(i<12)x[i]*=1.23;
       if(flags&262144)if(i>=12&&i<324)x[i]*=1.-.6*t.density;
       if(i>=B&&i<B+432) x[i]=((flags&65536)?.37:.56)*x[(i-B)%36]*t.gate[(i-B)/36];
       else x[i]*=.89+.15*t.gate[j];
     }
   }

   
   if(flags&4194304)for(int i=0;i<F;i++)x[i]*=1+.24*tanh(t.error[i%12]+t.a[(i+2)%12]);
   if(flags&268435456)for(int i=B;i<B+432;i++)x[i]=0;
   double g=energy/(energy+.12);
   for(int i=0;i<N;i++){
     t.a[i]=bound(.998*t.a[i]+t.pool*x[i],1);
     t.b[i]=.998*(1-g)*t.b[i]+g*x[i];
     t.prev[i]=t.on[i];
   }
   t.pool=.002+.998*(1-g)*t.pool;
 }
 int decide(const double*x,const double*clock,double*p,int flags,int opt){
   double y[4]{},best=INFINITY,z=0;int winner=0;
   for(int i=0;i<F;i++)if(x[i])for(int a=0;a<4;a++)y[a]+=l.weights[4*i+a]*x[i];
   if(opt&RECALL){
     double ev[4]{},norm=.04;
     for(int j=0;j<std::min(64.,l.seen);j++){
       double dist=0;
       for(int k=0;k<48;k++){
         double a=(k<36?x[k]:.45*t.gate[k-36])-l.keys[j][k];
         dist+=a*a;
       }
       double rate=exp(-.75*dist);
       int pos=opt&SHUFFLED?(j*17+23)%int(std::min(64.,l.seen)):j;
       for(int k=0;k<4;k++)ev[k]+=rate*l.values[pos][k];
       norm+=rate;
     }
     for(int k=0;k<4;k++)y[k]+=2.5*ev[k]/norm;
   }
   if(flags&16777216){
     double b[12][4]{};
     for(int i=0;i<F;i++)for(int a=0;a<4;a++)b[i%12][a]+=x[i]*l.weights[4*i+a];
     for(int a=0;a<4;a++){
       y[a]=0;
       for(int j=0;j<12;j++)y[a]+=(flags&8388608)?b[j][a]/(1+.55*t.fatigue[j]):1.5*tanh(b[j][a]/1.5);
     }
   }
   if(flags&33554432){
     double total=0;for(double v:y)total+=std::max(0.,v);
     for(double&v:y)v+=.1*v-.18*(total-std::max(0.,v));
   }
   if(flags&67108864)for(double&v:y)v/=1+3*std::max(0.,t.surprise-.25);
   for(int a=0;a<4;a++){
      if(flags&1073741824)y[a]*=.55; p[a]=flags&(RANDOM_ACT|32768)?1:exp(bound(y[a],20));
      z+=p[a];
      if(clock[a]/p[a]<best){best=clock[a]/p[a];winner=a;}
   }
   for(int a=0;a<4;a++){p[a]/=z;t.u[a]=winner==a;}
   return winner;
 }
 void receive(const double*x,const double*p,double r,bool learn,int flags,double eta,double*metrics,int opt,const Event &source,double blend,double*diag,bool current){
   if(learn){
     if(flags&(67108864|134217728)){
       double d=r-l.reward;l.reward+=.04*d;
       t.surprise=.91*t.surprise+.09*std::abs(d);
       if(flags&134217728)eta*=.6+std::min(1.,std::abs(d));
     }
     if((opt&STORE)&&r>0){
       int n=int(++l.seen);
       uint32_t hash=uint32_t(n)*2654435761u;
       hash=(hash^(hash>>16))*2246822519u;hash^=hash>>13;
       int j=n<=64?n-1:int(hash%uint32_t(n));
       if(j<64){
         std::copy_n(current?x:source.x,36,l.keys[j]);
         for(int k=0;k<12;k++)l.keys[j][36+k]= .45*(current?t.gate[k]:source.gate[k]);
         for(int k=0;k<4;k++)l.values[j][k]=.5*(current?t.u[k]+p[k]:source.u[k]+source.p[k])-.25;
       }
     }
     double lambda=((flags&4096)?.94/(1+t.novel):.94)*(1-t.density);
     for(int i=0;i<F;i++){
       for(int a=0;a<4;a++){
         int j=i*4+a;
         double drive=x[i]*(t.u[a]-p[a]);
         double e=t.tag[j]=lambda*t.tag[j]+drive;
         if(blend>0 && (i<36||(i>=B&&i<B+432))){
           double xx=i<36?source.x[i]:.56*source.x[(i-B)%36]*source.gate[(i-B)/36];
           e+=blend*(xx*(source.u[a]-source.p[a])-e);
         }
         if(diag&&j<48){diag[j]=drive;diag[48+j]=t.tag[j];diag[96+j]=e;}
         l.support[j]=.99*l.support[j]+.01*std::abs(e*r);
         double scale=(flags&2097152)?1./(1+300*l.utility[j]):(flags&8388608?.8:1.);
         if(opt&(FLEX|TRACK|STABLE)){
           double old=l.credit[j];
           double step=r*e;
           if(opt&FLEX){if(step*l.weights[j]<0){
             scale=1./(1.+(opt&STRONG?200.:60.)*old);
           }else scale=(opt&BOOST)?1.4:1.;}
           if(opt&STABLE)scale=1./(1.+(opt&STRONG?700.:300.)*old);
           if(opt&LONG){
             l.credit[j]=.9999*old+.0001*std::min(1.,std::abs(drive*l.weights[j]));
           }else l.credit[j]=.9995*old+.0005*std::min(1.,std::max(0.,step*l.weights[j]));
         }
         l.utility[j]=.998*l.utility[j]+.002*std::abs(l.weights[j]*drive);
         if(l.mask[j])l.weights[j]=bound(l.weights[j]+eta*scale*r*e,4);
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
          l.mask[drop]=0;l.mask[add]=1;l.weights[drop]=l.weights[add]=0;l.credit[drop]=l.credit[add]=0;
          t.tag[drop]=t.tag[add]=0;
          l.support[drop]=l.utility[drop]=0;l.swaps++;
        }
     }
   }
   t.feedback=bound(r,1);t.density=std::max(.9*t.density,std::abs(t.feedback));
 }
};
}

#include "loop52.hpp"
