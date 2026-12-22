// Fixed-size backing storage. Only recruited populations transmit or receive updates.
#include "capacity.c"
#include <stddef.h>
#define K 8
enum {FIXED,ADAPT,RANDOMIZED,PERIODIC,ERRORONLY,NOPROTECT,NOPRUNE,STATIC8,INSTANT};
typedef struct {
    double active, ticks, born, swaps, rep, uncertainty, fast, slow;
    double critic[16], seen[K], excess[K], utility[K], age[K];
    double pred[K][4][13], motor[K][48], mask[K][48], demand[K][48];
    double route[K],deficit,surprise;
} Net;
int fields(void){return sizeof(Net)/8;}
int persistent(void){return offsetof(Net,route)/8;}
static void compete(Net *s,const int *past,const int *now,int command,int train,
                    int variant,double *diag){
    double total=0, error=0,prob[K],min_excess=1e9,mature=1e9;
    int N=s->active,same=1;
    for(int i=0;i<4;i++)same&=past[i]==now[i];
    for(int k=0;k<N;k++){
        double *v=s->pred[k][command],u=v[12];
        for(int j=0;j<4;j++)u+=v[3*j+past[j]];
        prob[k]=1./(1+exp(-u));
        double L=same?prob[k]:1-prob[k];
        error+=s->route[k]*(1-L);
        total+=(s->route[k]=(.9998*s->route[k]+.0002/N)*pow(.01+.98*L,.85));
        if(train){
            double cost=-log(.01+.98*L);
            double e=variant==ERRORONLY||variant==INSTANT?cost-.53:fmin(1.5,cost)-.49;
            s->excess[k]=CLIP((variant==INSTANT?0:.98*s->excess[k])+e,0,24);
            min_excess=fmin(min_excess,s->excess[k]);
            mature=fmin(mature,s->seen[k]);
        }
    }
    s->surprise+=.18*(error-s->surprise);
    double norm=0;
    for(int k=0;k<N;k++){s->route[k]/=total;norm+=pow(s->route[k],3);}
    if(!train)return;
    diag[0]=min_excess;diag[1]=mature;
    for(int k=0;k<N;k++){
        double rho=pow(s->route[k],3)/norm,*v=s->pred[k][command];
        double plastic=(variant!=FIXED && variant!=NOPROTECT)?1/(1+s->seen[k]/900.):1;
        double step=.28*plastic*rho*(same-prob[k]);
        s->seen[k]+=rho;
        v[12]=CLIP(v[12]+step,-4,4);
        for(int j=0;j<4;j++){
            int i=3*j+past[j];
            v[i]=CLIP(v[i]+step,-6,6);
        }
    }
}
static int recruit(Net *s,int variant,double lottery,double *diag,double *tag){
    int n=s->active;
    if(n==K||variant==FIXED||variant==STATIC8)return 0;
    double stalled=CLIP(1-20*(s->fast-s->slow),0,1);
    double score=diag[0]+1.8*s->rep+1.1*s->uncertainty+.8*stalled+1.2*s->surprise;
    int trigger=diag[1]>320 && diag[0]>6.0 && score>9.0;
    if(variant==ERRORONLY)trigger=diag[1]>320&&diag[0]>8;
    if(variant==INSTANT)trigger=diag[1]>320&&diag[0]>1.5;
    if(variant==RANDOMIZED)trigger=lottery<1./6203;
    if(variant==PERIODIC)trigger=(((int)s->ticks)%6203==0);
    if(!trigger)return 0;
    // Open a new circuit with neutral prediction activity. Activate 30 zero-efficacy
    // motor connections on the inherited receptor scaffold. Real feedback sets efficacy.
    for(int k=0;k<n;k++){
        s->route[k]*=.02;
        s->excess[k]=0;
    }
    s->route[n]=.98;
    for(int j=0;j<48;j++)s->mask[n][j]=s->mask[0][j];
    s->active++;s->born++;
    memset(tag,0,48*K*sizeof(double));
    return 1;
}
static int fire_race(Net *s,double *x,const double *noise,double *p,double *scale){
    double z=0,best=INFINITY;int a=0;
    *scale=1-.8*CLIP((s->deficit+.42*fmax(0,s->surprise-.20)-.075)/.1,0,1);
    for(int m=0;m<4;m++){
        double v=0;
        for(int i=0;i<12;i++){
            double eff=0;
            for(int k=0;k<s->active;k++)eff+=s->route[k]*s->motor[k][4*i+m];
            v+=x[i]*eff;
        }
        p[m]=exp(v*(*scale));z+=p[m];
        double lat=noise[m]*(1/p[m]);
        if(lat<best){a=m;best=lat;}
    }
    for(int m=0;m<4;m++)p[m]/=z;
    return a;
}
static int adapt(Net *s,int variant,double *x,int last,int a,double *p,double scale,
                 double r,double delta,double *tag,int *src,int *dest){
    s->ticks++;
    s->rep+=.09*((last==a && r<0)-s->rep);
    s->fast+=.03*(r-s->fast);s->slow+=.003*(r-s->slow);
    double peak=0;int changed=-1;
    for(int k=0;k<s->active;k++){
        peak=fmax(peak,s->route[k]);
        double share=s->route[k];
        double factor=variant==FIXED||variant==NOPROTECT?1:1/(1+s->utility[k]/450.);
        s->utility[k]+=share*fmax(0,r);
        int drop=-1,grow=-1;double lo=INFINITY,hi=-1;
        int eligible=variant!=FIXED&&variant!=NOPRUNE&&variant!=STATIC8&&share>.9;
        if(eligible)s->age[k]++;
        int change=eligible&&s->age[k]>=1024;
        for(int i=0;i<12;i++)for(int m=0;m<4;m++){
            int j=4*i+m;
            double g=share*(x[i]*(scale*((a==m)-p[m])));
            if(eligible)s->demand[k][j]+=.012*(fabs(g)-s->demand[k][j]);
            if(s->mask[k][j]){
                double *t=tag+48*k+j;
                *t=.6*(*t)+g;
                double w=CLIP(s->motor[k][j]+.38*factor*delta*(*t),-5,5);
                s->motor[k][j]=w;
                double cost=fabs(w)+s->demand[k][j];
                if(change&&cost<lo){lo=cost;drop=j;}
            }else if(change&&s->demand[k][j]>hi){hi=s->demand[k][j];grow=j;}
        }
        if(change){
            s->age[k]=0;
            if(lo<.12 && hi>.002 && drop>=0 && grow>=0){
                s->mask[k][drop]=0;s->motor[k][drop]=0;
                s->mask[k][grow]=1;s->motor[k][grow]=0;
                tag[48*k+drop]=tag[48*k+grow]=0;
                s->swaps++;changed=k;*src=drop;*dest=grow;
            }
        }
    }
    s->uncertainty+=.08*(1-peak-s->uncertainty);
    for(int j=0;j<12;j++)s->critic[j]+=.045*delta*x[j];
    if(last>=0)s->critic[12+last]+=.045*delta;
    return changed;
}
int session(Net *s,int n,int train,int variant,const double *cells,const uint8_t *worlds,
            const uint8_t *maps,const double *noise,const double *lottery,
            uint8_t *rec,float *activity,double *sums){
    if(s->active<2||s->active>K||n<=0)return 1;
    Net copy=*s;
    const int d[4]={-7,1,7,-1};
    for(int e=0;e<n;e++){
        const uint8_t *env=worlds+74*e;
        uint8_t grid[49];memcpy(grid,env,49);
        int pos=env[49],items=0,last=-1,past[4],pending=0;
        double voltage[12]={0},curr[12]={0},x[12],tag[K*48]={0};
        for(int t=0;t<24;t++){
            int ix=24*e+t,obs[4],code=0;
            for(int m=3;m>=0;m--){obs[m]=grid[pos+d[m]];code=code*3+obs[m];}
            sense(12,cells,obs,voltage,curr,x);
            double diag[2]={0},pred=0,scale,p[4];int birth=0,src=0,dest=0;
            if(last>=0){
                sums[0]+=s->active;
                compete(s,past,obs,last,train,variant,diag);
                if(train)birth=recruit(s,variant,lottery[ix],diag,tag);
            }
            for(int j=0;j<12;j++)pred+=x[j]*s->critic[j];
            if(last>=0)pred+=s->critic[12+last];
            int a=fire_race(s,x,noise+4*ix,p,&scale);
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
            int swap=train?adapt(s,variant,x,last,a,p,scale,r,delta,tag,&src,&dest):-1;
            if(!train&&memcmp(s,&copy,offsetof(Net,route)))return 4;
            int top=0;
            for(int k=0;k<s->active;k++){
                sums[2+k]+=s->route[k];
                if(s->route[k]>s->route[top])top=k;
            }
            sums[1]+=s->active;
            row[3]=top+8*birth+16*(swap>=0);
            if(activity){
                float *z=activity+ix*24;
                for(int k=0;k<K;k++)z[k]=s->route[k];
                for(int m=0;m<4;m++)z[8+m]=p[m];
                z[12]=diag[0];z[13]=diag[1];z[14]=s->rep;z[15]=s->uncertainty;
                z[16]=s->fast-s->slow;z[17]=s->surprise;z[18]=delta;z[19]=scale;
                z[20]=s->active;z[21]=swap;z[22]=src;z[23]=dest;
            }
            memcpy(past,obs,sizeof(past));last=a;
        }
    }
    return 0;
}
