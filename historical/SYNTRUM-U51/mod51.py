from pathlib import Path
p=Path('mk51.py')
s=p.read_text().replace('CONSTANT=268435456','TRACK=268435456, ASSOC=1073741824').replace('134217728|268435456','134217728|268435456|1073741824').replace('if(opt&CONSTANT)intensity=.04;','').replace('if(opt&FLEX){','if(opt&(FLEX|TRACK)){').replace('if(step*l.weights[j]<0){','if(opt&FLEX)if(step*l.weights[j]<0){').replace('keys[64][48],values[64][4],seen;', 'keys[64][48],values[64][4],seen,proto[192][10],freq[192];')
s=s.replace("Path('brain51.cpp').write_text(s)",'''s=s.replace(' double match(bool learn){',"""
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
s=s.replace('     double distance=', '     double surprise51=b->surprise51(learn && *std::max_element(b->t.u,b->t.u+4)>.5);\\n     double distance=')
s=s.replace('     if(!(*std::max_element', '     if(opt&ASSOC)score=surprise51/(1+5*errorPrior);\\n     if(!(*std::max_element')
s=s.replace('l.weights[drop]=l.weights[add]=0;', 'l.weights[drop]=l.weights[add]=0;l.credit[drop]=l.credit[add]=0;')
Path('brain51.cpp').write_text(s)''')
p.write_text(s)
p=Path('lab51.py');s=p.read_text().replace('def load51','TRACK=268435456;ASSOC=1073741824\ndef load51').replace('FLEX);r=[]','TRACK+STORE);r=[]').replace('0,HARD,ACC,PULSE,RECALL,SHUFFLED+RECALL','0,ASSOC,ASSOC+ACC,ASSOC+HARD,ASSOC+HARD+ACC,ACC+HARD').replace('0,PROT,FLEX,FLEX+BOOST,FLEX+STRONG,FLEX+BOOST+STRONG','0,PROT,FLEX,FLEX+BOOST,FLEX+STRONG,FLEX+RECALL,RECALL,RECALL+SHUFFLED').replace('pilot51.npz','pilotB51.npz')
p.write_text(s)
