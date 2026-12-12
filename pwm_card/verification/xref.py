"""Check adjacent direction markers and their visible sheet references in PWM6."""
from collections import defaultdict,Counter
from pathlib import Path
import re,sys
root=Path('pwm6.kicad_sch').read_text()
pages={int(pg):Path(file) for file,pg in re.findall(r'\(property "Sheetfile" "([^"]+)".*?\(page "(\d+)"',root)}
assert set(pages)==set(range(2,13))
refs=defaultdict(Counter)
docs={}
for pg,file in pages.items():
    lines=file.read_text().splitlines()
    docs[pg]=lines
    for l in lines:
        if l.startswith('(global_label'):
            refs[l.split('"')[1]][pg]+=1
errors=0
for pg,lines in docs.items():
    for i,l in enumerate(lines):
        if not l.startswith('(global_label'):continue
        sig=l.split('"')[1]
        expected='['+','.join(str(j) for j,k in sorted(refs[sig].items()) if j!=pg or k>1)+']'
        assert expected!='[]',sig
        assert lines[i+1].startswith('(text "[')
        have=lines[i+1].split('"')[1]
        if have!=expected:
            print(pg,sig,have,expected)
            errors+=1
            if '--rewrite' in sys.argv:lines[i+1]=lines[i+1].replace(have,expected)
    if '--rewrite' in sys.argv:pages[pg].write_text('\n'.join(lines)+'\n')
print(sum(sum(v.values()) for v in refs.values()),'flags',len(refs),'signal names',errors,'xref differences')
assert not errors or '--rewrite' in sys.argv
