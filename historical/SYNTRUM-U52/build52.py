from pathlib import Path
import subprocess
s=Path('brain51.cpp').read_text()
s=s[:s.index('extern "C" int state')]
s=s.replace('centers[48][9],occupancy[48], ','')
s=s.replace('struct Activity{','''struct Event{
 double x[36],gate[12],p[4],u[4],age,fast,slow;
};
struct Activity{''').replace('acc,carry;', 'acc,carry;Event events[4];double evidence,spare[243];')
s=s[:s.index(' double match')] + s[s.index(' void observe'):]
s=s.replace('double*metrics,int opt){','double*metrics,int opt,const Event &source,double blend,double*diag,bool current){')
s=s.replace('std::copy_n(x,36,l.keys[j]);','std::copy_n(source.x,36,l.keys[j]);').replace('=.45*t.gate[k];','= .45*source.gate[k];').replace('=.5*(t.u[k]+p[k])-.25;', '=.5*(source.u[k]+source.p[k])-.25;')
s=s.replace('         l.support[j]=','''         if(blend>0 && (i<36||(i>=B&&i<B+432))){
           double xx=i<36?source.x[i]:.56*source.x[(i-B)%36]*source.gate[(i-B)/36];
           e+=blend*(xx*(source.u[a]-source.p[a])-e);
         }
         if(diag&&j<48){diag[j]=drive;diag[48+j]=t.tag[j];diag[96+j]=e;}
         l.support[j]=''')
s=s.replace('std::copy_n(source.x,','std::copy_n(current?x:source.x,').replace('= .45*source.gate[k];','= .45*(current?t.gate[k]:source.gate[k]);').replace('=.5*(source.u[k]+source.p[k])-.25;', '=.5*(current?t.u[k]+p[k]:source.u[k]+source.p[k])-.25;')
Path('brain52.cpp').write_text(s+'\n#include "loop52.hpp"\n')
subprocess.run('clang++ -std=c++17 -O3 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain52.cpp -o brain52.dylib'.split(),check=True)
