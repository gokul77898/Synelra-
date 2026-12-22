from pathlib import Path
s=Path('fourth/make3.py').read_text()
s+="""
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
s=s.replace('   double g=energy','   if(flags&268435456)for(int i=B;i<B+432;i++)x[i]=0;\\n   double g=energy')
Path('brain3.cpp').write_text(s)
subprocess.run('clang++ -O3 -std=c++17 -ffp-contract=off -fno-strict-aliasing -dynamiclib brain3.cpp -o brain3.dylib'.split(),check=True)
"""
Path('make3.py').write_text(s)
