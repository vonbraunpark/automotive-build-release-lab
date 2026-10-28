#!/usr/bin/env bash
# Verify committed source using a fresh local clone; transport is local, not GitHub.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
GIT_LFS_SKIP_SMUDGE=1 git clone --no-local "$root" "$work/checkout"
clone="$work/checkout"
git -C "$clone" lfs install --local
# Seed the real local LFS object cache, then let LFS hydrate its pointer.
mkdir -p "$clone/.git/lfs/objects"
cp -a "$root/.git/lfs/objects/." "$clone/.git/lfs/objects/"
git -C "$clone" lfs checkout
# Fetch the pinned upstream commit from its existing Git object store, not its worktree.
git -C "$clone" submodule init
git -C "$clone" config submodule.third_party/googletest.url "$root/.git/modules/third_party/googletest"
git -c protocol.file.allow=always -C "$clone" submodule update --init --recursive
cd "$clone"
python3 tools/check-inputs.py
test -z "$(git status --porcelain)"
bazel build --config=release //...
bazel test --config=release --nocache_test_results //...
python3 tools/smoke-host.py
bin=$(bazel info --config=release bazel-bin)
"$bin/service/vehicle_status_service" --version
printf '%s\n' 'Fresh local Git clone + submodule + LFS hydration: PASS'
