#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="${YOCTO_WORK_DIR:-$root/yocto-work}"

# Collect diagnostics on both success and failure.
out="$root/out/yocto"
mkdir -p "$out"
rm -f "$out/validated-commit"

collect_diagnostics() {
  result=$?
  trap - EXIT
  set +e

  if [ "$result" -ne 0 ]; then
    rm -f "$out/validated-commit"
  fi
  printf '%s\n' "$result" > "$out/build.exit-code"

  if [ -d "$work/build/conf" ]; then
    mkdir -p "$out/build-config"
    cp "$work/build/conf/"*.conf "$out/build-config/"
  fi

  if [ -d "$work/build/tmp/work" ]; then
    (
      cd "$work/build"
      find tmp/work -type f \
        \( -name 'log.do_testimage*' \
        -o -name 'qemu_boot_log*' \
        -o -name 'ssh_target_log*' \
        -o -name 'log.do_compile*' \
        -o -name 'log.do_rootfs*' \) \
        -exec cp --parents '{}' "$out/" \;
    )
  fi

  exit "$result"
}
trap collect_diagnostics EXIT

# QEMU runtime tests require a prepared TAP device.
test -c /dev/net/tun || {
  echo 'ERROR: /dev/net/tun is missing.' >&2
  exit 2
}
command -v ip >/dev/null
command -v ping >/dev/null
if ! ip tuntap show | grep -q ': tap'; then
  echo 'ERROR: No TAP device. Prepare it before starting the runner job.' >&2
  exit 2
fi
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
