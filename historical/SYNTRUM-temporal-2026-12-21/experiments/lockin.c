// Reuse historical sensing, routing, reward and world equations without editing them.
#include "capacity.c"
enum { WEAK=1, THRESH=2, EXPLORE=4, SUPPRESS=8, RATE=16, RESET=32,
       NORM=64, CLAMP=128, MATCH=256, FAST=512, SCALE=1024, NEG=2048 };
typedef struct {double deficit, surprise, freq[4], fatigue[4], alarm;} Activity;
int state_length(void){return sizeof(Activity)/sizeof(double);}

// Learn action-conditioned receptor persistence. The 13th output of each existing
// predictor is repurposed for this channel, no label or mapping input.
static double match(Header *s,int *past,int a,const int *obs,int train,int mode){
    int same=1;
    double prob[2],mass[2],error=0;
    for(int i=0;i<4;i++)same &= past[i]==obs[i];
    for(int k=0;k<2;k++){
        double u=s->offset[k][a][12];
        for(int i=0;i<4;i++)u+=s->models[k][a][3*i+past[i]][12];
        prob[k]=1/(1+exp(-u));
        double likelihood=same?prob[k]:1-prob[k];
        error+=s->route[k]*(1-likelihood);
        mass[k]=((mode&NEG)?.5:(.9998*s->route[k]+.0001))*pow(.01+.98*likelihood,.85);
    }
    for(int k=0;k<2;k++)s->route[k]=mass[k]/(mass[0]+mass[1]);
    if(train){
        double u=pow(s->route[0],3),v=pow(s->route[1],3);
        for(int k=0;k<2;k++){
            double resp=(k?v:u)/(u+v);
            double dw=.28*resp*(same-prob[k]);
            s->seen[k]+=resp;
            double *b=&s->offset[k][a][12];
            *b=CLIP(*b+dw,-4,4);
            for(int i=0;i<4;i++){
                double *w=&s->models[k][a][3*i+past[i]][12];
                *w=CLIP(*w+dw,-6,6);
            }
        }
    }
    return error;
}
static double level(Activity *q,int mode){
    if(mode&CLAMP)return 1;
    double excess=(mode&MATCH)?fmax(0,q->surprise-.20):0;
    return CLIP((q->deficit+.42*excess-.075)/.10,0,1);
}
static int motor(int n,Header *s,Activity *q,double *w,double *x,const double *noise,
                 int mode,double drive,double *p,double *factor,double *z){
    double top=-INFINITY, sum=0,best=INFINITY;
    int winner=0,a=0;
    for(int m=0;m<4;m++){
        double v=0,mag=0;
        for(int i=0;i<n;i++){
            int j=4*i+m;
            double eff=s->route[0]*w[j]+s->route[1]*w[j+4*n];
            v+=x[i]*eff;
            mag+=eff*eff;
        }
        double f=(mode&WEAK)?1-.80*drive:1;
        if(mode&NORM)f*=1-drive*(1-1/sqrt(1+mag/4));
        factor[m]=f;
        p[m]=v*f;
        if(mode&THRESH)p[m]-=drive*q->fatigue[m]*3;
        if(p[m]>top){winner=m;top=p[m];}
    }
    if(mode&SUPPRESS)p[winner]-=drive*4;
    double mix=(mode&EXPLORE)?.85*drive:0;
    for(int m=0;m<4;m++){p[m]=exp(p[m]);sum+=p[m];}
    for(int m=0;m<4;m++){
        p[m]/=sum;
        double t=noise[m]*(1./((1-mix)*p[m]+mix*.25));
        if(t<best){a=m;best=t;}
    }
    double posterior=(1-mix)*p[a]/((1-mix)*p[a]+.25*mix);
    for(int m=0;m<4;m++){
        factor[m]*=posterior*((m==a)-p[m]);
        p[m]=(1-mix)*p[m]+mix*.25;
        q->fatigue[m]=.65*q->fatigue[m]+(m==a);
        q->freq[m]=.94*q->freq[m]+.06*(m==a);
    }
    z[0]=drive;z[1]=q->deficit;z[2]=q->surprise;
    return a;
}
static void update(int n,Header *s,Activity *q,double *w,const double *mask,double *trace,
                   double *x,int last,int a,double *factor,double r,double delta,int mode,
                   double strength,int train,double *z){
    double alpha=(mode&FAST)?1:.15;
    q->deficit=(1-alpha)*q->deficit-alpha*CLIP(delta,-.4,.4);
    q->alarm=level(q,mode);
    if(!train)return;
    s->fast=.92*s->fast+.08*r;s->slow=.995*s->slow+.005*r;
    s->fe=.9*s->fe+.1*delta;s->se=.995*s->se+.005*delta;
    double target=(s->slow-s->fast+.5*(s->se-s->fe)-.025)/.12;
    s->drive=.9*s->drive+.1*CLIP(target,0,1);
    double rate=.38*12/n;
    if(mode&RATE)rate*=1+4*strength;
    if(mode&SCALE)rate*=.65;
    for(int k=0;k<2;k++)for(int i=0;i<n;i++)for(int m=0;m<4;m++){
        int j=i*4+m,l=k*4*n+j;
        if(!mask[j])continue;
        double g=s->route[k]*(x[i]*factor[m]);
        trace[l]=.6*trace[l]+g;
        double next=CLIP(w[l]+rate*delta*trace[l],-5,5);
        double dw=next-w[l];
        z[0]+=g*g;z[1]+=trace[l]*trace[l];z[2]+=dw*dw;z[3]+=dw*g;
        z[4]+=fabs(w[l])>=5;z[5]+=fabs(w[l]);
        w[l]=next;
    }
    for(int i=0;i<12;i++)s->predictor[i]+=.045*delta*x[i];
    if(last>=0)s->predictor[12+last]+=.045*delta;
}
int trials(int n,int count,int train,int mode,double *state,const double *cells,
           const double *mask,const uint8_t *worlds,const uint8_t *rules,
           const double *noise,uint8_t *record,double *audit){
    if(n<12||n>28)return 1;
    Header *s=(Header *)state;
    double *w=state+header_size();
    Activity *q=(Activity *)(w+8*n);
    const int d[4]={-7,1,7,-1};
    for(int e=0;e<count;e++){
        const uint8_t *env=worlds+74*e;
        uint8_t grid[49];memcpy(grid,env,49);
        int pos=env[49],pending=0,items=0,last=-1,past[4];
        double r=0,voltage[MAX]={0},rec[MAX]={0},old[12],x[MAX],trace[8*MAX]={0};
        for(int t=0;t<24;t++){
            int ix=24*e+t,obs[4],code=0;
            for(int m=3;m>=0;m--){obs[m]=grid[pos+d[m]];code=code*3+obs[m];}
            double z[19]={0};
            if((mode&RESET)&&level(q,mode)>.5){
                memset(voltage,0,n*sizeof(double));memset(rec,0,n*sizeof(double));
                memset(trace,0,8*n*sizeof(double));s->route[0]=s->route[1]=.5;
                last=-1;
            }
            sense(n,cells,obs,voltage,rec,x);
            if(last>=0){
                if(mode&MATCH){
                    double error=match(s,past,last,obs,train,mode);
                    double alpha=(mode&FAST)?1:.18;
                    q->surprise+=alpha*(error-q->surprise);
                } else infer(s,old,last,r,x,train);
            }
            double pred=0,p[4],factor[4];
            for(int i=0;i<12;i++)pred+=x[i]*s->predictor[i];
            if(last>=0)pred+=s->predictor[12+last];
            double strength=level(q,mode);
            int a=motor(n,s,q,w,x,noise+ix*4,mode,strength,p,factor,z+7);
            if(!isfinite(p[a]+pred))return 2;
            int dst=pos+d[rules[4*ix+a]],tile=grid[dst];
            uint8_t *log=record+3*ix;
            log[0]=code;log[1]=a+4*tile+16*pending;log[2]=pos;
            r=pending-.03-.2*(tile==1);pending=tile==2;
            if(tile!=1)pos=dst;
            if(pending){
                grid[pos]=0;
                int rank=env[50+items++],j=0;
                for(;j<49;j++)if(!grid[j]&&j!=pos&&rank--==0)break;
                if(j==49)return 3;
                grid[j]=2;
            }
            memcpy(z,p,4*sizeof(double));z[4]=pred;z[5]=r-pred;z[6]=s->route[0];
            update(n,s,q,w,mask,trace,x,last,a,factor,r,r-pred,mode,strength,train,z+10);
            z[16]=q->freq[a];z[17]=q->fatigue[a];z[18]=q->alarm;
            if(audit)memcpy(audit+19*ix,z,sizeof(z));
            memcpy(old,x,sizeof(old));memcpy(past,obs,sizeof(past));last=a;
        }
    }
    return 0;
}
