using namespace united;
static_assert(sizeof(Brain)==30181*8);
static_assert(sizeof(Learned)==25632*8);
enum Memory{OLD,OFF,REVERSIBLE,ACCUMULATE,UNCERTAIN,SELECTIVE,TIMES,CONTRARY,CONTINUITY,CHANCE};
enum Credit{NOW,FAST,DUAL,STORE_ONLY,UPDATE_ONLY,RETRO,LOTTERY};
constexpr int mode=536870912+131072+4096;
constexpr int options=LONG|STABLE|STORE|RECALL;
struct Decision{
 double x[F]{},p[4]{},score,g,info,prior,err,delta,lambda,blend;
 Event src{};
 int action;
};
inline void choose(Brain& b,Decision& d,int*o,const double*clock,double*proj,bool learn,int mem,
                   double*m,double forced,double coin){
 auto&t=b.t;d.prior=t.novel;
 b.observe(o,learn,mode,m);
 double err=0,contrast=0,change=0;
 for(int i=0;i<N;i++){
  double y=t.on[i]-t.pred[i];err+=y*y/N;
  double avg=0;for(int j=i%3;j<N;j+=3)avg+=.25*(t.on[j]>0);
  double h=(t.on[i]>0)-avg;contrast+=h*h;
  change+=std::abs(t.on[i]-t.prev[i])/N;
 }
 d.info=contrast/(contrast+.15);d.err=err;d.delta=change;
 bool active=*std::max_element(t.u,t.u+4)>.5;
 double distance=b.surprise51(learn&&active);
 for(int j=2;j>=0;j--){
  t.history5[j+3]=t.history5[j];t.history5[j]=0;
  for(int i=j;i<N;i+=3)t.history5[j]+=.25*(t.on[i]>0);
 }
 d.score=active?distance/(1+12*d.prior):0;
 double past=t.acc,x=err/(.025+d.prior);
 t.acc=.8*past+.2*std::clamp(x-1.,0.,2.);
 double g=std::clamp((d.score-.065)/.06,0.,1.)*(1./(1.+past));
 double conflict=d.info*std::clamp((x-.65)/1.2,0.,1.);
 double z=t.evidence;
 t.evidence=.7*z+.3*conflict;
 switch(mem){
  case OFF:g=0;break;
  case ACCUMULATE:g=std::clamp(.45*g+1.25*z,0.,1.);break;
  case UNCERTAIN:g/=1+16*d.prior;break;
  case CONTRARY:g*=conflict;break;
  case CONTINUITY:case CHANCE:
   g=std::clamp((g*.5+.72*conflict+.45*z)*d.info/(1+2*d.prior),0.,1.);break;
 }
 if(forced>=0){assert(!learn);g=forced;}
 d.g=g;
 bool reversible=mem==REVERSIBLE||mem==SELECTIVE||mem==TIMES||mem>=CONTINUITY;
 double aa[N],bb[N],pool=t.pool;
 if(reversible){std::copy_n(t.a,N,aa);std::copy_n(t.b,N,bb);}
 if(g>0){
  if(!reversible)for(double &e:t.tag)e*=1-g;
  for(int i=0;i<N;i++){
   double ga=g,gb=g;
   if(mem==SELECTIVE||mem>=CONTINUITY){
    double match=mem==CHANCE?double(t.on[(i+int(12*coin))%12]>0):double(t.on[i]>0);
    ga*=1.-match;gb*=match;
   }
   t.a[i]*=1-ga;t.b[i]*=1-gb;
  }
  if(!reversible)t.pool+=g*(1-t.pool);
  for(double &u:t.u)u*=1-g;
  for(double &h:t.prev)h*=1-g;
  t.feedback*=1-g;t.density*=1-g;
 }
 b.infer(learn,proj,mode);b.features(d.x,mode);
 if(reversible){
  // Preserve the unsuppressed recurrent write. Inhibition affects the readout only.
  double gate=contrast/(contrast+.12);
  for(int i=0;i<N;i++){
   t.a[i]=bound((mem==TIMES?.9997:.998)*aa[i]+pool*d.x[i],1.);
   t.b[i]=(mem==TIMES?.95:.998)*(1-gate)*bb[i]+gate*d.x[i];
  }
 }
 d.action=b.decide(d.x,clock,d.p,mode,options);
}
inline void attribute(Brain& b,Decision&d,int credit,double coin){
 auto&t=b.t;
 Event now{};
 std::copy_n(d.x,36,now.x);std::copy_n(t.gate,12,now.gate);
 std::copy_n(d.p,4,now.p);std::copy_n(t.u,4,now.u);
 now.fast=now.slow=.015+d.info;
 int best=0;double top=-1;
 for(int j=0;j<4;j++){
  Event&e=t.events[j];e.fast*=.90;e.slow*=.998;e.age++;
  double score=credit==FAST?e.fast:credit==DUAL?e.slow:.25*e.fast+.75*e.slow;
  if(j==d.action&&score<=now.fast){e=now;score=now.fast;}
  if(score>top){top=score;best=j;}
 }
 d.src=now;d.blend=0;
 if(credit!=NOW&&top>.04){
  if(credit==LOTTERY){
   int valid[4],n=0;
   for(int j=0;j<4;j++)if(t.events[j].slow>0)valid[n++]=j;
   best=valid[int(coin*n)];
  }
  d.src=t.events[best];
  if(credit!=STORE_ONLY)d.blend=.7*std::min(1.,top);
 }
 d.lambda=.94/(1+t.novel)*(1-t.density);
}
extern "C" int run52(Brain*b,double*projection,int learn,int mem,int cr,int n,
 const uint8_t*q,const uint8_t*rows,const double*clocks,const double*coins,
 const int*events,const double*external,float*log,double*stats,double*trace,const double*forced,int lag){
 Learned before=b->l;double start=cpu();int idx=0;
 double feedback[64]{};int filled=0;
 for(int i=0;i<n;i++){
  World world(rows+96*i,q[i]);
  int count=events?1:world.n;
  for(int j=0;j<count;j++,idx++){
   Decision d{};int o[4];
   if(!events)world.observe(j,o);
   else for(int k=0;k<4;k++)o[k]=events[6*i+k];
   choose(*b,d,o,clocks+4*idx,projection,learn,mem,stats,forced?forced[idx]:-1,coins[2*idx]);
   attribute(*b,d,cr,coins[2*idx+1]);
   double r=0;
   if(!events)r=world.step(j,d.action);
   else{
    // Independent evaluator, observations and current action have already been processed.
    int source=events[6*i+4];int correct=events[6*i+5];
    r=external[i];
    if(source>=0){assert(source<=idx);r+=((source==idx?d.action:int(log[source*16+1]))==correct);}
   }
   if(!std::isfinite(r))return -1;
   double pay=r;
   if(lag){
    if(filled<64){feedback[filled++]=r;pay=0;}
    else{int slot=int(64*coins[2*idx]);pay=feedback[slot];feedback[slot]=r;}
   }
   auto &t=b->t;
   double *diag=trace?trace+idx*264:nullptr;
   if(diag){
    std::copy_n(b->l.weights,48,diag+144);std::copy_n(t.on,12,diag+240);std::copy_n(d.p,4,diag+252);
    std::copy_n(t.a,8,diag+256);
   }
   b->receive(d.x,d.p,pay,learn,mode,.043,stats,options,d.src,d.blend,diag,cr==UPDATE_ONLY);
   if(diag)std::copy_n(b->l.weights,48,diag+192);
   if(!learn&&memcmp(&before,&b->l,sizeof(before)))return -2;
   float*dst=log+idx*16;
   dst[0]=o[0]+3*o[1]+9*o[2]+27*o[3];dst[1]=d.action;dst[2]=r;dst[3]=d.g;
   dst[4]=d.src.age;dst[5]=std::max_element(d.src.u,d.src.u+4)-d.src.u;
   dst[6]=d.lambda;dst[7]=d.blend;dst[8]=d.info;dst[9]=d.score;dst[10]=d.prior;dst[11]=d.err;
   for(int a=0;a<4;a++)dst[12+a]=d.p[a];
  }
 }
 stats[0]=cpu()-start;return idx;
}
