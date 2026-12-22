// Reuse the registered neural functions. Only the examiner controls worlds and probes.
#include <stddef.h>
#include "lockin.c"
enum { ORDINARY, NOEVIDENCE, RANDOM, SHUFFLE, BANK0, BANK1 };
enum { STATIC, MOVING, CORRUPT, DELAYED };
int examine(int count,int train,int mode,int arm,int stress,int local,
    double *state,const double *cells,const double *mask,const uint8_t *worlds,
    const uint8_t *rules,const double *noise,const uint8_t *aux,uint8_t *out,double *audit){
    if(count<1||arm<0||arm>5||(train&&arm))return 1;
    Header *s=(Header*)state;
    double *w=state+header_size();
    Activity *q=(Activity*)(w+96);
    Header copy=*s;
    double saved[96]; memcpy(saved,w,sizeof(saved));
    const int d[4]={-7,1,7,-1};
    int donor[23]={0};
    for(int e=0;e<count;e++){
        const uint8_t *env=worlds+74*e;
        int pos=env[49],items=0,last=-1,past[4],history[23],pays[27]={0};
        uint8_t grid[49];memcpy(grid,env,49);
        double r=0,voltage[12]={0},rec[12]={0},old[12],x[12],trace[96]={0};
        if(local)q->deficit=q->surprise=0;
        for(int t=0;t<24;t++){
            int ix=e*24+t,obs[4],code=0,real=0;
            const uint8_t *u=aux+ix*8;
            if(stress==MOVING && t && t%5==0){
                int a=-1,b=-1;
                for(int j=0;j<49;j++){
                    int cell=(u[6]+j)%49;
                    if(cell/7>0&&cell/7<6&&cell%7>0&&cell%7<6&&grid[cell]==1){a=cell;break;}
                }
                for(int j=0;j<49;j++){
                    int cell=(u[7]+j)%49;
                    if(grid[cell]==0&&cell!=pos){b=cell;break;}
                }
                if(a<0||b<0)return 2;
                grid[a]=0;grid[b]=1;
            }
            for(int j=3;j>=0;j--){
                int val=grid[pos+d[j]];
                real=real*3+val;
                obs[j]=(val+(stress==CORRUPT?u[j]:0))%3;
                code=code*3+obs[j];
            }
            double z[19]={0};
            sense(12,cells,obs,voltage,rec,x);
            if(last>=0){
                if(mode&MATCH){
                    int same=1;
                    for(int j=0;j<4;j++)same&=past[j]==obs[j];
                    history[t-1]=same;
                    if(arm==NOEVIDENCE||(arm==SHUFFLE&&!e)){
                        for(int j=0;j<2;j++)s->route[j]=.9998*s->route[j]+.0001;
                    }else{
                        int shuffled[4];
                        memcpy(shuffled,past,sizeof(shuffled));
                        // match() uses only equality of consecutive receptor arrays.
                        // Reuse the previous episode's actual, permuted equality outcomes.
                        if(arm==SHUFFLE&&!donor[u[4]])shuffled[0]=(past[0]+1)%3;
                        double err=match(s,past,last,arm==SHUFFLE?shuffled:obs,train,mode);
                        q->surprise+=.18*(err-q->surprise);
                    }
                }else infer(s,old,last,r,x,train);
            }
            if(arm==RANDOM||arm==BANK0||arm==BANK1){
                s->route[0]=arm==RANDOM?u[5]:(arm==BANK0);
                s->route[1]=1-s->route[0];
            }
            double pred=0,p[4],factor[4];
            for(int i=0;i<12;i++)pred+=x[i]*s->predictor[i];
            if(last>=0)pred+=s->predictor[12+last];
            double strength=level(q,mode);
            int a=motor(12,s,q,w,x,noise+ix*4,mode,strength,p,factor,z+7);
            if(!isfinite(p[a]+pred))return 3;
            int dst=pos+d[rules[4*ix+a]],tile=grid[dst];
            uint8_t *log=out+4*ix;
            log[0]=code;log[1]=a+4*tile+16*pays[t];log[2]=pos;log[3]=real;
            r=pays[t]-.03-.2*(tile==1);
            if(tile!=1)pos=dst;
            if(tile==2){
                pays[t+(stress==DELAYED?3:1)]=1;
                grid[pos]=0;
                int rank=env[50+items++],j=0;
                for(;j<49;j++)if(!grid[j]&&j!=pos&&rank--==0)break;
                if(j==49)return 4;
                grid[j]=2;
            }
            update(12,s,q,w,mask,trace,x,last,a,factor,r,r-pred,mode,strength,train,z+10);
            if(!train&&(memcmp(s,&copy,offsetof(Header,route))||memcmp(w,saved,sizeof(saved))))return 5;
            double *y=audit+8*ix;
            memcpy(y,p,sizeof(p));y[4]=s->route[0];y[5]=strength;y[6]=r-pred;y[7]=q->surprise;
            memcpy(old,x,sizeof(old));memcpy(past,obs,sizeof(past));last=a;
        }
        if(arm==SHUFFLE)memcpy(donor,history,sizeof(donor));
    }
    return 0;
}
