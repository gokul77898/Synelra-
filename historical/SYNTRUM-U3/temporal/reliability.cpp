// Variant wrapper. Include existing simulator unmodified.
#include "../experiments/diversity.cpp"
static double heterogeneity(int*o){
 int pairs=0;
 for(int i=0;i<4;i++)for(int j=0;j<i;j++)pairs+=o[i]!=o[j];
 return pairs/5.;
}
extern "C" int predictor(double*s,int mode,int q,int count,int train,const double*cells,
 const uint8_t*rows,const double*clocks,int16_t*log,double*metrics,float*trace,int remap,double*history){
 auto *c=(reuse::Circuit*)s;
 double start=cpu(),total=0,weight=0,loss=0;
 for(int e=0;e<count;e++){
   Motor mot; World env(rows+96*e,q);
   for(int t=0;t<env.n;t++){
     int o[4],j=24*e+t;env.observe(t,o);
     if(remap)for(int&i:o)i=(i+1)%3;
     double old[3];std::copy_n(c->sense,3,old);
     int a=mot.act(s,REUSE,o,clocks+4*j,cells,train,0);
     if(t){
       double pa=heterogeneity(mot.past),pb=heterogeneity(o);
       double gain=mode==1?pa*pb:mode==2?.36:mode==3?pa:mode==4?pb:1.;
       if(train&&mode>=5){
          double h=pa*pb;
          double y=std::equal(o,o+4,mot.past);
          double joint=0;
          for(int k=0;k<3;k++){
             double prevalence=0;
             for(int j=0;j<4;j++)prevalence+=.25*(mot.past[j]==k);
             double centered=prevalence-history[1+k];
             history[4+k]+=.02*(centered*(y-history[0])-history[4+k]);
             history[1+k]+=.02*centered;
             joint+=std::abs(history[4+k]);
          }
          history[0]+=.02*(y-history[0]);
          history[7]+=.02*(y*h-history[7]);
          double rel=std::min(1.,history[7]/.08),corr=std::min(1.,joint/.04);
          gain=h*(mode==5?.25:mode==6?rel:mode==7?corr:corr*rel);
       }
       if(train&&mode)for(int i=0;i<3;i++)c->sense[i]=old[i]+gain*(c->sense[i]-old[i]);
       weight+=gain;
       bool same=std::equal(o,o+4,mot.past);
       double pr=0;
       // Reconstruct prior from initial trace saved by the examiner.
       for(int i=0;i<4;i++)pr+=trace[(j-1)*28+mot.last*4+i]/(1.+exp(-old[mot.past[i]]));
       loss+=(pr-same)*(pr-same);
     }
     double r=env.step(t,a);total+=r;
     mot.feedback(s,REUSE,o,a,r,train);
     log[3*j]=o[0]+3*o[1]+9*o[2]+27*o[3];log[3*j+1]=a;log[3*j+2]=std::lround(100*r);
     float *z=trace+j*28;
     std::copy_n(c->route[0],16,z);std::copy_n(c->sense,3,z+16);std::copy_n(mot.p,4,z+19);
     z[23]=mot.g;z[24]=mot.pred;z[25]=r;z[26]=r-mot.pred;z[27]=c->deficit;
   }
 }
 metrics[0]=cpu()-start;metrics[1]=total/count;
 metrics[2]=weight/(count*(rows[0]-1));metrics[3]=loss/(count*(rows[0]-1));return count;
}
