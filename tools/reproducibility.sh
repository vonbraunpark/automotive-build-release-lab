#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out/evidence
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for attempt in a b; do
  bazel --output_base="$work/$attempt" build --config=release //service:vehicle_status_service
  bin=$(bazel --output_base="$work/$attempt" info --config=release bazel-bin)
  cp "$bin/service/vehicle_status_service" "$work/$attempt.elf"
done
cmp "$work/a.elf" "$work/b.elf"
sha256sum "$work/a.elf" "$work/b.elf"
printf '%s\n' 'Independent Bazel output bases: byte-identical host ELF PASS'
