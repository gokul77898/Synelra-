from pathlib import Path
import subprocess
s=Path('variant.cpp').read_text()
s=s.replace('counter,swaps;', 'counter,swaps,avg[12],reward;').replace('novel,context[NC];','novel,context[NC],gate[12],surprise;')
s=s.replace('void listen(', 'void listen(bool learn,').replace('b->listen(stim','b->listen(learn,stim')
s=s.replace('   // Common', '''   if(flags & (65536|131072|262144)){
     // Distribution of adjacent pairs of pooled spike-count patterns.
     double pair[625]{},out[25]{},phi[12]{};
     int prev=-1;
     for(auto &h:history){
       int now=int(h[0]*4)*5+int(h[1]*4);
       if(prev>=0){pair[25*prev+now]++;out[prev]++;}
       prev=now;
     }
     for(int i=0;i<625;i++)if(pair[i]){
       int h=i/25;
       bool uniform=h==0||h==4||h==20;
       double amp=uniform&&h==i%25?.45*pair[i]/23.:1./sqrt(1.+out[h]*.04);
       for(int j=0;j<12;j++){
         uint32_t z=uint32_t(i*13+j+1)*2654435761u;
         z=(z^(z>>16))*2246822519u;z^=z>>13;
         phi[j]+=amp*((z&1)?1.:-1.);
       }
     }
     for(int j=0;j<12;j++){
       double a=cos(1.15*phi[j]+projection[16*j+15]);
       double d=a;
       if(flags&131072){
         if(learn)l.avg[j]+=.002*(a-l.avg[j]);
         d-=.55*l.avg[j];
       }
       t.gate[j]=flags&BLIND?0:tanh(1.5*d);
       if(flags&262144)t.gate[j]=std::abs(t.gate[j]);
     }
     if(flags&524288)std::rotate(t.gate,t.gate+5,t.gate+12);
   }
   // Common''')
s=s.replace('   double g=energy','''   if(flags&(65536|131072|262144)){
     for(int i=0;i<F;i++){
       int j=(i*7+i/13)%12;
       if(i>=12&&i<B)x[i]/=1+1.9*t.novel;
       if(i>=B&&i<B+432) x[i]=.56*x[(i-B)%36]*t.gate[(i-B)/36];
       else x[i]*=.89+.15*t.gate[j];
     }
   }
   if(flags&1048576)for(int i=0;i<F;i++)x[i]*=1+.5*(t.loop[i%12]-t.fatigue[i%12]);
   if(flags&2097152)for(int i=0;i<F;i++)if(std::abs(x[i])<.21)x[i]=0;
   if(flags&4194304)for(int i=0;i<F;i++)x[i]*=1+.24*tanh(t.error[i%12]+t.a[(i+2)%12]);
   double g=energy''')
s=s.replace('   for(int a=0;a<4;a++){\n      if(flags&8192)', '''   if(flags&(8388608|16777216)){
     double b[12][4]{};
     for(int i=0;i<F;i++)for(int a=0;a<4;a++)b[i%12][a]+=x[i]*l.weights[4*i+a];
     for(int a=0;a<4;a++){
       y[a]=0;
       for(int j=0;j<12;j++)y[a]+=(flags&8388608)?b[j][a]/(1+.55*t.fatigue[j]):1.5*tanh(b[j][a]/1.5);
     }
   }
   if(flags&33554432){
     double total=0;for(double v:y)total+=std::max(0.,v);
     for(double&v:y)v+=.1*v-.18*(total-std::max(0.,v));
   }
   if(flags&67108864)for(double&v:y)v/=1+3*std::max(0.,t.surprise-.25);
   for(int a=0;a<4;a++){
      if(flags&8192)''')
s=s.replace('     double lambda=', '''     if(flags&(67108864|134217728)){
       double d=r-l.reward;l.reward+=.04*d;
       t.surprise=.91*t.surprise+.09*std::abs(d);
       if(flags&134217728)eta*=.6+std::min(1.,std::abs(d));
     }
     double lambda=''')
s=s.replace('std::copy_n(b->t.context','std::copy_n((flags&(65536|131072|262144))?b->t.gate:b->t.context')
Path('brain3.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain3.cpp -o brain3.dylib'.split(),check=True)

s=s.replace('     if(flags&524288)std::rotate(t.gate,t.gate+5,t.gate+12);','''     if(flags&524288){
       uint32_t state=uint32_t(projection[15]*1.e8)+1;
       for(int h=11;h>0;h--){state=1664525u*state+1013904223u;std::swap(t.gate[h],t.gate[state%(h+1)]);}
     }''')
s=s.replace(' double prev[24]{};', ' double prev[24]{};')
s=s.replace('double prev[24]{};', 'double prev[24]{};double buffer[64]{};unsigned int rstate=1234567;int filled=0;')
s=s.replace('double delivered=flags&SHUFFLE?prev[j]:r;prev[j]=r;', '''double delivered=r;
     if(flags&SHUFFLE){
       if(filled<64){buffer[filled++]=r;delivered=0;}
       else {rstate=1664525u*rstate+1013904223u;int slot=rstate>>26;delivered=buffer[slot];buffer[slot]=r;}
     }''')
s=s.replace('   double g=energy','   if(flags&268435456)for(int i=B;i<B+432;i++)x[i]=0;\n   double g=energy')
Path('brain3.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain3.cpp -o brain3.dylib'.split(),check=True)
