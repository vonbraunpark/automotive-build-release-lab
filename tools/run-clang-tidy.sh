#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
# Include generated build_info.h from the actual Bazel build.
bazel build --config=debug //service:vehicle_status_service
bin=$(bazel info --config=debug bazel-bin)
for source in lib/vehicle_status.cpp service/main.cpp; do
  clang-tidy "$source" --warnings-as-errors='*' -- -std=c++17 -I. -I"$bin"
 done
