# Yocto runner handoff

## Required environment

Use a dedicated **non-root** Ubuntu 24.04 user, outbound source-download access,
at least 100 GiB free disk (prefer 150+ GiB), 8+ GiB RAM and a persistent workspace.
The current implementation enforces non-root and 100 GiB as this project's runner policy.
Official system requirements vary by image; 90 GiB documented for core-image-sato is not
an exact minimum measurement for this project's smaller image.

Install the Scarthgap host dependencies using the official guide linked below, plus
Bazel 7.4.1, clang-format/clang-tidy 18, Valgrind, git-lfs, and the runner's QEMU networking
requirements. Confirm the host can create tun/tap devices or configure supported QEMU networking
before invoking testimage. Do not disable BitBake sanity checks to force a pass.

Register GitHub runner labels `self-hosted`, `linux`, `x64`, `yocto` only on this trusted runner.
Use a repository dedicated to this lab; do not connect untrusted fork PR code to it.

## Execute

```bash
git submodule update --init --recursive
git lfs pull
python3 tools/check-inputs.py
export YOCTO_WORK_DIR=/path/with/100GiB-free/automotive-yocto
bash tools/yocto-build.sh
```

The script stages sources at the current full SHA, checks out pinned Poky, enters the build
environment, adds the custom layer, writes a dedicated auto.conf and invokes package, image,
and `testimage` tasks. It deliberately preserves download and sstate caches between builds.
Run only one job at a time against this work directory.

`auto.conf` enables `create-spdx`. The image recipe selects `qemuarm64` through MACHINE,
installs vehicle-status, adds Dropbear and enables the OEQA runtime suite.
`debug-tweaks` is for emulator test access; this image is unsuitable for deployment in a car.

For interactive inspection after the build:

```bash
source "$YOCTO_WORK_DIR/poky/oe-init-build-env" "$YOCTO_WORK_DIR/build"
runqemu qemuarm64 automotive-lab-image nographic
# Inside the guest:
uname -m
vehicle-status-service --version
vehicle-status-service --self-test
```

## Completion evidence

Preserve `log.do_compile`, package manifest/IPK, final image manifest, kernel/rootfs,
`log.do_testimage`, `qemu_boot_log`, `ssh_target_log`, image SPDX, and output checksums.
The script copies deploy output and runtime logs to `out/yocto`. The build's tmp/work directory
retains individual compile logs; archive them before cleaning the runner.

Expected guest output is a **criterion**, not evidence from a completed run:

```text
Architecture: aarch64
Application version: 0.1.0
Commit: <full SHA matching SOURCE_REVISION>
Smoke test: PASS
```

A failed image build, missing manifest, skipped test, or host architecture output is not a pass.

## Primary references

- https://docs.yoctoproject.org/5.0.13/ref-manual/system-requirements.html
- https://docs.yoctoproject.org/scarthgap/test-manual/runtime-testing.html
- https://docs.yoctoproject.org/scarthgap/ref-manual/classes.html
- https://bazel.build/versions/7.4.0/docs/user-manual
- https://registry.bazel.build/modules/googletest/1.15.2
