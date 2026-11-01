#!/usr/bin/env python3
from pathlib import Path
import shutil,sys
p=Path(sys.argv[1] if len(sys.argv)>1 else '/home/hems/simplehems-server-v2/tools/doorphone_probe_integrated.py')
if not p.exists():raise SystemExit(f'not found: {p}')
s=p.read_text(encoding='utf-8')
if 'raw_notify_log' in s:print('already patched');raise SystemExit(0)
b=p.with_name(p.name+'.bak_before_raw_notify_log')
if not b.exists():shutil.copy2(p,b)
old="plain=decrypt_notify(body,pw); result=post_state(api,{'sections':sections(plain)}); print('NOTIFY',addr,result,flush=True)"
new="""plain=decrypt_notify(body,pw)
    logdir=Path('/home/hems/simplehems-server-v2/data/doorphone/raw_notify_log');logdir.mkdir(parents=True,exist_ok=True)
    stamp=time.strftime('%Y%m%d_%H%M%S')+'_'+str(time.time_ns()%1000000000).zfill(9)
    (logdir/(stamp+'.xml')).write_text(plain,encoding='utf-8')
    result=post_state(api,{'sections':sections(plain)}); print('NOTIFY',addr,result,'raw=',stamp+'.xml',flush=True)"""
if old not in s:raise SystemExit('NOTIFY processing anchor not found; no changes made')
s=s.replace(old,new,1)
if 'from pathlib import Path' not in s:s=s.replace('import argparse,','from pathlib import Path\nimport argparse,',1)
p.write_text(s,encoding='utf-8')
print('patched:',p);print('backup:',b)
