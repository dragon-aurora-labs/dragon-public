"""Local, explicitly approved directory security scan; not a sandbox."""
import argparse, json, os, pathlib, subprocess, sys, tempfile
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
GITLEAKS = ROOT / 'tools/security/gitleaks-v8.30.1/gitleaks.exe'
TRIVY = ROOT / 'tools/security/trivy-v0.76.2/trivy.exe'
CACHE = ROOT / 'tools/security/trivy-cache'

def scan(argv, finding_code, cwd):
    try:
        if not pathlib.Path(argv[0]).is_file():
            raise FileNotFoundError('scanner missing')
        proc = subprocess.run([str(x) for x in argv], cwd=cwd, stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=300, shell=False)
        code = proc.returncode
        status = 'PASS' if code == 0 else 'FAIL' if code == finding_code else 'BLOCKED'
        return {'status': status, 'exit_code': code}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {'status': 'BLOCKED', 'exit_code': None, 'reason': type(e).__name__}

def overall(results):
    states = {r['status'] for r in results.values()}
    return 'FAIL' if 'FAIL' in states else 'PASS' if states == {'PASS'} else 'BLOCKED'

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project', required=True)
    a = p.parse_args()
    target = pathlib.Path(a.project).resolve(strict=True)
    if not target.is_dir() or target == pathlib.Path(target.anchor) or target == pathlib.Path.home().resolve():
        p.error('Specify a single authorized project directory, not a drive or home directory')
    out = ROOT / 'activation' / 'security-gates'
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='policy-', dir=out) as tmp:
        policy = pathlib.Path(tmp)
        config = policy / 'gitleaks.toml'
        config.write_text('[extend]\nuseDefault = true\n', encoding='utf-8')
        ignore = policy / 'empty.ignore'
        ignore.touch()
        # Use a trusted working directory and explicit policy paths. Do not print raw findings.
        results = {
            'gitleaks_directory': scan([GITLEAKS, 'dir', target, '--config', config, '--gitleaks-ignore-path', ignore, '--redact=100', '--ignore-gitleaks-allow', '--exit-code', '17'], 17, policy),
            'trivy_config_high_critical': scan([TRIVY, '--cache-dir', CACHE, 'config', target, '--severity', 'HIGH,CRITICAL', '--exit-code', '18', '--skip-check-update', '--skip-version-check', '--disable-telemetry', '--ignorefile', ignore], 18, policy),
        }
    status = overall(results)
    report = {'project': str(target), 'overall': status, 'results': results,
              'scope': 'Directory secret scan and HIGH/CRITICAL configuration scan; no Git history, dependency, image, or SAST scan. PASS means no findings reported in this scope, not security certification.',
              'notes': 'Scanner output intentionally suppressed; only status and exit codes recorded. Cached Trivy checks; not a network sandbox.'}
    path = out / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ') + '.json')
    path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2)); print('Report:', path)
    return {'PASS': 0, 'FAIL': 1, 'BLOCKED': 2}[status]

if __name__ == '__main__':
    sys.exit(main())