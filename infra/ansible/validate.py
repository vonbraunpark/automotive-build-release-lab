#!/usr/bin/env python3
"""Run configure twice, repair drift, then execute the real C++ build via Ansible."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--runner-root', default='/opt/automotive-build-runner')
parser.add_argument('--become-method', default='sudo')
args = parser.parse_args()
evidence = PROJECT/'out/ansible'
evidence.mkdir(parents=True, exist_ok=True)
root = Path(args.runner_root)
env = dict(os.environ, ANSIBLE_CONFIG=str(HERE/'ansible.cfg'), ANSIBLE_NOCOLOR='1')
results = {}

def run(phase, playbook):
    cmd = ['ansible-playbook','-i',str(HERE/'inventory.ini'),str(HERE/playbook),
           '--become-method',args.become_method,'-e',json.dumps({'runner_root':str(root),'runner_validate_drift':True})]
    process = subprocess.run(cmd, cwd=HERE, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (evidence/(phase+'.log')).write_text(process.stdout)
    print(process.stdout,flush=True)
    matches = re.findall(r'localhost\s+:\s+ok=(\d+)\s+changed=(\d+)\s+unreachable=(\d+)\s+failed=(\d+)\s+skipped=(\d+)\s+rescued=(\d+)\s+ignored=(\d+)',process.stdout)
    if process.returncode or len(matches)!=1:
        raise RuntimeError(f'{phase} failed; inspect {phase}.log')
    stats=dict(zip(['ok','changed','unreachable','failed','skipped','rescued','ignored'],map(int,matches[0])))
    if any(stats[k] for k in ['unreachable','failed','rescued','ignored']):
        raise RuntimeError(f'{phase} has nonzero failure statistics')
    results[phase]=stats
    return stats

run('01-configure','configure.yml')
assert run('02-idempotency','configure.yml')['changed']==0, 'second configure is not idempotent'
config=root/'ccache.conf'
baseline=config.read_bytes()
# This is an explicit disposable-runner drift test; restore even if Ansible fails.
try:
    run('03-inject-drift','drift.yml')
    results['drift_before_sha256']=hashlib.sha256(config.read_bytes()).hexdigest()
    assert config.read_bytes()!=baseline
    assert run('03-repair-drift','configure.yml')['changed']>=1
    assert config.read_bytes()==baseline, 'Ansible did not restore exact managed content'
finally:
    if config.read_bytes()!=baseline:run('03-emergency-restore','configure.yml')
assert run('04-after-repair','configure.yml')['changed']==0
results['config_restored_sha256']=hashlib.sha256(config.read_bytes()).hexdigest()
run('05-build','build.yml')
build=json.loads((PROJECT/'out/rehearsal/summary.json').read_text())
assert build['host_rehearsal']=='PASS'
results['host_build']=build
results['ansible_version']=subprocess.check_output(['ansible-playbook','--version'],text=True)
results['os_release']=Path('/etc/os-release').read_text()
results['status']='PASS'
(evidence/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
print('ANSIBLE CONFIGURE / IDEMPOTENCY / DRIFT REPAIR / REAL BUILD PASS',flush=True)
