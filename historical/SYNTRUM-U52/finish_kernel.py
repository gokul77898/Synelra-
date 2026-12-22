from pathlib import Path
p=Path('mk51.py')
s=p.read_text().replace('SAFE=16, LONG=4','SAFE=16, LONG=4, NOACC=2').replace('1073741824|8|16|4','1073741824|8|16|4|2').replace('intensity*=1./(1.+past*1.);','if(!(opt&NOACC))intensity*=1./(1.+past*1.);')
s=s.replace("Path('brain51.cpp').write_text(s)",'''s=s.replace('extern "C" int execute(', """// Examiner-only, frozen open-loop attenuation replay. Null in every policy run.
static thread_local const double* schedule51=nullptr;
extern "C" void diagnostic51(const double* series){schedule51=series;}
extern "C" int execute(""")
s=s.replace('     if(intensity>0){', '     if(schedule51){assert(!learn);intensity=schedule51[idx];}\\n     if(intensity>0){')
Path('brain51.cpp').write_text(s)''')
p.write_text(s)
