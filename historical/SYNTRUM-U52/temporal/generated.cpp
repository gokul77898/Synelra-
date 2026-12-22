// Small recurrent and causal self-attention policies. All gradients are episode BPTT.
// No task features, rewards or environment labels enter the forward pass.
#include <cmath>
#include <algorithm>
#include <cstring>
using std::exp;
using std::tanh;
constexpr int T=24, P=1600, H=30;
enum Agent {EXPAND,REUSE,NOGROW,RNN,GRU,ATTN,PG,AC,DISABLED,RANDOM,RNNBIG,GRUBIG,ATTNBIG,LSTM};
inline int width(int a){int n[]={30,15,14,13,11,5,6,4};return n[a];}
inline int kind(int a){int b[]={RNN,GRU,ATTN,LSTM};return b[a%4];}
inline int npar(int a){
    int h=width(a);
    switch(kind(a)){
        case RNN:return h*(13+h)+4*(h+1);
        case LSTM:return 4*h*(13+h)+4*(h+1);case GRU:return 3*h*(13+h)+4*(h+1);
        case ATTN:return 16*h+6*h*h;
        case AC:return 65;case PG:return 52;default:return 0;
    }
}
struct Frame{
    double x[13],h[H],z[H],r[H],cand[H],q[H],k[H],u[H],mix[H],skip[H],ff[H],att[T],inv;
    double dk[H],du[H],p[4],value,reward;int action;
};
inline double dot(const double*w,const double*x,int n){
    double v=0;for(int i=0;i<n;i++)v+=w[i]*x[i];return v;
}
inline void mv(const double*w,const double*x,double*y,int n,int m){
    for(int i=0;i<n;i++)y[i]=dot(w+i*m,x,m);
}
inline void back(const double*w,double*dw,const double*x,const double*dy,double*dx,int n,int m){
    for(int i=0;i<n;i++)for(int j=0;j<m;j++){
        dw[i*m+j]+=dy[i]*x[j];if(dx)dx[j]+=dy[i]*w[i*m+j];
    }
}
inline double sigmoid(double x){return 1/(1+exp(-x));}
static void forward(int agent,const double*w,Frame*seq,int t){
    Frame& f=seq[t];int b=kind(agent),h=width(agent),off=0;
    const double zero[H]={};auto prev=t?seq[t-1].h:zero;
    if(b==LSTM){
        int m=h+13;
        for(int i=0;i<h;i++){
            double val[4];
            for(int j=0;j<4;j++){
                auto row=w+(i+h*j)*m;
                val[j]=dot(row,f.x,13)+dot(row+13,prev,h);
            }
            f.z[i]=sigmoid(val[0]);f.r[i]=sigmoid(val[1]+1);f.q[i]=sigmoid(val[2]);f.cand[i]=tanh(val[3]);
            f.k[i]=f.r[i]*(t?seq[t-1].k[i]:0)+f.z[i]*f.cand[i];f.h[i]=f.q[i]*tanh(f.k[i]);
        }
        for(int a=0;a<4;a++)f.p[a]=dot(w+4*m*h+a*(h+1),f.h,h)+w[4*m*h+a*(h+1)+h];
    }else if(b==RNN||b==GRU){
        int m=13+h;
        for(int i=0;i<h;i++){
            const double*row=w+i*m;
            double y=dot(row,f.x,13)+dot(row+13,prev,h);
            if(b==RNN)f.h[i]=tanh(y);
            else{
                f.z[i]=sigmoid(y);row+=m*h;
                f.r[i]=sigmoid(dot(row,f.x,13)+dot(row+13,prev,h));
            }
        }
        off=h*m;
        if(b==GRU){
            for(int i=0;i<h;i++){
                const double*row=w+2*m*h+i*m;
                double y=dot(row,f.x,13);
                for(int j=0;j<h;j++)y+=row[13+j]*f.r[j]*prev[j];
                f.cand[i]=tanh(y);f.h[i]=f.z[i]*prev[i]+(1-f.z[i])*f.cand[i];
            }
            off*=3;
        }
        for(int i=0;i<4;i++)f.p[i]=dot(w+off+i*(h+1),f.h,h)+w[off+i*(h+1)+h];
    }else if(b==ATTN){
        // One pre-activation embedding, masked scaled dot product, residual FFN, RMS normalization.
        int d=h*h;off=12*h;
        mv(w,f.x,f.z,h,12);
        for(int j=0;j<h;j++)f.z[j]+=.35*std::sin((t+1)*(.4+.33*j));
        mv(w+off,f.z,f.q,h,h);mv(w+off+d,f.z,f.k,h,h);mv(w+off+2*d,f.z,f.u,h,h);
        double peak=-INFINITY,sum=0;
        for(int j=0;j<=t;j++)peak=std::max(peak,f.att[j]=dot(f.q,seq[j].k,h)/std::sqrt(double(h)));
        for(int j=0;j<=t;j++)sum+=(f.att[j]=exp(f.att[j]-peak));
        std::fill_n(f.mix,h,0.);
        for(int j=0;j<=t;j++){
            f.att[j]/=sum;
            for(int i=0;i<h;i++)f.mix[i]+=f.att[j]*seq[j].u[i];
        }
        mv(w+off+3*d,f.mix,f.skip,h,h);
        for(int i=0;i<h;i++)f.skip[i]+=f.z[i];
        mv(w+off+4*d,f.skip,f.ff,h,h);
        for(int i=0;i<h;i++)f.ff[i]=tanh(f.ff[i]);
        mv(w+off+5*d,f.ff,f.h,h,h);
        for(int i=0;i<h;i++)f.h[i]+=f.skip[i];
        f.inv=1/std::sqrt(.0001+dot(f.h,f.h,h)/h);
        for(int i=0;i<h;i++)f.h[i]*=f.inv;
        mv(w+off+6*d,f.h,f.p,4,h);
    }else{
        mv(w,f.x,f.p,4,13);
        if(b==AC)f.value=dot(w+52,f.x,13);
    }
    double max=*std::max_element(f.p,f.p+4),sum=0;
    for(auto& val:f.p)sum+=(val=exp(val-max));
    for(auto& val:f.p)val/=sum;
}
static void gradient(int agent,const double*w,Frame*seq,int n,const double*adv,double*dw){
    int h=width(agent),b=kind(agent);
    double dh[H]={},dc[H]={};
    for(int t=n-1;t>=0;t--){
        auto& f=seq[t];double dl[4];
        for(int a=0;a<4;a++)dl[a]=adv[t]*((a==f.action)-f.p[a]);
        if(b==LSTM){
            int m=h+13;
            double next[H]={},zero[H]={};
            auto prev=t?seq[t-1].h:zero;
            for(int a=0;a<4;a++){
                int j=4*m*h+a*(h+1);
                dw[j+h]+=dl[a];
                for(int i=0;i<h;i++){dh[i]+=w[j+i]*dl[a];dw[j+i]+=dl[a]*f.h[i];}
            }
            for(int i=0;i<h;i++){
                double y=tanh(f.k[i]);dc[i]+=dh[i]*f.q[i]*(1-y*y);
                double v[4]={dc[i]*f.cand[i]*f.z[i]*(1-f.z[i]),dc[i]*(t?seq[t-1].k[i]:0)*f.r[i]*(1-f.r[i]),
                    dh[i]*y*f.q[i]*(1-f.q[i]),dc[i]*f.z[i]*(1-f.cand[i]*f.cand[i])};
                dc[i]*=f.r[i];
                for(int j=0;j<4;j++){
                    int at=(j*h+i)*m;
                    for(int l=0;l<13;l++)dw[at+l]+=v[j]*f.x[l];
                    for(int l=0;l<h;l++){dw[at+13+l]+=v[j]*prev[l];next[l]+=v[j]*w[at+13+l];}
                }
            }
            std::copy_n(next,h,dh);
        }else if(b==PG||b==AC){
            back(w,dw,f.x,dl,nullptr,4,13);
            if(b==AC)for(int j=0;j<13;j++)dw[52+j]+=.5*adv[t]*f.x[j];
        }else if(b==ATTN){
            int d=h*h,o=12*h;
            double dy[H]={},df[H]={},dm[H]={},dq[H]={},dz[H]={};
            back(w+o+6*d,dw+o+6*d,f.h,dl,dy,4,h);
            double cent=dot(dy,f.h,h)/h;
            for(int i=0;i<h;i++)dy[i]=f.inv*(dy[i]-cent*f.h[i]);
            back(w+o+5*d,dw+o+5*d,f.ff,dy,df,h,h);
            for(int i=0;i<h;i++)df[i]*=1-f.ff[i]*f.ff[i];
            back(w+o+4*d,dw+o+4*d,f.skip,df,dy,h,h);
            back(w+o+3*d,dw+o+3*d,f.mix,dy,dm,h,h);
            double base=dot(dm,f.mix,h);
            for(int j=0;j<=t;j++){
                double ds=f.att[j]*(dot(dm,seq[j].u,h)-base)/std::sqrt(double(h));
                for(int i=0;i<h;i++){
                    seq[j].du[i]+=f.att[j]*dm[i];
                    seq[j].dk[i]+=ds*f.q[i];dq[i]+=ds*seq[j].k[i];
                }
            }
            back(w+o,dw+o,f.z,dq,dz,h,h);
            back(w+o+d,dw+o+d,f.z,f.dk,dz,h,h);
            back(w+o+2*d,dw+o+2*d,f.z,f.du,dz,h,h);
            for(int i=0;i<h;i++)dz[i]+=dy[i];
            back(w,dw,f.x,dz,nullptr,h,12);
        }else{
            int m=13+h,o=(b==GRU?3:1)*m*h;
            double zero[H]={},next[H]={},dr[H]={};
            const double*prev=t?seq[t-1].h:zero;
            for(int a=0;a<4;a++){
                int j=o+a*(h+1);dw[j+h]+=dl[a];
                for(int i=0;i<h;i++){dh[i]+=w[j+i]*dl[a];dw[j+i]+=dl[a]*f.h[i];}
            }
            if(b==GRU){
                for(int i=0;i<h;i++){
                    next[i]+=dh[i]*f.z[i];
                    double v=dh[i]*(1-f.z[i])*(1-f.cand[i]*f.cand[i]);
                    int j=2*m*h+i*m;
                    for(int k=0;k<13;k++)dw[j+k]+=v*f.x[k];
                    for(int k=0;k<h;k++){
                        dw[j+13+k]+=v*prev[k]*f.r[k];
                        dr[k]+=v*w[j+13+k]*prev[k];next[k]+=v*w[j+13+k]*f.r[k];
                    }
                }
            }
            for(int row=0;row<(b==GRU?2:1)*h;row++){
                int i=row%h,j=row*m;
                double v=b==RNN?dh[i]*(1-f.h[i]*f.h[i]):(row<h?
                    dh[i]*(prev[i]-f.cand[i])*f.z[i]*(1-f.z[i]):dr[i]*f.r[i]*(1-f.r[i]));
                for(int k=0;k<13;k++)dw[j+k]+=v*f.x[k];
                for(int k=0;k<h;k++){dw[j+13+k]+=v*prev[k];next[k]+=v*w[j+13+k];}
            }
            std::copy_n(next,h,dh);
        }
    }
}
static void update(int a,double*w,Frame*seq,int n){
    int k=npar(a);double *moment=w+k,*sq=w+2*k,*mask=w+3*k,*age=w+4*k,*baseline=age+1;
    double adv[T],ret=0,dw[P]={};
    for(int t=n-1;t>=0;t--){
        ret=seq[t].reward+.97*ret;
        adv[t]=ret-(a==AC?seq[t].value:*baseline);
    }
    if(a!=AC)*baseline+=.04*(ret-*baseline);
    gradient(a,w,seq,n,adv,dw);
    double clip=std::min(1.,5./std::sqrt(dot(dw,dw,k)+1.e-14));
    *age+=1;double lr=.01*std::sqrt(1-std::pow(.999,*age))/(1-std::pow(.9,*age));
    for(int j=0;j<k;j++)if(mask[j]){
        double g=clip*dw[j];
        moment[j]=.9*moment[j]+.1*g;sq[j]=.999*sq[j]+.001*g*g;
        w[j]+=lr*moment[j]/(std::sqrt(sq[j])+1.e-8);
    }
}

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
static double cpu(){
    timespec t;
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t);
    return t.tv_sec+1.e-9*t.tv_nsec;
}

