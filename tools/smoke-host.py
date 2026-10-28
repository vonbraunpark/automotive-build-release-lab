#!/usr/bin/env python3
import pathlib
import struct
import subprocess
root = pathlib.Path(__file__).resolve().parents[1]
bin_dir = pathlib.Path(subprocess.check_output(["bazel", "info", "--config=release", "bazel-bin"], cwd=root, text=True).strip())
binary = bin_dir / "service/vehicle_status_service"
_, speed, battery = struct.unpack("<4sHB", (root / "tests/fixtures/telemetry.bin").read_bytes())
for args, code, contains in [(["--self-test"], 0, "Smoke test: PASS"),
                           ([str(speed / 10), str(battery)], 0, "MOVING"),
                           (["nan", "75"], 2, "ERROR"), (["42oops", "75"], 2, "ERROR"),
                           (["42", "75.2"], 2, "ERROR"), (["42", "101"], 2, "ERROR"),
                           ([], 2, "usage:")]:
    result = subprocess.run([str(binary), *args], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode != code or contains not in result.stdout:
        raise SystemExit(f"CLI smoke failed: {args}: {result.returncode}: {result.stdout}")
print("CLI fixture and input rejection: 7 PASS")
