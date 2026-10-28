#!/usr/bin/env python3
"""Expected failures are PASS only with the expected exit code AND diagnostic."""
import json
import pathlib
import subprocess
root = pathlib.Path(__file__).resolve().parents[1]
out = root / "out/evidence/negative"
out.mkdir(parents=True, exist_ok=True)
results = []
def run(name, command, expected, diagnostic):
    result = subprocess.run(command, cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (out / (name + ".log")).write_text(result.stdout)
    passed = result.returncode == expected and diagnostic in result.stdout
    results.append({"name": name, "exit_code": result.returncode, "expected": expected, "detected": passed})
    if not passed:
        raise RuntimeError(f"{name}: gate did not detect the expected fault: {result.stdout[-1500:]}")
source = root / "lib/vehicle_status.cpp"
original = source.read_bytes()
try:
    source.write_bytes(original.replace(b'<= 10', b'< 10'))
    run("gtest-boundary-regression", ["bazel", "test", "//tests:vehicle_status_test", "--test_output=all"], 3, "LowBatteryBoundary")
finally:
    source.write_bytes(original)
try:
    source.write_bytes(original + b'\nint badly_formatted( ){return 1;}\n')
    run("format", ["bash", "tools/check-format.sh"], 123, "code should be clang-formatted")
finally:
    source.write_bytes(original)
probe = out / "fault.cpp"
probe.write_text("int main() { int *p = nullptr; return *p; }\n")
run("static-null-dereference", ["clang-tidy", str(probe), "--warnings-as-errors=*", "--", "-std=c++17"], 1, "Dereference of null pointer")
probe.write_text("#include <cstdlib>\nint main() { void * volatile p = std::malloc(64); (void)p; return 0; }\n")
subprocess.run(["g++", "-g", "-O0", str(probe), "-o", str(out / "leak")], check=True)
run("valgrind-leak", ["valgrind", "--leak-check=full", "--show-leak-kinds=all", "--errors-for-leak-kinds=definite,indirect,possible", "--error-exitcode=99", str(out / "leak")], 99, "definitely lost")
fixture = root / "tests/fixtures/telemetry.bin"
data = fixture.read_bytes()
try:
    fixture.write_text("version https://git-lfs.github.com/spec/v1\n")
    run("unhydrated-lfs", ["python3", "tools/check-inputs.py"], 1, "fixture missing/LFS pointer/corrupt")
finally:
    fixture.write_bytes(data)
# Move the submodule worktree away without changing its stored Git revision.
submodule = root / "third_party/googletest"
hidden = root / "third_party/googletest.negative-control"
submodule.rename(hidden)
try:
    submodule.mkdir()
    run("missing-submodule", ["python3", "tools/check-inputs.py"], 1, "submodule missing or revision mismatch")
finally:
    submodule.rmdir()
    hidden.rename(submodule)
(out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
subprocess.run(["bazel", "test", "--config=release", "--nocache_test_results", "//..."], cwd=root, check=True)
print(f"Negative controls detected and original tests restored: {len(results)} PASS")
