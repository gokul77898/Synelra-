from pathlib import Path
import subprocess
s=Path('brain4.cpp').read_text()
s=s.replace('Learned before=b->l;', '''// Capture assigned experimental arm, never consult world data in neural updates.
 int arm=flags&(65536|262144|524288|1048576|2097152|8388608);
 flags &= ~arm;
 Learned before=b->l;''')
s=s.replace('b->observe(o,learn,flags,m);if(flags&536870912)', '''double errorPrior=b->t.novel;
     b->observe(o,learn,flags,m);
     double err=0,change=0;
     for(int h=0;h<N;h++){
       double d=b->t.on[h]-b->t.pred[h];
       err+=d*d/N;
       change+=std::abs(b->t.on[h]-b->t.prev[h])/N;
     }
     double score=err/(.025+errorPrior);
     if(arm&65536)score=change;
     if(arm&262144)score=err;
     if(!(*std::max_element(b->t.u,b->t.u+4)>.5))score=0;
     double intensity=(arm&524288)?std::clamp((score-THRESH)/SPAN,0.,1.):0.;
     if(intensity>0){
       for(double &x:b->t.a)x*=1-intensity;
       for(double &x:b->t.b)x*=1-intensity;
       b->t.pool+=intensity*(1-b->t.pool);
       if(arm&1048576){
         for(double &x:b->t.u)x*=1-intensity;
         for(double &x:b->t.prev)x*=1-intensity;
         b->t.feedback*=1-intensity;b->t.density*=1-intensity;
       }
     }
     if(flags&536870912)''')
s=s.replace('z[78]=b->l.swaps;z[79]=b->t.novel;', 'z[78]=score;z[79]=intensity;')
s=s.replace('delivered,learn,flags,eta,m','delivered,learn,flags|arm,eta,m')
s=s.replace('         l.utility[j]=','''         double scale=(flags&2097152)?1./(1+300*l.utility[j]):(flags&8388608?.8:1.);
         l.utility[j]=''').replace('+eta*r*e,4','+eta*scale*r*e,4')
s=s.replace('THRESH','((arm&65536)?.19:(arm&262144)?.11:1.55)').replace('SPAN','((arm&65536)?.12:(arm&262144)?.08:1.)')
Path('brain5.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain5.cpp -o brain5.dylib'.split(),check=True)
s=s.replace('counter,swaps,avg[12],reward;', 'counter,swaps,avg[12],reward,centers[48][9],occupancy[48];').replace('gate[12],surprise;', 'gate[12],surprise,history5[6];')
s=s.replace(' void observe(int*o', ''' double match(bool learn){
   double v[9]{};
   for(int i=0;i<N;i++)v[i%3]+=.25*(t.on[i]>0);
   for(int i=0;i<6;i++)v[i+3]=t.history5[i];
   double nearest=10;int winner=0,free=-1;
   for(int j=0;j<48;j++){
     if(l.occupancy[j]==0){if(free<0)free=j;continue;}
     double d=0;
     for(int i=0;i<9;i++){double h=v[i]-l.centers[j][i];d+=h*h;}
     if(d<nearest){winner=j;nearest=d;}
   }
   if(learn){
     if(free>=0&&nearest>.06)winner=free;
     double gain=l.occupancy[winner]>.5?.02:1.;
     for(int i=0;i<9;i++)l.centers[winner][i]+=gain*(v[i]-l.centers[winner][i]);
     l.occupancy[winner]+=1;
   }
   for(int i=0;i<6;i++)t.history5[i]=v[i];
   return nearest;
 }
 void observe(int*o''')
s=s.replace('     double score=err','''     double distance=b->match(learn);
     double score=err''')
s=s.replace('     if(!(*std::max_element','''     if(arm&8388608)score=distance;
     if(!(*std::max_element''')
s=s.replace('((arm&65536)?.19:(arm&262144)?.11:1.55)','((arm&8388608)?((arm&65536)?.04:.08):((arm&65536)?.19:(arm&262144)?.11:1.55))')
s=s.replace('((arm&65536)?.12:(arm&262144)?.08:1.)','((arm&8388608)?.06:((arm&65536)?.12:(arm&262144)?.08:1.))')
s=s.replace('flags|arm,eta,m','flags|(arm&2097152),eta,m')
Path('brain5.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain5.cpp -o brain5.dylib'.split(),check=True)
s=s.replace('if(arm&8388608)score=distance;', '''if(arm&8388608)score=distance;
     if((arm&8388608)&&(arm&262144))score=distance/(1+18*errorPrior);''').replace('double distance=b->match(learn);','double distance=b->match(learn && *std::max_element(b->t.u,b->t.u+4)>.5);')
s=s.replace('((arm&65536)?.04:.08)','((arm&65536)?.04:.065)')
s=s.replace('flags|(arm&2097152),eta,m','flags|(arm&2097152),eta,m')
Path('brain5.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain5.cpp -o brain5.dylib'.split(),check=True)
