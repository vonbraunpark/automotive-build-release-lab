#!/usr/bin/env python3
"""Confirm a cache hit for the actual library, without resetting shared statistics."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

root=Path(__file__).resolve().parents[1]
def stats():
    text=subprocess.check_output(['ccache','--print-stats'],text=True)
    return {line.split()[0]:int(line.split()[1]) for line in text.splitlines() if len(line.split())==2}
before=stats()
with tempfile.TemporaryDirectory(prefix='lab-ccache-') as directory:
    obj=Path(directory)/'vehicle-status.o'
    cmd=['g++','-std=c++17','-O2','-I',str(root),'-c',str(root/'lib/vehicle_status.cpp'),'-o',str(obj)]
    subprocess.run(cmd,check=True)
    first=hashlib.sha256(obj.read_bytes()).hexdigest()
    obj.unlink()
    subprocess.run(cmd,check=True)
    assert hashlib.sha256(obj.read_bytes()).hexdigest()==first
after=stats()
hits=sum(after.get(key,0)-before.get(key,0) for key in ['direct_cache_hit','preprocessed_cache_hit'])
assert hits>=1, 'No cache hit observed'
result={'status':'PASS','cache_hits_delta':hits,'object_sha256':first,'before':before,'after':after}
out=root/'out/ansible';out.mkdir(parents=True,exist_ok=True)
(out/'ccache.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':'PASS','cache_hits_delta':hits,'object_sha256':first}))
