"""Local evidence runner. Only run user-approved argv commands; not an OS sandbox."""
import argparse, json, pathlib, subprocess, time, datetime, sys, hashlib, re, shutil

def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
def stamp(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['init','gate','doctor','digest']); p.add_argument('--project',default='.'); p.add_argument('--approve-sha256'); a=p.parse_args()
    root=pathlib.Path(a.project).resolve(); state=root/'docs'/'dragon'; config=state/'checks.json'
    if a.action=='doctor':
        for tool in ['opencode','git','node','npm','python','uv','docker','semgrep','gitleaks','trivy','osv-scanner','blender','k6']:
            print(f'{tool}: {shutil.which(tool) or "NOT FOUND"}')
        registry = pathlib.Path(__file__).resolve().parent.parent/'activation'/'tool-registry-v1.json'
        if registry.is_file():
            try:
                for item in json.loads(registry.read_text(encoding='utf-8')):
                    p = pathlib.Path(item.get('path',''))
                    print(f"registry:{item.get('name')}: {p} {'PRESENT' if p.exists() else 'MISSING'}")
            except (OSError, ValueError) as exc:
                print(f'registry: INVALID {exc}')
        return 0
    if not root.is_dir(): p.error('project directory does not exist')
    if a.action=='init':
        state.mkdir(parents=True,exist_ok=True)
        files={'DECISIONS.md':'# Decision ledger\n\nID | Decision | Options | User answer | Dependencies | Status\n---|---|---|---|---|---\n','SPEC.md':'# Specification\n\nStatus: DRAFT (not approved)\n\n## Workflow and acceptance IDs\n','STATE.md':'# Project state\n\n## Current scope\n## Tests and evidence\n## Blockers\n## Next action\n'}
        for n,t in files.items():
            f=state/n
            if not f.exists(): f.write_text(t,encoding='utf-8')
        if not config.exists(): write_json(config,{'checks':[]})
        print(state); return 0
    raw=config.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    if a.action=='digest': print(digest); return 0
    if a.approve_sha256!=digest: p.error('Review checks.json and pass its exact SHA256 using --approve-sha256. Approval is required.')
    checks=json.loads(raw)['checks']; ids=set()
    if not isinstance(checks,list): p.error('checks must be a list')
    for c in checks:
        if not isinstance(c,dict) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,64}',c.get('id','')) or c['id'] in ids: p.error('invalid/duplicate check id')
        ids.add(c['id']); argv=c.get('argv'); timeout=c.get('timeout',120)
        if not isinstance(argv,list) or not argv or not all(isinstance(x,str) and x and '\x00' not in x for x in argv) or not isinstance(timeout,int) or not 1<=timeout<=3600: p.error('invalid argv or timeout')
        if not isinstance(c.get('required',True),bool): p.error('required must be bool')
    if not checks: print('BLOCKED: no checks configured');return 2
    out=state/'evidence'/stamp();out.mkdir(parents=True); result=[]
    for c in checks:
        start=time.monotonic(); log=out/(c['id']+'.log'); status='BLOCKED'; code=None
        with log.open('wb') as f:
            try:
                argv=c['argv'].copy(); executable=shutil.which(argv[0])
                if not executable: raise FileNotFoundError(argv[0])
                # Windows .cmd/.bat invokes a command interpreter; require direct executable or explicit approved interpreter argv.
                if pathlib.Path(executable).suffix.lower() in ('.bat','.cmd'): raise ValueError('Use direct executable, e.g. node path/to/npm-cli.js; batch wrappers not accepted')
                argv[0]=executable
                proc=subprocess.run(argv,cwd=root,stdout=f,stderr=subprocess.STDOUT,timeout=c.get('timeout',120),shell=False,stdin=subprocess.DEVNULL);code=proc.returncode;status='PASS' if code==0 else 'FAIL'
            except (OSError,ValueError,subprocess.TimeoutExpired) as e: f.write((str(e)+'\n').encode())
        result.append({'id':c['id'],'required':c.get('required',True),'status':status,'exit_code':code,'seconds':round(time.monotonic()-start,3),'log':log.name})
    required=[x for x in result if x['required']]; overall='PASS' if required and all(x['status']=='PASS' for x in required) else ('FAIL' if any(x['status']=='FAIL' for x in required) else 'BLOCKED')
    write_json(out/'report.json',{'overall':overall,'config_sha256':digest,'results':result,'note':'Command evidence only; does not prove semantic correctness or security. Logs may contain project data; review before sharing.'}); print(overall, out/'report.json'); return 0 if overall=='PASS' else 1
if __name__=='__main__': sys.exit(main())
