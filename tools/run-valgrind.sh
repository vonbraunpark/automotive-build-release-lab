#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bazel build --config=debug //service:vehicle_status_service //tests:vehicle_status_test //tests:vehicle_status_mock_test
for binary in bazel-bin/tests/vehicle_status_test bazel-bin/tests/vehicle_status_mock_test; do
  valgrind --leak-check=full --show-leak-kinds=all --errors-for-leak-kinds=definite,indirect,possible --error-exitcode=99 "$binary"
done
for args in '--self-test' '50 80' '--version'; do
  # Controlled test arguments; intentional word splitting.
  valgrind --leak-check=full --show-leak-kinds=all --errors-for-leak-kinds=definite,indirect,possible --error-exitcode=99 bazel-bin/service/vehicle_status_service $args
done
