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
