from pathlib import Path
import subprocess
s=Path('brain3.cpp').read_text()
s=s.replace('   double history[24]', '   if(!(flags&536870912)){\n   double history[24]').replace('   // Common','   }\n   // Common')
s=s.replace(' void features(double*x', ''' // Online context formed before deciding, without a preview.
 void infer(bool learn,const double*projection,int flags){
   double c[15]{},p[3]{},last[3]{};
   double prev=0,change=0,pred=0,mem=0,rec=0;
   for(int i=0;i<N;i++){
     p[i%3]+=.25*(t.on[i]>0);
     last[i%3]+=.25*(t.prev[i]>.01);
     prev+=t.prev[i]*.25;
     change+=std::abs(t.on[i]-t.prev[i])/4;
     pred+=std::abs(t.error[i])/4;
     mem+=std::abs(t.a[i]-t.b[i])*.25;
     rec+=t.loop[i]*t.fatigue[i]*.25;
   }
   for(int j=0;j<3;j++){c[j]=p[j];c[3+j]=last[j];}
   c[6]=prev;c[7]=.5*change;c[8]=mem;c[9]=t.pool;
   c[10]=pred*.5;c[11]=t.novel;c[12]=t.feedback;c[13]=t.density;c[14]=rec;
   if(flags&256)for(int i=3;i<10;i++)c[i]=0;
   if(flags&512)c[10]=c[11]=0;
   if(flags&1024)c[12]=c[13]=0;
   if(flags&2048)c[14]=0;
   for(int j=0;j<12;j++){
     double y=cos(1.5*dot(c,projection+16*j,15)+projection[16*j+15]);
     if(learn&&!(flags&8192))l.avg[j]+=.0004*(y-l.avg[j]);
     double x=tanh(1.55*(y-.6*l.avg[j]));
     double h=t.context[j];
     t.context[j]=.78*h+.22*x;
     t.gate[j]=flags&268435456?0:(flags&2048?x:.86*x+.14*h);
   }
 }
 void features(double*x''')
s=s.replace('b->features(x,flags);','''if(flags&536870912)b->infer(learn,projection,flags);
     b->features(x,flags&~(256|512|1024|2048));''')
s=s.replace('if(flags&8192)y[a]*=1.25;', 'if(flags&1073741824)y[a]*=.55;')
s=s.replace('if(i>=12&&i<B)x[i]/=1+1.9*t.novel;', '''if(i>=12&&i<B)x[i]/=1+1.9*t.novel;
       if(flags&16384)if(i>=36&&i<324)x[i]*=1.4;
       if(flags&262144)if(i>=12&&i<324)x[i]*=1.-.6*t.density;''')
s=s.replace('if(flags&16384)t.context[j]*=1+t.pred[j];','')
s=s.replace('x[i]=.56*x[(i-B)%36]','x[i]=((flags&65536)?.37:.56)*x[(i-B)%36]')
s=s.replace('if(flags&262144)t.gate[j]=std::abs(t.gate[j]);','')
s=s.replace('     double drive=x[i]', '     double drive=x[i]')
Path('brain4.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain4.cpp -o brain4.dylib'.split(),check=True)
s=s.replace('x[12+i]*(y[j]+.70*x[j])','x[12+i]*((flags&524288)?.35*y[j]+1.55*x[j]:y[j]+.70*x[j])')
s=s.replace('if(flags&16384)if(i>=36&&i<324)x[i]*=1.4;', '''if(flags&16384)if(i>=36&&i<324)x[i]*=1.4;
       if(flags&2097152)if(i<12)x[i]*=1.23;''').replace('if(flags&2097152)for(int i=0;i<F;i++)if(std::abs(x[i])<.21)x[i]=0;', '')
s=s.replace('     if(flags&524288){','     if((flags&524288)&&!(flags&536870912)){')
s=s.replace('double h=t.context[j];','double h=t.context[j];if(flags&8388608)x=tanh(1.55*(y-.9*l.avg[j]));').replace('if(flags&(8388608|16777216))','if(flags&16777216)')
Path('brain4.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain4.cpp -o brain4.dylib'.split(),check=True)
s=s.replace('((flags&524288)?.35*y[j]+1.55*x[j]:y[j]+.70*x[j])','((flags&524288)?.35*y[j]+1.55*x[j]:((flags&1048576)?.7*y[j]+1.22*x[j]:y[j]+.70*x[j]))').replace('   if(flags&1048576)for(int i=0;i<F;i++)x[i]*=1+.5*(t.loop[i%12]-t.fatigue[i%12]);','')
Path('brain4.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain4.cpp -o brain4.dylib'.split(),check=True)
s=s.replace('b->listen(learn,stim+96*i,projection,flags);','if(!(flags&4194304)||i%2==0)b->listen(learn,stim+96*i,projection,flags);').replace('b->features(x,flags&~(256|512|1024|2048));','b->features(x,flags&~(256|512|1024|2048|4194304));')
Path('brain4.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain4.cpp -o brain4.dylib'.split(),check=True)
