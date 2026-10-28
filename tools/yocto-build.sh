#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="${YOCTO_WORK_DIR:-$root/yocto-work}"
if [ "$(id -u)" = 0 ]; then
  echo 'ERROR: BitBake requires a non-root build user.' >&2; exit 2
fi
mkdir -p "$work"
free_kb=$(df -Pk "$work" | awk 'END {print $4}')
if [ "$free_kb" -lt 104857600 ]; then
  echo 'ERROR: provision at least 100 GiB free for this lab runner.' >&2; exit 2
fi
python3 "$root/tools/stage-yocto-source.py"
# Pin a tested release commit; do not follow a moving branch.
poky_rev=$(cat "$root/yocto/poky.rev")
if [ ! -d "$work/poky/.git" ]; then
  git clone --no-checkout https://github.com/yoctoproject/poky.git "$work/poky"
fi
git -C "$work/poky" fetch origin "$poky_rev"
git -C "$work/poky" checkout --detach "$poky_rev"
set +u
source "$work/poky/oe-init-build-env" "$work/build"
set -u
bitbake-layers show-layers | grep -F "$root/meta-build-release-lab" || bitbake-layers add-layer "$root/meta-build-release-lab"
cat > conf/auto.conf <<'CONF'
MACHINE = "qemuarm64"
PACKAGE_CLASSES = "package_ipk"
BB_NUMBER_THREADS = "2"
PARALLEL_MAKE = "-j2"
INHERIT += "create-spdx"
CONF
# pipefail preserves a failed build even when log collection succeeds.
mkdir -p "$root/out/yocto"
bitbake vehicle-status 2>&1 | tee "$root/out/yocto/package-build.log"
find tmp/work -type f -path '*/vehicle-status/*/temp/log.do_*' \
  -exec cp --parents '{}' "$root/out/yocto/" \;
bitbake automotive-lab-image 2>&1 | tee "$root/out/yocto/image-build.log"
bitbake -c testimage automotive-lab-image 2>&1 | tee "$root/out/yocto/testimage.log"
# Only successful QEMU tests produce this marker; release checks require it.
printf '%s\n' "$(git -C "$root" rev-parse HEAD)" > "$root/out/yocto/validated-commit"
mkdir -p "$root/out/yocto/deploy"
cp -aL tmp/deploy/images/qemuarm64/. "$root/out/yocto/deploy/"
find tmp/work -type f \( -name 'log.do_testimage*' -o -name 'qemu_boot_log*' -o -name 'ssh_target_log*' \)   -exec cp --parents '{}' "$root/out/yocto/" \;
# Preserve Yocto-generated SPDX documents and package manifests.
if [ -d tmp/deploy/spdx ]; then cp -aL tmp/deploy/spdx "$root/out/yocto/"; fi
