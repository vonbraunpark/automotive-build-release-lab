#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out/evidence
python3 tools/check-inputs.py
bash tools/check-format.sh
for config in debug release; do
  bazel build --config="$config" //...
  bazel test --config="$config" //... --test_output=all
  mkdir -p "out/evidence/$config"
  cp -L bazel-testlogs/tests/*/test.xml "out/evidence/$config/" 2>/dev/null && :
  for test in vehicle_status_test vehicle_status_mock_test; do
    cp "bazel-testlogs/tests/$test/test.xml" "out/evidence/$config/$test.xml"
  done
 done
bash tools/run-clang-tidy.sh
bash tools/run-valgrind.sh
bazel query --output=graph //... > out/evidence/build-graph.dot
bazel run //service:vehicle_status_service -- --version
bazel run //service:vehicle_status_service -- --self-test
