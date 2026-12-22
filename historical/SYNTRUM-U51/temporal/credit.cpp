#include "../experiments/diversity.cpp"
#include <cassert>
// One cell per port/category. No access to episode length, cue phase or task.
namespace tmnet{
enum Kind {PLAIN,ADAPT,COMPART,MULTI,STP,EI,PERSIST,SILENT,PRODUCT,HEBB,STDP,HOMEOSTAT,RESERVOIR,SHORT,ELIG,PAIR,EDGE,QUERY,DUAL,FIRST,RECENT,NOJOIN};
constexpr int N=12,M=524;
double clip(double x,double r){return std::clamp(x,-r,r);}
struct Cells {
 double v[N]{},thr[N]{},slow[N]{},fast[N]{},last[N]{},trace[N]{};
 double spikes[N]{},x[M]{},p[4]{},prob[4]{},credits[M*4]{},bias[4]{};
 double strength=1; int previous=-1; double consequence=0;
 int step(double*w,int k,int dim,const int*o,const double*clock,bool train,int cut){
   double total=0;
   for(double a:last) total+=a;
   auto R=w+4*dim+4;
   for(int i=0;i<N;i++){
     double current=1.05*(o[i/3]==i%3);
     if(k==EI||k==HEBB||k==STDP||k==HOMEOSTAT||k==RESERVOIR){
       current+=.78*last[i]-.055*total;
       if(k>=HEBB&&k!=HOMEOSTAT)
          current+=dot(R+N*i,last,N);
     }
     if(k==PERSIST)current+=1.01*last[i];
     if(k==COMPART)current+=.38*slow[i];
     double level=1+thr[i];
     v[i]=std::clamp(.58*v[i]+current,0.,2.0);
     spikes[i]=double(v[i]>=level);
     if(spikes[i])v[i]=0;
     if(k==ADAPT)thr[i]=.985*thr[i]+.26*spikes[i];
     if(k==HOMEOSTAT)thr[i]=clip(thr[i]+.025*(spikes[i]-.28),.32);
   }
   if(train&&(k==HEBB||k==STDP))
    for(int i=0;i<N;i++)for(int j=0;j<N;j++){
      auto&r=R[N*i+j];
      double change=k==HEBB?spikes[i]*(last[j]-.3):spikes[i]*trace[j]-trace[i]*spikes[j];
      r=clip(.999*r+.002*change,.25);
    }
   for(int i=0;i<N;i++){
     x[i]=spikes[i];double m=0;
     switch(k){
       case MULTI:m=.5*(fast[i]+slow[i]);break;
       case STP:case SILENT:case PRODUCT:case SHORT:case PAIR:case EDGE:m=slow[i];break;
       case COMPART:m=slow[i]*spikes[i];break;
       case ADAPT:case HOMEOSTAT:m=thr[i];break;
       default:m=0;
     }
     x[12+i]=cut==1?0:m;
   }
   if(k==PRODUCT||k==PAIR||k==EDGE){
     // Lateral subtraction within the sensory population. No cue or phase detector.
     for(int i=0;i<N;i++){
       double a=0,b=0;
       for(int j=i%3;j<12;j+=3){a+=x[j];b+=x[N+j];}
       fast_center[i]=x[i]-.25*a;slow_center[i]=x[N+i]-.25*b;
     }
     for(int i=0;i<N;i++){
       if(k==PAIR||k==EDGE){x[i]=fast_center[i];x[N+i]=slow_center[i];}
       for(int j=0;j<N;j++)x[24+N*i+j]=slow_center[i]*fast_center[j];
     }
   }
   if(k>=QUERY){
     double contrast[N],energy=0;
     for(int i=0;i<N;i++){
       double mean=0;
       for(int j=i%3;j<N;j+=3)mean+=.25*spikes[j];
       contrast[i]=spikes[i]-mean;energy+=contrast[i]*contrast[i];
     }
     double gate=energy/(.12+energy);
     for(int i=0;i<N;i++){
       // Both historical channels interact with current receptor identity before update.
       x[i]=contrast[i];
       x[N+i]=cut==1||cut==3||k==RECENT?0:slow[i];
       x[2*N+i]=cut==1||cut==4||k==FIRST?0:fast[i];
       for(int j=0;j<N;j++){
         double y=(spikes[j]-1./3)*.62;
         x[36+N*i+j]=x[N+i]*y;
         x[180+N*i+j]=x[2*N+i]*y;
       }
       if(k==QUERY){
         slow[i]=.998*slow[i]+contrast[i];fast[i]=0;
       }else{
         slow[i]=.998*slow[i]+strength*contrast[i];
         fast[i]=.998*(1-gate)*fast[i]+gate*contrast[i];
       }
       slow[i]=clip(slow[i],1.);
     }
     strength=.998*strength*(1-gate)+.002;
     for(int i=0;i<N;i++)last[i]=spikes[i];
   }else for(int i=0;i<N;i++){
     double u=spikes[i];
     if(k==STP)slow[i]=(.99*slow[i])+(1-.99*slow[i])*.6*u;
     else if(k==EDGE)slow[i]=clip(.998*slow[i]+u-last[i],1);
     else slow[i]=std::max(u,(k==SHORT?.72:.998)*slow[i]);
     fast[i]=.7*fast[i]+.3*u;
     last[i]=u;trace[i]=.8*trace[i]+u;
   }
   if(dim>324){
     for(int a=0;a<4;a++){
       x[324+a]=(previous==a&&cut!=5);
       if(dim>328)for(int i=0;i<24;i++)x[328+24*a+i]=x[324+a]*x[12+i];
     }
   }
   if(dim==524){
     for(int i=0;i<100;i++)x[424+i]=cut==6?0:consequence*x[324+i];
   }
   if(!clock)return -1;
   double z=0,best=INFINITY;
   int a=0;
   for(int j=0;j<4;j++){
     double y=w[4*dim+j];
     for(int i=0;i<dim;i++)y+=x[i]*w[4*i+j];
     p[j]=exp(clip(y,24));z+=p[j];
     if(clock[j]/p[j]<best){best=clock[j]/p[j];a=j;}
   }
   for(double&q:p)q/=z;
   previous=a;return a;
 }
 double fast_center[N],slow_center[N];
 void reward(double*w,int k,int dim,int a,double r,double eta,double lambda){
   for(int j=0;j<4;j++){
     double score=(a==j)-p[j];
     for(int i=0;i<=dim;i++){
       int index=i*4+j;
       double &e=i==dim?bias[j]:credits[index];
       e=lambda*e+score*(i==dim?.15:x[i]);
       w[index]=clip(w[index]+eta*r*e,5);
     }
   }
 }
};
}
extern "C" int workspace(){return sizeof(tmnet::Cells);}
extern "C" int testnet(double*w,int kind,int dim,int q,int count,int train,int cut,double eta,double lambda,double budget,
 const uint8_t*rows,const double*clocks,int16_t*log,double*metrics,float*trace){
 using namespace tmnet;
 double start=cpu(),prev[24]{},total=0,activity=0;
 int episodes=0,steps=0;
 for(int e=0;e<count;e++){
   Cells mot{};double density=0;World env(rows+96*e,q);double outcomes[24]{};
   for(int t=0;t<env.n;t++){
     int o[4],j=24*e+t;env.observe(t,o);
     int a=mot.step(w,kind,dim,o,clocks+4*j,train,cut);
     double r=env.step(t,a);
     if(!std::isfinite(r+mot.p[a]))return -1;
     outcomes[t]=r;total+=r;steps++;
     mot.consequence=clip(cut==2?prev[t]:r,1);
     if(train)mot.reward(w,kind,dim,a,cut==2?prev[t]:r,eta,lambda>1?.94*(1-density):std::abs(lambda));
     density=std::max(.90*density,std::min(1.,std::abs(mot.consequence)));
     if(train&&lambda<0&&r!=0){std::fill_n(mot.credits,dim*4,0.);std::fill_n(mot.bias,4,0.);}
     log[3*j]=o[0]+3*o[1]+9*o[2]+27*o[3];log[3*j+1]=a;log[3*j+2]=std::lround(100*r);
     for(double z:mot.spikes)activity+=z;
     if(trace){
       std::copy_n(mot.x,36,trace+j*40);
       std::copy_n(mot.p,4,trace+j*40+36);
     }
   }
   std::copy_n(outcomes,24,prev);episodes++;
   if(budget>0&&cpu()-start>=budget)break;
 }
 metrics[0]=cpu()-start;metrics[1]=total/episodes;metrics[2]=steps;metrics[3]=activity/steps;
 return episodes;
}
// Terminal choice task. No reward during observation, no action sent until readout.
extern "C" int pulse(double*w,int k,int dim,int n,int train,int cut,double eta,const uint8_t*rows,
 const double*clocks,float*out,double*metrics){
 using namespace tmnet;
 double tic=cpu(),previous=0;
 for(int e=0;e<n;e++){
   const auto row=rows+e*260;
   int delay=1<<row[0];Cells mot{};
   int a=-1;
   for(int t=0;t<=delay+1;t++){
     int o[4]={};
     if(t==delay+1)std::fill_n(o,4,2);
     else if(row[3+t]<4)o[row[3+t]]=1;
     a=mot.step(w,k,dim,o,t==delay+1?clocks+4*e:nullptr,train,t==delay+1?cut:0);
   }
   double r=a==row[2];
   if(train)mot.reward(w,k,dim,a,cut==2?previous:r,eta,0);
   previous=r;
   float* z=out+66*e;z[0]=a;z[1]=r;
   std::copy_n(mot.p,4,z+2);std::copy_n(mot.x,24,z+6);
   std::copy_n(mot.v,12,z+30);std::copy_n(mot.thr,12,z+42);std::copy_n(mot.x+24,12,z+54);
 }
 metrics[0]=cpu()-tic;return n;
}
