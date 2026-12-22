from pathlib import Path
s=Path('second/make3.py').read_text().replace('double amp=1./sqrt(1.+out[i/25]*.04);','''int h=i/25;
       bool uniform=h==0||h==4||h==20;
       double amp=uniform&&h==i%25?pair[i]/23.:1./sqrt(1.+out[h]*.04);''').replace('1.12*phi[j]', '1.55*phi[j]').replace('x[i]*=.82+.25*t.gate[j];','x[i]*=.74+.48*t.gate[j];').replace('=.60*x','=.50*x')
Path('make3.py').write_text(s)