extern "C" int size_peer(int i){return npar(i);}
extern "C" int peer_frames(){return sizeof(Frame)*T;}
extern "C" int roll(double*s,int agent,int q,int n,int train,double budget,const uint8_t*rows,const double*c,int16_t*log,double*metrics){
    int count=0;double tic=cpu();
    for(int i=0;i<n;i++){
        Frame seq[T]{};World env(rows+96*i,q);
        for(int t=0;t<env.n;t++){
            Frame&f=seq[t];int o[4],a=0,j=i*T+t;env.observe(t,o);
            for(int l=0;l<4;l++)f.x[3*l+o[l]]=1;
            f.x[12]=1;forward(agent,s,seq,t);
            for(int l=1;l<4;l++)if(c[4*j+l]/f.p[l]<c[4*j+a]/f.p[a])a=l;
            f.action=a;f.reward=env.step(t,a);
            if(!std::isfinite(f.p[a]+f.reward))return -1;
            log[3*j]=o[0]+3*o[1]+9*o[2]+27*o[3];log[3*j+1]=a;log[3*j+2]=std::lround(100*f.reward);
        }
        if(train)update(agent,s,seq,env.n);
        count++;if(budget>0&&cpu()-tic>=budget)break;
    }
    *metrics=cpu()-tic;return count;
}
