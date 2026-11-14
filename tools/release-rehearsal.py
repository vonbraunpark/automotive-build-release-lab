#!/usr/bin/env python3
"""Offline native-host release rehearsal. Does not certify Bazel or ARM64."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tarfile
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out/rehearsal'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(args, expected=0, cwd=ROOT):
    p = subprocess.run([str(a) for a in args], cwd=cwd, text=True, capture_output=True)
    with (OUT / 'execution.log').open('a') as log:
        log.write('$ ' + ' '.join(str(a) for a in args) + '\n' + p.stdout + p.stderr + f'EXIT={p.returncode}\n')
    if p.returncode != expected:
        raise RuntimeError(f'Unexpected exit {p.returncode}: {args[0]}')
    return p.stdout + p.stderr

def verify(candidate, tag):
    sums = candidate / 'SHA256SUMS'
    entries = {}
    for line in sums.read_text().splitlines():
        match = re.fullmatch(r'([0-9a-f]{64})  ([A-Za-z0-9_.-]+)', line)
        if not match or match[2] in entries or match[2] == 'SHA256SUMS':
            raise ValueError('invalid checksum inventory')
        entries[match[2]] = match[1]
    actual = {p.name for p in candidate.iterdir()}
    if actual != set(entries) | {'SHA256SUMS'}:
        raise ValueError('missing or extra candidate asset')
    for name, checksum in entries.items():
        p = candidate / name
        if not p.is_file() or p.is_symlink() or digest(p) != checksum:
            raise ValueError('checksum mismatch: ' + name)
    manifest = json.loads((candidate / 'manifest.json').read_text())
    if not re.fullmatch(r'v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', tag):
        raise ValueError('invalid stable SemVer tag')
    if tag != 'v' + manifest['version']:
        raise ValueError('tag/version mismatch')
    expected_assets = {'manifest.json', manifest['archive']}
    if set(entries) != expected_assets:
        raise ValueError('unexpected inventory')
    with tarfile.open(candidate / manifest['archive']) as tar:
        members = tar.getmembers()
        if {m.name for m in members} != {'bin/vehicle-status-service', 'LICENSE'} or len(members) != 2:
            raise ValueError('unexpected archive contents')
        if any(not m.isfile() for m in members):
            raise ValueError('nonregular archive entry')
        binary = tar.extractfile('bin/vehicle-status-service').read()
        if hashlib.sha256(binary).hexdigest() != manifest['binary_sha256']:
            raise ValueError('binary/manifest mismatch')
    return manifest

def smoke(candidate, tag, commit):
    manifest = verify(candidate, tag)
    with tempfile.TemporaryDirectory(prefix='lab-install-') as tmp:
        binary = Path(tmp) / 'vehicle-status-service'
        with tarfile.open(candidate / manifest['archive']) as tar:
            binary.write_bytes(tar.extractfile('bin/vehicle-status-service').read())
        binary.chmod(0o755)
        text = run([binary, '--version'])
        if f'Commit: {commit}\n' not in text or f'Application version: {manifest["version"]}\n' not in text:
            raise ValueError('installed binary provenance mismatch')
        for args, expected, token in [(['--self-test'], 0, 'PASS'), (['42.5','75'],0,'MOVING'), (['0','80'],0,'PARKED'), (['50','10'],0,'LOW_BATTERY'), (['nan','80'],2,'ERROR'), (['301','80'],2,'ERROR'), (['1','101'],2,'ERROR'), (['junk','80'],2,'ERROR')]:
            if token not in run([binary, *args], expected):
                raise ValueError('installed smoke mismatch')

def build(directory, version, commit):
    directory.mkdir(parents=True)
    (directory / 'build_info.h').write_text(f'#pragma once\n#define LAB_VERSION "{version}"\n#define LAB_COMMIT "{commit}"\n')
    common = ['g++','-std=c++17','-Wall','-Wextra','-Werror','-I',ROOT,'-I',directory]
    lib = ROOT / 'lib/vehicle_status.cpp'
    binary = directory / 'vehicle-status-service'
    run([*common, '-O2', '-DNDEBUG', lib, ROOT/'service/main.cpp','-o',binary])
    gt = ROOT / 'third_party/googletest'
    for mode, flags in [('debug',['-O0','-g']),('release',['-O2','-DNDEBUG'])]:
        test = directory / ('tests-' + mode)
        run([*common,*flags,'-pthread','-isystem',gt/'googletest/include','-isystem',gt/'googlemock/include','-I',gt/'googletest','-I',gt/'googlemock',lib,ROOT/'tests/vehicle_status_test.cpp',ROOT/'tests/vehicle_status_mock_test.cpp',gt/'googletest/src/gtest-all.cc',gt/'googletest/src/gtest_main.cc',gt/'googlemock/src/gmock-all.cc','-o',test])
        xml = directory / (mode + '.xml')
        run([test, '--gtest_output=xml:' + str(xml)])
        result = ET.parse(xml).getroot()
        if int(result.attrib['tests']) != 13 or int(result.attrib['failures']) != 0 or int(result.attrib['disabled']) != 0 or int(result.attrib['errors']) != 0:
            raise ValueError('JUnit gate failed')
    return binary

def package(binary, directory, version, commit):
    directory.mkdir()
    archive = f'vehicle-status-{version}-linux-{platform.machine()}.tar.gz'
    with (directory / archive).open('wb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode='w') as tar:
                for path, name, mode in [(binary,'bin/vehicle-status-service',0o755),(ROOT/'LICENSE','LICENSE',0o644)]:
                    data = path.read_bytes()
                    info = tarfile.TarInfo(name)
                    info.size, info.mode, info.mtime = len(data), mode, 0
                    tar.addfile(info, io.BytesIO(data))
    manifest = {'version':version,'commit':commit,'architecture':platform.machine(),'archive':archive,'binary_sha256':digest(binary),'scope':'native-host-rehearsal; not Bazel/Yocto/ARM64','compiler':run(['g++','--version']).splitlines()[0]}
    (directory / 'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    (directory / 'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.name}\n' for p in sorted(directory.iterdir())))

def arm64_gate(commit):
    # Local existence checks are prerequisites, not authentication or proof of boot.
    base = ROOT / 'out/yocto'
    required = ['validated-commit','package-build.log','image-build.log','testimage.log','deploy','spdx']
    missing = [name for name in required if not (base/name).exists()]
    if missing:
        raise ValueError('ARM64 evidence missing: ' + ', '.join(missing))
    if (base/'validated-commit').read_text().strip() != commit:
        raise ValueError('ARM64 evidence commit mismatch')
    raise ValueError('ARM64 evidence requires trusted CI producer and image-bound runtime attestation; publication disabled')

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    results = []
    def check(name, fn):
        fn()
        results.append({'check':name,'result':'PASS'})
        print('PASS', name, flush=True)
    def reject(name, fn, diagnostic):
        try:
            fn()
        except (ValueError, FileNotFoundError) as error:
            if diagnostic not in str(error):
                raise
            results.append({'check':name,'result':'PASS','expected_rejection':str(error)})
            print('PASS', name, '-> BLOCKED:',error,flush=True)
        else:
            raise RuntimeError('gate incorrectly accepted: '+name)
    version = (ROOT/'VERSION').read_text().strip()
    commit = run(['git','rev-parse','HEAD']).strip()
    # Prevent an uncommitted application from claiming a clean revision.
    run(['git','diff','--exit-code','HEAD','--','lib','service','tests','VERSION','LICENSE'])
    with tempfile.TemporaryDirectory(prefix='release-build-') as tmp:
        binary = build(Path(tmp)/'build-a',version,commit)
        results.append({'check':'GTest/GMock Debug + Release','result':'PASS','cases_per_mode':13})
        candidate = OUT/'candidate'
        if candidate.exists():
            shutil.rmtree(candidate)
        package(binary,candidate,version,commit)
        tag = 'v'+version
        check('candidate inventory and SHA256',lambda:verify(candidate,tag))
        check('fresh-directory installed CLI: 8 scenarios',lambda:smoke(candidate,tag,commit))
        # Build the service again in a different absolute path; do not duplicate test compilation.
        second = Path(tmp)/'build-b'
        second.mkdir()
        shutil.copyfile(Path(tmp)/'build-a/build_info.h',second/'build_info.h')
        run(['g++','-std=c++17','-Wall','-Wextra','-Werror','-O2','-DNDEBUG','-I',ROOT,'-I',second,ROOT/'lib/vehicle_status.cpp',ROOT/'service/main.cpp','-o',second/'vehicle-status-service'])
        other = Path(tmp)/'candidate-b'
        package(second/'vehicle-status-service',other,version,commit)
        def reproducible():
            if (candidate/'SHA256SUMS').read_bytes() != (other/'SHA256SUMS').read_bytes():
                raise ValueError('rebuild differs')
        check('same-toolchain two-path binary and package reproducibility',reproducible)
        reject('tag mismatch',lambda:verify(candidate,'v9.9.9'),'tag/version mismatch')
        reject('malformed tag',lambda:verify(candidate,'v0.1.0;bad'),'invalid stable SemVer')
        for kind in ['tamper','missing','extra','traversal','duplicate','binary-manifest']:
            bad = Path(tmp)/kind
            shutil.copytree(candidate,bad)
            archive = next(bad.glob('*.tar.gz'))
            diagnostic = {'tamper':'checksum mismatch','missing':'missing or extra','extra':'missing or extra','traversal':'invalid checksum','duplicate':'invalid checksum','binary-manifest':'binary/manifest mismatch'}[kind]
            if kind == 'tamper':
                with archive.open('ab') as file: file.write(b'corrupt')
            elif kind == 'missing': archive.unlink()
            elif kind == 'extra': (bad/'unexpected.txt').write_text('extra')
            elif kind == 'traversal': (bad/'SHA256SUMS').write_text('0'*64+'  ../outside\n')
            elif kind == 'duplicate':
                with (bad/'SHA256SUMS').open('a') as file: file.write((bad/'SHA256SUMS').read_text().splitlines()[0]+'\n')
            else:
                path = bad/'manifest.json'
                data = json.loads(path.read_text());data['binary_sha256']='0'*64
                path.write_text(json.dumps(data))
                (bad/'SHA256SUMS').write_text(''.join(f'{digest(p)}  {p.name}\n' for p in sorted(bad.iterdir()) if p.name!='SHA256SUMS'))
            reject(kind,lambda:verify(bad,tag),diagnostic)
        reject('ARM64 final-release gate',lambda:arm64_gate(commit),'ARM64 evidence missing')
        for mode in ['debug','release']:
            shutil.copyfile(Path(tmp)/'build-a'/f'{mode}.xml',OUT/f'{mode}.xml')
    summary = {'project':'automotive-build-release-infra-lab','source_commit':commit,'version':version,'host_rehearsal':'PASS','final_release':'BLOCKED','remote_ci':'NOT_RUN','bazel_this_session':'NOT_RUN','yocto_arm64_qemu':'NOT_RUN','checks':results}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('HOST REHEARSAL PASS; FINAL ARM64 RELEASE BLOCKED',flush=True)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    main()
