#!/usr/bin/env python3
from pathlib import Path
import shutil, subprocess, sys
p=Path(sys.argv[1] if len(sys.argv)>1 else '/home/hems/simplehems-server-v2/tools/doorphone_probe_integrated.py')
if not p.exists(): raise SystemExit(f'not found: {p}')
s=p.read_text(encoding='utf-8')
marker='raw_notify_log'
if marker in s:
 print('already patched:',p); raise SystemExit(0)
old="   try:print('>>> state',post_state(api,xml_sections(decrypt_notify(body,password))),flush=True)"
new="""   try:
    plain=decrypt_notify(body,password)
    logdir=Path('/home/hems/simplehems-server-v2/data/doorphone/raw_notify_log');logdir.mkdir(parents=True,exist_ok=True)
    stamp=time.strftime('%Y%m%d_%H%M%S')+'_'+str(time.time_ns()%1000000000).zfill(9)
    rawfile=logdir/(stamp+'.xml');rawfile.write_text(plain,encoding='utf-8')
    print('>>> state',post_state(api,xml_sections(plain)),'raw=',rawfile.name,flush=True)"""
if old not in s: raise SystemExit('exact NOTIFY anchor not found; no changes made')
backup=p.with_name(p.name+'.bak_before_raw_notify_log_v2')
if not backup.exists(): shutil.copy2(p,backup)
updated=s.replace(old,new,1)
if 'from pathlib import Path' not in updated:
 updated=updated.replace('import argparse, base64, hashlib, json, random, re, socket, time, uuid','from pathlib import Path\nimport argparse, base64, hashlib, json, random, re, socket, time, uuid',1)
p.write_text(updated,encoding='utf-8')
py='/home/hems/simplehems-server-v2/.venv/bin/python'
r=subprocess.run([py,'-m','py_compile',str(p)],capture_output=True,text=True)
if r.returncode:
 shutil.copy2(backup,p); print(r.stderr,end=''); raise SystemExit('compile failed; original restored')
print('patched:',p);print('backup:',backup);print('compile: OK')
