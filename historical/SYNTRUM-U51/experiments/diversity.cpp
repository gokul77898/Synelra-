#include "diverse_policy.hpp"
#include <math.h>
#include <stdint.h>
#include <stddef.h>
#include <time.h>
namespace reuse {
#include "reuse.c"
}
namespace expand {
#include "expansion.c"
}
extern "C" double check_gradient(int a,double*w,int length,double*dw){
    Frame f[T]{};double adv[T],objective=0;
    for(int t=0;t<length;t++){
        for(int j=0;j<4;j++)f[t].x[3*j+((t*t+j+t*j)%3)]=1;
        f[t].x[12]=1;forward(a,w,f,t);
        f[t].action=(t*3+1)%4;
        double u=.35*(t%4)-.4;
        adv[t]=u;
        objective+=u*log(f[t].p[f[t].action]);
        if(a==AC)objective+=.5*u*f[t].value;
    }
    gradient(a,w,f,length,adv,dw);return objective;
}
// Environment-private variables are inaccessible to the functions that select actions.
struct World{
    const uint8_t* row;
    int task,n,pos,pending=0,items=0,stock=3,state=0,first=0;
    uint8_t grid[49];
    const int dir[4]={-7,1,7,-1};
    World(const uint8_t* r,int q):row(r),task(q),n(r[0]),pos(r[50]){
        if(!q)memcpy(grid,r+1,49);
    }
    void observe(int t,int* x){
        std::fill_n(x,4,0);
        switch(task){
        case 0:for(int j=0;j<4;j++)x[j]=grid[pos+dir[j]];break;
        case 1:if(t<2)x[row[1+t]]=1;
               else if(t>=n-2)std::fill_n(x,4,t==n-2?1:2);
               break;
        case 2:if(t==0||t==n-1)x[row[t?2:1]]=1;break;
        case 3:if(t==0)x[row[1]]=1;break;
        case 4:x[0]=row[1+t]%2;x[1]=row[1+t]/2;x[2]=row[30+t]+1;x[3]=row[60+t];break;
        case 5:if(!t)x[row[1]]=1;break;
        case 6:x[0]=row[1+t];x[1]=row[25+t];x[2]=std::min(stock,2);x[3]=t==n-1;break;
        case 7:if(!t)x[row[1]]=1;
               else if(t==n-1)x[state]=2;
               break;
        }
    }
    double step(int t,int a){
        const auto label=row+80;
        switch(task){
        case 0:{
            int dst=pos+dir[label[a]],tile=grid[dst];
            double r=pending-.03-.2*(tile==1);pending=tile==2;
            if(tile!=1)pos=dst;
            if(pending){
                grid[pos]=0;int rank=row[51+items++],j=0;
                for(;j<49;j++)if(!grid[j]&&j!=pos&&rank--==0)break;
                if(j==49)return NAN;
                grid[j]=2;
            }
            return r;}
        case 1:return t>=n-2 && a==label[row[t-(n-2)+1]];
        case 2:return t==n-1 && a==label[(4+row[2]-row[1])%4];
        case 3:if(!t)first=a;return t==n-1 && first==label[row[1]];
        case 4:return a==label[(row[1+t]+2*row[30+t])%4];
        case 5:return a==label[row[1]^(t%2)];
        case 6:{
            int choice=label[a],cost=(choice&1)+(choice>>1);
            if(cost>stock)return 0;
            stock-=cost;return ((choice&1)?row[49+t]:0)+((choice&2)?row[61+t]:0);}
        case 7:
            if(!t){first=a;state=(row[1]+label[a])%4;}
            return t==n-1 && state<2 && a==row[84+state];
        }
        return NAN;
    }
};
struct Motor {
    int last=-1,past[4];
    double voltage[12]={},curr[12]={},x[12],p[4],pred,scale,g,gates[48];
    double td[48]={},tl[48]={},ts[3]={},tag[384]={};
    int act(double*s,int agent,int*obs,const double*clock,const double*cells,bool learn,int cut){
        auto *c=(reuse::Circuit*)s;auto *b=(expand::Net*)s;
        reuse::sense(12,cells,obs,voltage,curr,x);
        if(cut>=10&&cut<14)std::fill_n(x+3*(cut-10),3,0.);
        if(last>=0){
            if(agent==EXPAND){
                double diag[2]={};
                expand::compete(b,past,obs,last,learn,expand::ADAPT,diag);
                if(learn)expand::recruit(b,expand::ADAPT,0.,diag,tag);
            }else reuse::infer_context(c,last,past,obs,learn);
        }
        auto critic=agent==EXPAND?b->critic:c->critic;
        pred=dot(critic,x,12)+(last>=0?critic[12+last]:0);
        if(agent==EXPAND)return expand::fire_race(b,x,clock,p,&scale);
        g=reuse::gain(c);
        scale=1-.8*CLIP((c->deficit+.42*fmax(0,c->surprise-.20)-.075)/.1,0,1);
        return reuse::race(c,x,clock,cut,g,scale,p,gates);
    }
    void feedback(double*s,int agent,int*obs,int a,double r,bool learn){
        double delta=r-pred;
        if(agent==EXPAND){
            auto *b=(expand::Net*)s;
            b->deficit=.85*b->deficit-.15*CLIP(delta,-.4,.4);
            int i,j;
            if(learn)expand::adapt(b,expand::ADAPT,x,last,a,p,scale,r,delta,tag,&i,&j);
        }else{
            auto *c=(reuse::Circuit*)s;
            c->deficit=.85*c->deficit-.15*CLIP(delta,-.4,.4);
            if(learn)reuse::reinforce_circuit(c,x,a,last,p,g,scale,gates,delta,
                            agent==NOGROW?reuse::NOGROW:reuse::FULL,td,tl,ts);
        }
        last=a;std::copy_n(obs,4,past);
    }
};
static double cpu(){
    timespec t;
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t);
    return t.tv_sec+1.e-9*t.tv_nsec;
}
extern "C" int dims(int a){
    if(a==EXPAND)return sizeof(expand::Net)/8;
    if(a==REUSE||a==NOGROW||a==DISABLED)return sizeof(reuse::Circuit)/8;
    return a==RANDOM?1:4*npar(a)+2;
}
extern "C" int stack_bytes(){return sizeof(Frame)*T+sizeof(Motor)+sizeof(World);}
extern "C" int batch(double*s,int agent,int task,int count,int training,int cut,int shuffle,double budget,
 const double*cells,const uint8_t*rows,const double*clocks,const uint8_t*perm,int16_t*log,double*metrics,float*trace){
    bool learn=training&&agent!=DISABLED&&agent!=RANDOM;
    bool syn=agent<=NOGROW||agent==DISABLED;
    if(npar(agent)>P)return -12;
    int protected_size=syn?(agent==EXPAND?1624:262):dims(agent);
    double copy[1634];memcpy(copy,s,8*protected_size);
    double prev[T]={},tic=cpu(),sum=0,concentration=0,gs=0;
    int episodes=0,decisions=0;
    for(int e=0;e<count;e++){
        World env(rows+96*e,task);Frame seq[T]{};Motor mot;
        double rewards[T]={};
        if(env.n<1||env.n>T)return -1;
        for(int t=0;t<env.n;t++){
            int o[4],a=0,j=T*e+t;
            env.observe(t,o);
            for(int i:o)if(i<0||i>2)return -2;
            auto clock=clocks+4*j;
            auto&f=seq[t];
            if(syn){
                a=mot.act(s,agent,o,clock,cells,learn,cut);
                std::copy_n(mot.p,4,f.p);gs+=agent==EXPAND?0:mot.g;
            }else{
                for(int i=0;i<4;i++)f.x[3*i+o[i]]=1;
                f.x[12]=1;
                if(agent!=RANDOM)forward(agent,s,seq,t);
                else std::fill_n(f.p,4,.25);
                for(int i=1;i<4;i++)if(clock[i]/f.p[i]<clock[a]/f.p[a])a=i;
            }
            if(!std::isfinite(f.p[a])||f.p[a]<=0)return -3;
            concentration+=*std::max_element(f.p,f.p+4);
            double r=env.step(t,a);
            if(!std::isfinite(r))return -4;
            rewards[t]=r;sum+=r;decisions++;
            double delivered=shuffle?prev[perm[j]]:r;
            f.action=a;f.reward=delivered;
            if(syn)mot.feedback(s,agent,o,a,delivered,learn);
            if(!learn&&memcmp(copy,s,8*protected_size))return -5;
            log[3*j]=o[0]+3*o[1]+9*o[2]+27*o[3];log[3*j+1]=a;log[3*j+2]=std::lround(r*100);
            if(trace){
                float*z=trace+36*j;
                for(int i=0;i<12;i++)z[i]=mot.x[i];
                for(int i=0;i<4;i++)z[12+i]=f.p[i];
                if(syn&&agent!=EXPAND)for(int i=0;i<16;i++)z[16+i]=s[262+i];
                z[32]=mot.pred;z[33]=mot.scale;z[34]=syn&&agent!=EXPAND?mot.g:0;z[35]=delivered;
            }
        }
        if(!syn&&learn)update(agent,s,seq,env.n);
        if(shuffle)std::copy_n(rewards,env.n,prev);
        episodes++;
        if(budget>0&&cpu()-tic>=budget)break;
    }
    metrics[0]=cpu()-tic;metrics[1]=sum/episodes;metrics[2]=concentration/decisions;
    metrics[3]=gs/decisions;metrics[4]=decisions;
    return episodes;
}
