#!/usr/bin/env python3
"""Make a deterministic, self-contained source archive for target compilation."""
import gzip
import hashlib
import io
import pathlib
import subprocess
import tarfile
root = pathlib.Path(__file__).resolve().parents[1]
rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
# Refuse to attribute modified application inputs to an old source revision.
subprocess.run(["git", "diff", "--exit-code", "HEAD", "--", "lib", "service", "VERSION", "LICENSE"], cwd=root, check=True)
version = (root / "VERSION").read_text().strip()
entries = {name: (root / name).read_bytes() for name in
           ["lib/vehicle_status.cpp", "lib/vehicle_status.h", "service/main.cpp", "LICENSE", "VERSION"]}
entries["build_info.h"] = f'#pragma once\n#define LAB_VERSION "{version}"\n#define LAB_COMMIT "{rev}"\n'.encode()
entries["SOURCE_REVISION"] = (rev + "\n").encode()
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w") as tar:
    for name, data in sorted(entries.items()):
        info = tarfile.TarInfo("vehicle-status/" + name)
        info.size, info.mtime, info.mode = len(data), 0, 0o644
        tar.addfile(info, io.BytesIO(data))
out = root / "meta-build-release-lab/recipes-apps/vehicle-status"
(out / "files").mkdir(parents=True, exist_ok=True)
payload = gzip.compress(buf.getvalue(), mtime=0)
(out / "files/vehicle-status-source.tar.gz").write_bytes(payload)
(out / "vehicle-status-source.inc").write_text(
    f'LAB_SOURCE_REV = "{rev}"\nSRC_URI[sha256sum] = "{hashlib.sha256(payload).hexdigest()}"\n')
print(f"Staged source {rev} sha256={hashlib.sha256(payload).hexdigest()}")
