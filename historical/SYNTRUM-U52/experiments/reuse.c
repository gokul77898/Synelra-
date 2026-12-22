// Motor factorization. This unit uses only spike fractions, observations and experienced feedback.
#include "capacity.c"
#include <stddef.h>
typedef struct {
    double critic[16],direct[48],mask[48],sense[3],shared[3];
    double residual[48],active[48],usage[48];
    double route[4][4],deficit,surprise;
} Circuit;
enum {FULL,OPEN,UNTIED,UNIFORM,NOGROW,NOLOCAL,NOPOOL,NOBASE};
int length(void){return sizeof(Circuit)/8;}
int held(void){return offsetof(Circuit,route)/8;}
static void infer_context(Circuit *s,int a,int *past,int *now,int train){
    double prior[4],prob[4],total=0,loss=0;
    int same=1;
    for(int j=0;j<4;j++)same&=past[j]==now[j];
    for(int j=0;j<4;j++){
        prob[j]=1/(1+exp(-s->sense[past[j]]));
        double likelihood=same?prob[j]:1-prob[j];
        loss+=s->route[a][j]*(1-likelihood);
        prior[j]=(.999*s->route[a][j]+.00025)*(.01+.98*likelihood);
        total+=prior[j];
    }
    s->surprise+=.18*(loss-s->surprise);
    double grad[3]={0};
    for(int j=0;j<4;j++){
        s->route[a][j]=prior[j]/total;
        grad[past[j]]+=s->route[a][j]*(same-prob[j]);
    }
    if(train)for(int c=0;c<3;c++)s->sense[c]=CLIP(s->sense[c]+.06*grad[c],-6,6);
}
static double gain(Circuit *s){
    double lo=1,hi=0;
    for(int i=0;i<3;i++){
        double p=1/(1+exp(-s->sense[i]));lo=fmin(lo,p);hi=fmax(hi,p);
    }
    return fmin(1,1.25*(hi-lo));
}
static int race(Circuit *s,double *x,const double *clocks,int mode,double g,double scale,double *p,double *gates){
    double first=INFINITY,norm=0;
    int a=0;
    for(int m=0;m<4;m++){
        double y=0;
        for(int i=0;i<12;i++){
            int j=i*4+m;
            double q=mode==UNIFORM?.25:s->route[m][i/3];
            gates[j]=q*g;
            double common=(mode==UNTIED||mode==NOPOOL)?0:s->shared[i%3];
            double local=mode==NOLOCAL?0:s->residual[j];
            y+=x[i]*((mode==NOBASE?0:(1-g)*s->direct[j])+gates[j]*(common+local));
        }
        norm+=(p[m]=exp(scale*y));
        double t=clocks[m]*(1/p[m]);
        if(t<first){first=t;a=m;}
    }
    for(int m=0;m<4;m++)p[m]/=norm;
    return a;
}
static int reinforce_circuit(Circuit *s,double *x,int a,int last,double *p,double g,double scale,
                  double *gates,double delta,int mode,double *td,double *tl,double *ts){
    double shared[3]={0};
    int births=0;
    for(int i=0;i<12;i++)for(int m=0;m<4;m++){
        int j=i*4+m;
        double e=x[i]*(scale*((a==m)-p[m]));
        td[j]=.6*td[j]+(1-g)*e*s->mask[j];
        s->direct[j]=CLIP(s->direct[j]+.38*delta*td[j],-5,5);
        shared[i%3]+=e*gates[j];
        s->usage[j]+=x[i]*gates[j];
        if(!s->active[j]&&s->usage[j]>=25 &&mode!=NOGROW){s->active[j]=1;births++;}
        tl[j]=.6*tl[j]+e*gates[j]*s->active[j];
        s->residual[j]=CLIP(s->residual[j]+.12*delta*tl[j],-3,3);
    }
    for(int i=0;i<3;i++){
        ts[i]=.6*ts[i]+shared[i];
        s->shared[i]=CLIP(s->shared[i]+.24*delta*ts[i],-5,5);
    }
    for(int i=0;i<12;i++)s->critic[i]+=.045*delta*x[i];
    if(last>=0)s->critic[12+last]+=.045*delta;
    return births;
}
int trial(Circuit *s,int n,int train,int mode,const double *cells,const uint8_t *worlds,
          const uint8_t *maps,const double *noise,uint8_t *rec,float *activity,double *mass){
    Circuit copy=*s;
    const int d[4]={-7,1,7,-1};
    for(int e=0;e<n;e++){
        const uint8_t *env=worlds+74*e;
        uint8_t grid[49];memcpy(grid,env,49);
        int pos=env[49],items=0,last=-1,past[4],pending=0;
        double voltage[12]={0},curr[12]={0},x[12],td[48]={0},tl[48]={0},ts[3]={0};
        for(int t=0;t<24;t++){
            int ix=24*e+t,obs[4],code=0;
            for(int m=3;m>=0;m--){obs[m]=grid[pos+d[m]];code=code*3+obs[m];}
            sense(12,cells,obs,voltage,curr,x);
            if(last>=0)infer_context(s,last,past,obs,train);
            double pred=0,p[4],gates[48],g=gain(s);
            for(int j=0;j<12;j++)pred+=x[j]*s->critic[j];
            if(last>=0)pred+=s->critic[12+last];
            double scale=1-.8*CLIP((s->deficit+.42*fmax(0,s->surprise-.20)-.075)/.1,0,1);
            int a=race(s,x,noise+4*ix,mode,g,scale,p,gates);
            if(!isfinite(p[a]+pred))return 2;
            // Only the examiner consumes the mapping and physical grid.
            int dst=pos+d[maps[4*ix+a]],tile=grid[dst];
            double r=pending-.03-.2*(tile==1),delta=r-pred;
            uint8_t *row=rec+4*ix;
            row[0]=code;row[1]=a+4*tile+16*pending;row[2]=pos;
            pending=tile==2;
            if(tile!=1)pos=dst;
            if(pending){
                grid[pos]=0;int rank=env[50+items++],j=0;
                for(;j<49;j++)if(!grid[j]&&j!=pos&&rank--==0)break;
                if(j==49)return 3;
                grid[j]=2;
            }
            s->deficit=.85*s->deficit-.15*CLIP(delta,-.4,.4);
            row[3]=train?reinforce_circuit(s,x,a,last,p,g,scale,gates,delta,mode,td,tl,ts):0;
            if(!train&&memcmp(s,&copy,offsetof(Circuit,route)))return 4;
            for(int j=0;j<16;j++)mass[j]+=s->route[j/4][j%4];
            if(activity){
                float *z=activity+24*ix;
                for(int j=0;j<16;j++)z[j]=s->route[j/4][j%4];
                for(int j=0;j<4;j++)z[16+j]=p[j];
                z[20]=g;z[21]=delta;z[22]=scale;z[23]=s->surprise;
            }
            memcpy(past,obs,sizeof(past));last=a;
        }
    }
    return 0;
}
