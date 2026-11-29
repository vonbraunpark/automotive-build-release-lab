# Yocto C1 validation

## Environment
- Host: Ubuntu 24.04 on WSL2, x86_64
- Yocto/Poky: 5.0.13 Scarthgap
- Target: qemuarm64, AArch64
- Project commit: a29ead4a506baf4a535479a7f210408ec93c4e9d

## Results
- BitBake image build: 3944 tasks attempted, all succeeded.
- QEMU testimage: passed; 3 successes, 0 skipped, 0 failures, 0 errors.
- Passed tests: ping, SSH, vehicle-status runtime check.
- The final QEMU test ran on 2026-11-28. The deployed image filenames carry the 2026-11-24 build timestamp.

## Fix
- Changed the OEQA dependency declaration to a list so the vehicle-status test depends on the SSH test as intended.

## Evidence
- Evidence archive: `~/build-release-infra-restore/automotive-build-release-lab-c1-evidence-20261128.tar.gz`
- Archive checksum sidecar: `~/build-release-infra-restore/automotive-build-release-lab-c1-evidence-20261128.tar.gz.sha256`
- The archive contains the testimage log, validated commit, deploy images, manifests, and SPDX output.
