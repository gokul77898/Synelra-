// Episode-boundary state, no global mutable variables. Historical equations from
// mistakes.py, rule_adaptation.py and retrieval.py. The examiner owns all grids.
#include <stdint.h>
#include <math.h>
#include <string.h>
#define MAX 252
#define CLIP(x,a,b) fmin(b,fmax(a,x))
typedef struct {
    double models[2][4][12][13], offset[2][4][13], loss[2], seen[2], predictor[16];
    double fast, slow, fe, se, drive;
    double route[2]; // only persistent transient during frozen tests
} Header;
int header_size(void){return sizeof(Header)/sizeof(double);}

static void infer(Header *s, const double *old, int motor, double r,
                  const double *x, int train){
    double z[2], err[2][13], loss[2], norm=1;
    for(int i=0;i<12;i++) norm+=old[i]*old[i];
    for(int k=0;k<2;k++){
        double pred[13]={0}, total=0;
        for(int i=0;i<12;i++) if(old[i])
            for(int j=0;j<13;j++)pred[j]+=old[i]*s->models[k][motor][i][j];
        for(int j=0;j<13;j++){
            double e=(j==12?r:x[j])-(pred[j]+s->offset[k][motor][j]);
            err[k][j]=e;
            if(j<12)total+=e*e;
        }
        loss[k]=total/12+.35*fmin(2,err[k][12]*err[k][12]);
        double prior=(1-.12*s->drive)*s->route[k]+.06*s->drive;
        z[k]=log(.96*prior+.02)-6*(loss[k]+1.5*fmax(0,loss[k]-s->loss[k]));
    }
    double hi=fmax(z[0],z[1]), a=exp(z[0]-hi), b=exp(z[1]-hi);
    s->route[0]=a/(a+b); s->route[1]=b/(a+b);
    if(!train)return;
    double u=pow(s->route[0],3), v=pow(s->route[1],3);
    for(int k=0;k<2;k++){
        double rho=(k?v:u)/(u+v);
        s->loss[k]+=.015*rho*(loss[k]-s->loss[k]);
        s->seen[k]+=rho;
        for(int j=0;j<13;j++){
            double *off=&s->offset[k][motor][j];
            *off=CLIP(*off+.15*rho*err[k][j]/norm,-2,2);
        }
        for(int i=0;i<12;i++) if(old[i])for(int j=0;j<13;j++){
            double *w=&s->models[k][motor][i][j];
            *w=CLIP(*w+.15*rho*old[i]*err[k][j]/norm,-2,2);
        }
    }
}

static void sense(int n, const double *cells, const int *obs, double *voltage,
                  double *rec, double *x){
    for(int i=0;i<n;i++){
        int ch=cells[2*i], on=obs[ch/3]==ch%3;
        double input=on?cells[2*i+1]:0, inhibit=on?0:.72;
        double v=voltage[i], r=rec[i], count=0;
        for(int tick=0;tick<3;tick++){
            if(!on)r*=exp(-5*.72);
            v=fmax(0,.76*v+input+r-inhibit);
            double fired=v>=1;
            v-=fired; count+=fired; r=fmin(1.35,.88*r+.37*fired);
        }
        voltage[i]=v;rec[i]=r;x[i]=count/3;
    }
}
static int decide(int n, Header *s, const double *w, const double *x,
                  const double *noise, double inverse_temp, double *p){
    int a=0;
    double best=INFINITY,total=0;
    for(int m=0;m<4;m++){
        double val=0;
        for(int i=0;i<n;i++){
            int j=i*4+m;
            val+=x[i]*(s->route[0]*w[j]+s->route[1]*w[j+4*n]);
        }
        p[m]=exp(val*inverse_temp);
        double t=noise[m]*(1./p[m]);
        if(t<best){a=m;best=t;}
        total+=p[m];
    }
    for(int m=0;m<4;m++)p[m]/=total;
    return a;
}
static void learn(int n, Header *s, double *w, const double *mask, double *trace,
                  double *prev, const double *x, int last, int a, const double *p,
                  double r, double delta, int mode, double temp, double *credit){
    s->fast=.92*s->fast+.08*r;
    s->slow=.995*s->slow+.005*r;
    s->fe=.9*s->fe+.1*delta;
    s->se=.995*s->se+.005*delta;
    double target=(s->slow-s->fast+.5*(s->se-s->fe)-.025)/.12;
    s->drive=.9*s->drive+.1*CLIP(target,0,1);
    double decay=mode==1?0:mode==2?.9:.6;
    double rate=.38*12/n;
    for(int k=0;k<2;k++)for(int i=0;i<n;i++)for(int m=0;m<4;m++){
        int j=i*4+m, l=k*4*n+j;
        if(!mask[j])continue;
        double g=s->route[k]*(x[i]*((m==a)-p[m]))*temp;
        trace[l]=decay*trace[l]+g;
        double tag=mode==3?prev[l]:trace[l];
        double next=CLIP(w[l]+rate*delta*tag,-5,5);
        // Projections of actual bounded writes on past and present score gradients.
        credit[0]+=(next-w[l])*prev[l];
        credit[1]+=(next-w[l])*g;
        credit[2]+=prev[l]*prev[l];
        credit[3]+=g*g;
        w[l]=next;prev[l]=g;
    }
    for(int i=0;i<12;i++)s->predictor[i]+=.045*delta*x[i];
    if(last>=0)s->predictor[12+last]+=.045*delta;
}

