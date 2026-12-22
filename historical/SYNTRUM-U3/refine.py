from pathlib import Path
s=Path('first/make3.py').read_text().replace('double amp=sqrt(pair[i]/23.);','double amp=1./sqrt(1.+out[i/25]*.04);').replace('1.65*phi[j]', '1.12*phi[j]').replace('d-=.72','d-=.55').replace('x[i]*=.5+.75*t.gate[j];','x[i]*=.82+.25*t.gate[j];').replace('=.53*x','=.60*x')
Path('make3.py').write_text(s)
