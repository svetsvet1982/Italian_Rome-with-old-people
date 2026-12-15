#!/usr/bin/env python3
"""usage: finish.py <part> [eps...]  -> validate, build docx (title from META), index if all present, git commit+push"""
import sys,re,subprocess,glob,os
part=sys.argv[1]
eps=[int(x) for x in sys.argv[2:]] or sorted(int(re.search(r'부(\d+)화',f).group(1)) for f in glob.glob(f'src/{part}부*화.txt'))
bad=0
for n in eps:
    f=f'src/{part}부{n}화.txt'
    r=subprocess.run(['python3','-I','tools/validate.py',f],capture_output=True,text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:])
    if 'ERR' in r.stdout: bad+=1; continue
    m=re.search(r'^title_it:\s*(.+)$',open(f,encoding='utf-8').read(),re.M)
    t=re.sub(r"[^\w']+","_",m.group(1).strip()).strip('_')
    subprocess.run(['python3','-I','tools/build.py',f,f'docx/{part}부{n}화_{t}.docx'],check=True)
if bad: print('ERRORS in',bad,'files'); sys.exit(1)
if len(glob.glob(f'src/{part}부*화.txt'))>=15:
    subprocess.run(['python3','-I','tools/index.py',part,f'docx/{part}부_AZ색인.docx'])
