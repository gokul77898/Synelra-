from pathlib import Path
p=Path('mk51.py')
s=p.read_text().replace('if(opt&FLEX)if','if(opt&FLEX){if').replace('}else scale=(opt&BOOST)?1.4:1.;','}else scale=(opt&BOOST)?1.4:1.;}').replace('ASSOC=1073741824','ASSOC=1073741824, STABLE=8, SAFE=16').replace('268435456|1073741824','268435456|1073741824|8|16')
s=s.replace('l.credit[j]=.9995','''if(opt&STABLE)scale=1./(1.+(opt&STRONG?700.:300.)*old);
           l.credit[j]=.9995''').replace('if(opt&(FLEX|TRACK))','if(opt&(FLEX|TRACK|STABLE))')
s=s.replace('score=surprise51/(1+5*errorPrior);','score=surprise51/(1+((opt&SAFE)?24:5)*errorPrior);')
s=s.replace('     if(opt&ACC){','''     if(opt&SAFE){
       double x=err/(.025+errorPrior);
       double past=b->t.acc;
       b->t.acc=.8*past+.2*std::clamp(x-1.,0.,2.);
       intensity*=1./(1.+past*2.);
     }
     if(opt&ACC){''')
p.write_text(s)
