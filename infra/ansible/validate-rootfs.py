#!/usr/bin/env python3
"""Controller-side validation of the same role against a prepared Ubuntu rootfs.

Launch inside a user/PID/mount namespace with a proc mount in the target rootfs.
Controller Python must satisfy ansible-core; target Python stays distro-native.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parent.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--rootfs',type=Path,required=True)
parser.add_argument('--version',choices=['20.04','22.04','24.04'],required=True)
parser.add_argument('--allow-legacy',action='store_true')
args=parser.parse_args()
root=args.rootfs.resolve()
out=PROJECT/'out/ubuntu-matrix'/args.version
out.mkdir(parents=True,exist_ok=True)
if os.geteuid()!=0:raise SystemExit('Run within the prepared unprivileged root user namespace.')
inventory={'all':{'children':{'build_runners':{'hosts':{'localhost':{
    'ansible_connection':'community.general.chroot','ansible_host':str(root),
    'ansible_python_interpreter':'/usr/bin/python3','ansible_become':False,
}}}}}}
inventory_path=out/'inventory.json'
inventory_path.write_text(json.dumps(inventory,indent=2)+'\n')
env=dict(os.environ,ANSIBLE_CONFIG=str(HERE/'ansible.cfg'),ANSIBLE_NOCOLOR='1',ANSIBLE_LOCAL_TEMP=str(out/'controller-tmp'))
variables={'runner_root':'/opt/automotive-build-runner','runner_project_dir':'/lab',
           'runner_validate_drift':True,'runner_allow_legacy_ubuntu':args.allow_legacy}
results={'version':args.version,'legacy_opt_in':args.allow_legacy,'status':'RUNNING','phases':{}}
(out/'summary.json').write_text(json.dumps(results,indent=2)+'\n')

def run(phase,play,extra=None,expected_exit=0):
    values=dict(variables,**(extra or {}))
    cmd=['ansible-playbook','-i',str(inventory_path),str(HERE/play),'-e',json.dumps(values)]
    lines=[]
    with (out/(phase+'.log')).open('w') as log:
        proc=subprocess.Popen(cmd,cwd=HERE,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        for line in proc.stdout:
            log.write(line);log.flush();lines.append(line)
            print(line,end='',flush=True)
        rc=proc.wait()
    text=''.join(lines)
    matches=re.findall(r'localhost\s+:\s+ok=(\d+)\s+changed=(\d+)\s+unreachable=(\d+)\s+failed=(\d+)\s+skipped=(\d+)\s+rescued=(\d+)\s+ignored=(\d+)',text)
    if rc!=expected_exit or len(matches)!=1:raise RuntimeError(f'{phase}: exit {rc}, expected {expected_exit}')
    stats=dict(zip(['ok','changed','unreachable','failed','skipped','rescued','ignored'],map(int,matches[0])))
    if expected_exit==0 and any(stats[k] for k in ['unreachable','failed','rescued','ignored']):raise RuntimeError(phase+' failed stats')
    results['phases'][phase]=stats
    return stats

try:
    if args.version=='20.04':
        rejected=run('00-legacy-default-rejected','configure.yml',{'runner_allow_legacy_ubuntu':False},expected_exit=2)
        if rejected['changed']!=0 or rejected['failed']!=1:raise RuntimeError('Legacy guard did not fail before mutation')
    run('01-configure','configure.yml')
    if run('02-idempotency','configure.yml')['changed']!=0:raise RuntimeError('Second configure changed state')
    config=root/'opt/automotive-build-runner/ccache.conf'
    baseline=config.read_bytes()
    try:
        run('03-inject-drift','drift.yml')
        if config.read_bytes()==baseline:raise RuntimeError('Drift not injected')
        results['drift_sha256']=hashlib.sha256(config.read_bytes()).hexdigest()
        if run('04-repair','configure.yml')['changed']!=1 or config.read_bytes()!=baseline:raise RuntimeError('Exact config restoration failed')
    finally:
        if config.read_bytes()!=baseline:run('emergency-restore','configure.yml')
    if run('05-after-repair','configure.yml')['changed']!=0:raise RuntimeError('Not converged after repair')
    run('06-build','build.yml')
    target=root/'lab/out'
    for name in ['ansible','rehearsal']:
        shutil.copytree(target/name,out/name,dirs_exist_ok=True)
    build=json.loads((out/'rehearsal/summary.json').read_text())
    cache=json.loads((out/'ansible/ccache.json').read_text())
    if build['host_rehearsal']!='PASS' or cache['status']!='PASS':raise RuntimeError('Build/cache result failed')
    results['build']=build;results['ccache']=cache
    results['os_release']=(root/'etc/os-release').read_text()
    results['target_python']=subprocess.check_output(['chroot',str(root),'python3','--version'],text=True).strip()
    results['compiler']=subprocess.check_output(['chroot',str(root),'g++','--version'],text=True).splitlines()[0]
    results['bazel']=subprocess.check_output(['chroot',str(root),'/opt/automotive-build-runner/bin/bazel','--version'],text=True).strip()
    results['controller']=subprocess.check_output(['ansible-playbook','--version'],text=True)
    results['packages']=subprocess.check_output(['chroot',str(root),'dpkg-query','-W','-f=${Package}\t${Version}\n','g++','cmake','ccache','git','python3','python3-apt'],text=True)
    results['restored_sha256']=hashlib.sha256(baseline).hexdigest()
    results['status']='PASS'
except Exception as error:
    results['status']='FAIL';results['error']=str(error)
    raise
finally:
    (out/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
print('MATRIX TARGET PASS:',args.version,flush=True)
