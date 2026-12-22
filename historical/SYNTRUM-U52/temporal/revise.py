from pathlib import Path
s=Path("temporal/v0/cells.cpp").read_text().replace("PAIR,EDGE","PAIR,EDGE,QUERY,DUAL,FIRST,RECENT,NOJOIN").replace("M=168","M=324")
s=s.replace(' double norm=1;', ' double strength=1;')
s=s.replace('   for(int i=0;i<N;i++){\n     double u=spikes[i];','''   if(k>=QUERY){
     double contrast[N],energy=0;
     for(int i=0;i<N;i++){
       double mean=0;
       for(int j=i%3;j<N;j+=3)mean+=.25*spikes[j];
       contrast[i]=spikes[i]-mean;energy+=contrast[i]*contrast[i];
     }
     double gate=energy/(.12+energy);
     for(int i=0;i<N;i++){
       // Both historical channels interact with current receptor identity before update.
       x[i]=contrast[i];
       x[N+i]=cut==1||cut==3||k==RECENT?0:slow[i];
       x[2*N+i]=cut==1||cut==4||k==FIRST?0:fast[i];
       for(int j=0;j<N;j++){
         double y=(spikes[j]-1./3)*.62;
         x[36+N*i+j]=x[N+i]*y;
         x[180+N*i+j]=x[2*N+i]*y;
       }
       if(k==QUERY){
         slow[i]=.998*slow[i]+contrast[i];fast[i]=0;
       }else{
         slow[i]=.998*slow[i]+strength*contrast[i];
         fast[i]=.998*(1-gate)*fast[i]+gate*contrast[i];
       }
       slow[i]=clip(slow[i],1.);
     }
     strength=.998*strength*(1-gate)+.002;
     for(int i=0;i<N;i++)last[i]=spikes[i];
   }else for(int i=0;i<N;i++){
     double u=spikes[i];''')
s=s.replace('out+54*e','out+66*e').replace('z+42);','z+42);std::copy_n(mot.x+24,12,z+54);')
s=s.replace('28,','28,').replace('trace+j*28','trace+j*40').replace('mot.x,24,trace','mot.x,36,trace').replace('j*40+24','j*40+36')
Path("temporal/cells.cpp").write_text(s)
s=Path("temporal/v0/lab.py").read_text().replace("pair edge'", "pair edge query dual first recent nojoin'").replace('def dim(a):return 168','def dim(a):return 36 if a=="nojoin" else 324 if names.index(a)>=17 else 168').replace('n,54','n,66').replace('24,28','24,40').replace("'eligibility','pair','edge'","'eligibility','pair','edge',*names[17:]")
Path("temporal/lab.py").write_text(s)
