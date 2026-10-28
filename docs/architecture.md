# Build and release decisions

1. Production C++17 library validates speed [0,300], battery [0,100], and finite numbers.
   The thin CLI prints a classification, version/revision, or built-in smoke result.
2. Bazel owns the host build and test graph. GoogleTest/GMock are one pinned submodule,
   consumed as a Bzlmod local path override; `.bazelignore` prevents recursive host target
   discovery from accidentally building upstream's own test suites as project targets.
3. Version comes from VERSION. The full commit SHA is a stable workspace status value;
   a stamped genrule writes build_info.h without modifying tracked application files.
4. Quality gates run on the same source revision. Negative controls verify that failures
   reach a nonzero process exit code. This local test is not a real failed PR record.
5. A deterministic source archive is the host/target boundary. The staging script refuses
   dirty application inputs, records a full revision, and sets archive uid/gid/mtime/order.
   The recipe compiles that source with the Yocto toolchain. No host ELF crosses the boundary.
6. The target static library, header and CLI are packaged by BitBake. Normal package QA,
   dynamic dependency inference, license checksums and architecture checks remain enabled.
7. An image derived from core-image-minimal installs the package and SSH test support.
   OEQA tests run in the booted ARM64 guest. Output and manifest logs are preserved.
8. Release candidate packaging requires successful host gates and the same commit's QEMU
   validation marker. Neither a handwritten PASS file nor a host-only SBOM proves ARM64 success.

## Reproducibility levels

- Fixed Bazel, GTest gitlink, Bzlmod lock and Poky revision constrain inputs.
- Independent output-base ELF comparison proves host executable equality in one host environment.
- Deterministic source archive equality proves transport archive repeatability.
- Neither result proves cross-host hermetic builds or bit-identical full Yocto images.
- Yocto rebuild comparison and sstate/cache metrics remain separate future validations.

## Known implementation boundaries

The common submodule is the upstream test library, not an independently authored vehicle library.
The CLI has no daemon lifecycle/systemd unit and no real data-provider implementation.
No OTA rollback mechanism is included in this scope. No safety certification is claimed.
The Yocto path uses a predefined target compile task, not Bazel cross-compilation.
