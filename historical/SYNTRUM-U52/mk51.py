from pathlib import Path
import subprocess
s=Path('brain5.cpp').read_text().replace('occupancy[48];','occupancy[48], credit[W], keys[64][48],values[64][4],seen,proto[192][10],freq[192];').replace('history5[6];','history5[6],acc,carry;')
s=s.replace('struct Brain{','''enum Regulation { HARD=256, ACC=512, PULSE=1024, OPEN=2048, STORE=8192, RECALL=16384, SHUFFLED=32768, FLEX=16777216, BOOST=33554432, CLEAR=67108864, STRONG=134217728, TRACK=268435456, ASSOC=1073741824, STABLE=8, SAFE=16, LONG=4, NOACC=2 };
struct Brain{''')
s=s.replace('int decide(const double*x,const double*clock,double*p,int flags){','''int decide(const double*x,const double*clock,double*p,int flags,int opt){''')
s=s.replace('   if(flags&16777216){','''   if(opt&RECALL){
     double ev[4]{},norm=.04;
     for(int j=0;j<std::min(64.,l.seen);j++){
       double dist=0;
       for(int k=0;k<48;k++){
         double a=(k<36?x[k]:.45*t.gate[k-36])-l.keys[j][k];
         dist+=a*a;
       }
       double rate=exp(-.75*dist);
       int pos=opt&SHUFFLED?(j*17+23)%int(std::min(64.,l.seen)):j;
       for(int k=0;k<4;k++)ev[k]+=rate*l.values[pos][k];
       norm+=rate;
     }
     for(int k=0;k<4;k++)y[k]+=2.5*ev[k]/norm;
   }
   if(flags&16777216){''')
s=s.replace('double eta,double*metrics){','double eta,double*metrics,int opt){')
s=s.replace('     double lambda=', '''     if((opt&STORE)&&r>0){
       int n=int(++l.seen);
       uint32_t hash=uint32_t(n)*2654435761u;
       hash=(hash^(hash>>16))*2246822519u;hash^=hash>>13;
       int j=n<=64?n-1:int(hash%uint32_t(n));
       if(j<64){
         std::copy_n(x,36,l.keys[j]);
         for(int k=0;k<12;k++)l.keys[j][36+k]=.45*t.gate[k];
         for(int k=0;k<4;k++)l.values[j][k]=.5*(t.u[k]+p[k])-.25;
       }
     }
     double lambda=''')
s=s.replace('         l.utility[j]=','''         if(opt&(FLEX|TRACK|STABLE)){
           double old=l.credit[j];
           double step=r*e;
           if(opt&FLEX){if(step*l.weights[j]<0){
             scale=1./(1.+(opt&STRONG?200.:60.)*old);
           }else scale=(opt&BOOST)?1.4:1.;}
           if(opt&STABLE)scale=1./(1.+(opt&STRONG?700.:300.)*old);
           if(opt&LONG){
             l.credit[j]=.9999*old+.0001*std::min(1.,std::abs(drive*l.weights[j]));
           }else l.credit[j]=.9995*old+.0005*std::min(1.,std::max(0.,step*l.weights[j]));
         }
         l.utility[j]=''')
s=s.replace(' int arm=flags&',' int opt=flags&(256|512|1024|2048|8192|16384|32768|16777216|33554432|67108864|134217728|268435456|1073741824|8|16|4|2);flags &= ~opt;\n int arm=flags&')
s=s.replace('if(!(flags&4194304)||i%2==0)b->listen','if(!(opt&OPEN)&&(!(flags&4194304)||i%2==0))b->listen')
s=s.replace('     if(intensity>0){','''     if(opt&SAFE){
       double x=err/(.025+errorPrior);
       double past=b->t.acc;
       b->t.acc=.8*past+.2*std::clamp(x-1.,0.,2.);
       if(!(opt&NOACC))intensity*=1./(1.+past*1.);
     }
     if(opt&ACC){
       double excess=std::clamp(err/(.025+errorPrior)-1.,0.,2.);
       double past=b->t.acc;
       b->t.acc=.72*past+.28*excess;
       intensity=std::clamp(intensity*(.7+1.3*past)+.55*std::max(0.,past-.35),0.,1.);
     }
     if(opt&HARD)intensity=intensity>.5?intensity:0;
     if(opt&PULSE){
       b->t.carry+=intensity;
       intensity=b->t.carry>.5?std::min(1.,b->t.carry):0;
       b->t.carry-=intensity;
     }
     
     if(intensity>0){
       if(opt&CLEAR)for(double &e:b->t.tag)e*=1-intensity;''')
s=s.replace('clocks+4*idx,p,flags);','clocks+4*idx,p,flags,opt);').replace('eta,m);','eta,m,opt);')
s=s.replace(' double match(bool learn){',"""
 double surprise51(bool learn){
   // Recurrent coincidence memory of undirected population events and previous feedback
   double v[10]{};
   for(int i=0;i<N;i++)v[i%3]+=.25*(t.on[i]>0);
   for(int i=0;i<6;i++)v[3+i]=t.history5[i];
   v[9]=.6*t.feedback;
   double nearest=10;int winner=0;
   for(int j=0;j<192;j++){
     if(l.freq[j]==0){if(nearest>.012)winner=j;break;}
     double d=0;for(int i=0;i<10;i++){double a=v[i]-l.proto[j][i];d+=a*a;}
     if(d<nearest){winner=j;nearest=d;if(d<1e-10)break;}
   }
   if(learn){
     double lr=l.freq[winner]==0?1.:.015;
     for(int i=0;i<10;i++)l.proto[winner][i]+=lr*(v[i]-l.proto[winner][i]);
     l.freq[winner]++;
   }
   return nearest;
 }
 double match(bool learn){""")
s=s.replace('     double distance=', '     double surprise51=b->surprise51(learn && *std::max_element(b->t.u,b->t.u+4)>.5);\n     double distance=')
s=s.replace('     if(!(*std::max_element', '     if(opt&ASSOC)score=surprise51/(1+((opt&SAFE)?12:5)*errorPrior);\n     if(!(*std::max_element')
s=s.replace('l.weights[drop]=l.weights[add]=0;', 'l.weights[drop]=l.weights[add]=0;l.credit[drop]=l.credit[add]=0;')
s=s.replace('extern "C" int execute(', """// Examiner-only, frozen open-loop attenuation replay. Null in every policy run.
static thread_local const double* schedule51=nullptr;
extern "C" void diagnostic51(const double* series){schedule51=series;}
extern "C" int execute(""")
s=s.replace('     if(intensity>0){', '     if(schedule51){assert(!learn);intensity=schedule51[idx];}\n     if(intensity>0){')
Path('brain51.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain51.cpp -o brain51.dylib'.split(),check=True)