// Only this outer experiment loop knows the motor mapping. No rule input to network.
int episodes(int n,int count,int train,int mode,double *state,const double *cells,
             const double *mask,const uint8_t *worlds,const uint8_t *rules,
             const double *noise,uint8_t *record,double *audit,uint32_t *counts){
    if(n<12||n>MAX)return 1;
    Header *s=(Header *)state;
    double *w=state+header_size();
    const int d[4]={-7,1,7,-1};
    double inv=train&&mode==4?.5:1.;
    for(int e=0;e<count;e++){
        const uint8_t *env=worlds+74*e;
        uint8_t grid[49];memcpy(grid,env,49);
        int pos=env[49],pending=0,items=0,last=-1;
        double r=0,voltage[MAX]={0},rec[MAX]={0},old[12],x[MAX];
        double trace[8*MAX]={0},prev[8*MAX]={0};
        for(int t=0;t<24;t++){
            int ix=24*e+t, obs[4], code=0;
            for(int m=3;m>=0;m--){obs[m]=grid[pos+d[m]];code=code*3+obs[m];}
            sense(n,cells,obs,voltage,rec,x);
            if(t)infer(s,old,last,r,x,train);
            double pred=0,p[4];
            for(int i=0;i<12;i++)pred+=x[i]*s->predictor[i];
            if(t)pred+=s->predictor[12+last];
            int a=decide(n,s,w,x,noise+ix*4,inv,p);
            if(!isfinite(p[a]+pred))return 2;
            int dst=pos+d[rules[4*e+a]],tile=grid[dst];
            // Examiner diagnostic only. Straight two-cell food visibility beyond sensors.
            int far=0;
            for(int m=0;m<4;m++) if(!obs[m]&&grid[pos+2*d[m]]==2)far|=1<<m;
            uint8_t *log=record+4*ix;
            log[0]=code;log[1]=a+4*tile+16*pending;log[2]=pos;log[3]=far;
            r=pending-.03-.2*(tile==1);
            pending=tile==2;
            if(tile!=1)pos=dst;
            if(pending){
                grid[pos]=0;
                int rank=env[50+items++],j=0;
                for(;j<49;j++)if(!grid[j]&&j!=pos&&rank--==0)break;
                if(j==49)return 3;
                grid[j]=2;
            }
            double credit[4]={0};
            if(train)learn(n,s,w,mask,trace,prev,x,last,a,p,r,r-pred,mode,inv,credit);
            for(int i=0;i<n;i++)counts[4*i+(int)(x[i]*3)]++;
            if(audit){
                double *z=audit+22*ix;
                memcpy(z,x,12*sizeof(double));memcpy(z+12,p,4*sizeof(double));
                z[16]=pred; z[17]=s->route[0];memcpy(z+18,credit,sizeof(credit));
            }
            memcpy(old,x,sizeof(old)); last=a;
        }
    }
    return 0;
}
