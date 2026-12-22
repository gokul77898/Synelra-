from pathlib import Path
s=Path('third/make3.py').read_text().replace('1.55*phi[j]', '1.15*phi[j]').replace('x[i]*=.74+.48*t.gate[j];','x[i]*=.89+.15*t.gate[j];').replace('=.50*x','=.56*x')
s=s.replace('if(i>=B&&i<B+432)', '''if(i>=12&&i<B)x[i]/=1+1.9*t.novel;
       if(i>=B&&i<B+432)''').replace('double amp=uniform&&h==i%25?pair[i]/23.', 'double amp=uniform&&h==i%25?.45*pair[i]/23.')
Path('make3.py').write_text(s)
