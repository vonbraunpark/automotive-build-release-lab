#!/usr/bin/env python3
import hashlib
import json
import pathlib
import subprocess

root = pathlib.Path(__file__).resolve().parents[1]
subprocess.run(["git", "submodule", "status", "--recursive"], cwd=root, check=True,
               stdout=subprocess.PIPE, text=True).check_returncode()
status = subprocess.check_output(["git", "submodule", "status", "--recursive"], cwd=root, text=True)
if not status or any(line[0] != " " for line in status.splitlines()):
    raise SystemExit("submodule missing or revision mismatch")
subprocess.run(["git", "-C", str(root / "third_party/googletest"), "diff", "--exit-code"], check=True)
metadata = json.loads((root / "tests/fixtures/manifest.json").read_text())
for name, expected in metadata.items():
    payload = (root / "tests/fixtures" / name).read_bytes()
    if hashlib.sha256(payload).hexdigest() != expected:
        raise SystemExit(f"fixture missing/LFS pointer/corrupt: {name}")
# Decode a real fixed-format telemetry sample: magic, speed (0.1 kph), battery.
import struct
payload = (root / "tests/fixtures/telemetry.bin").read_bytes()
magic, speed, battery = struct.unpack("<4sHB", payload)
if magic != b"VST1" or speed > 3000 or battery > 100:
    raise SystemExit("invalid telemetry fixture")
print("Inputs: submodule revision and hydrated LFS telemetry fixture PASS")
