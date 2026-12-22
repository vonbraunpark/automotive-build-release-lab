# automotive-build-release-lab

Ansible 확장: [Ubuntu Runner 실행 방법](infra/ansible/README.md) · [2026-11-15 실제 검증 결과](docs/ansible-runner-validation-20261115.md).

최신 다중 버전 결과: [Ubuntu 20.04·22.04·24.04 검증](docs/ubuntu-matrix-validation-20261115.md).

자동차 임베디드 Linux용 C++ 라이브러리와 CLI의 빌드·검증·이미지 패키징 파이프라인.
기존 `furiosa-build-release-lab`과 분리한 개인 학습/포트폴리오 프로젝트입니다.
현재 구현은 차량 상태 분류 **CLI**이며 상주 daemon, CAN 연결 또는 실차 제어 서비스가 아닙니다.

## 실행 상태

실제 결과는 [검증 보고서](docs/validation-report.md)와 `docs/evidence/`를 기준으로 판단합니다.
Bazel 호스트 검증과 Yocto/QEMU ARM64 검증을 별도 상태로 기록합니다.
Yocto recipe, workflow 또는 runtime test 파일의 존재는 이미지 빌드/부팅 성공을 뜻하지 않습니다.

Milestone 10 재현 절차와 증거 인덱스:

- [Milestone 10 재현 절차](docs/milestone-10-reproduction.md)
- [검증 증거 인덱스](docs/evidence-index.md)

로컬 통합 릴리스 리허설 결과: `host_rehearsal: PASS` (13/13 검사 통과), `final_release: BLOCKED`.
차단 원인은 기존 `out/yocto/validated-commit` (`a29ead4…`)과 리허설 기준 커밋 (`a879281…`)의 불일치다.
기존 Yocto 증거는 수정하거나 덮어쓰지 않았다. 이번 리허설에는 Bazel 빌드, 원격 CI, 신규 Yocto 빌드, 실기기 검증이 포함되지 않는다.

## 구조

```mermaid
flowchart TD
  S["동일 C++ 소스와 Git revision"] --> B["Bazel Debug / Release"]
  B --> G["GTest / GMock 및 CLI 검사"]
  G --> Q["format / tidy / Valgrind"]
  Q --> A["고정 revision 소스 아카이브"]
  A --> Y["BitBake ARM64 타깃 컴파일"]
  Y --> I["최소 Linux 이미지와 SPDX"]
  I --> R["QEMU OEQA 런타임 검사"]
  R --> C["릴리스 후보와 checksum"]
  Q --> H["호스트 CLI 패키지와 제한 범위 SPDX"]
```

## 호스트 실행

Ubuntu 24.04, GCC 13, Bazel **7.4.1**, clang-format/clang-tidy **18**, Valgrind **3.22**를 사용합니다.
Bazel binary는 workflow에 SHA-256으로 고정했습니다. GoogleTest **v1.15.2**는 gitlink에 고정되어 있습니다.

```bash
git clone --recurse-submodules <YOUR_REPOSITORY_URL>
cd automotive-build-release-lab
git lfs install --local
git lfs pull
sudo apt-get update
sudo apt-get install -y g++ clang-format-18 clang-tidy-18 valgrind git-lfs
# Bazel 7.4.1 설치: .github/workflows/pull-request.yml의 checksum 확인 절차 사용
# clang-format / clang-tidy 명령이 18 버전을 가리키도록 준비
python3 tools/check-inputs.py
bazel build --config=debug //...
bazel test --config=debug //...
bazel build --config=release //...
bazel test --config=release //...
bazel run //service:vehicle_status_service -- --version
bazel run //service:vehicle_status_service -- 42.5 75
bash tools/ci.sh
python3 tools/smoke-host.py
python3 tools/negative-controls.py
bash tools/reproducibility.sh
bash tools/clean-checkout.sh  # 로컬 Git/LFS object로 새 checkout 검증
```

13개 GTest/GMock case가 2개 Bazel test target에 속합니다. Debug/Release에서 각각 실행합니다.
정상 상태·경계값·NaN/Inf·잘못된 입력·공급자 mock·I/O 오류·timeout 전파를 검사합니다.
`DataProvider::Read(timeout)`의 실제 deadline 보장은 구현체의 책임입니다.
Mock이 timeout 예외를 던지는 테스트를 실제 I/O 시간 제한 구현의 증거로 사용하지 않습니다.

`tools/ci.sh`는 JUnit XML을 모드별/타깃별로 보존합니다. clang-tidy는 실제 서비스와 라이브러리 소스를 검사합니다.
Valgrind는 두 테스트 실행 파일과 정상 CLI 경로를 검사하고, invalid access와 definite/indirect/possible leak에 실패합니다.
GoogleMock이 종료 시 유지하는 reachable 메모리는 출력하되 누수 실패로 계산하지 않습니다.
`negative-controls.py`는 결함을 넣고 기대 exit code와 진단을 함께 확인한 뒤 `finally`로 원본을 복원합니다.

## Git 입력 관리

- `third_party/googletest`: 외부 공통 테스트 라이브러리의 **실제 Git submodule**.
- `tests/fixtures/telemetry.bin`: 차량 상태 샘플의 **실제 Git LFS 객체**, 7바이트 little-endian `<4sHB>`.
- fixture는 헤더 `VST1`, 속도 0.1 kph 단위, 배터리 백분율을 포함합니다.
- `check-inputs.py`가 gitlink 일치, submodule 변경, LFS hydration, SHA-256 및 형식을 확인합니다.
- `smoke-host.py`가 fixture에서 읽은 값으로 실제 CLI를 실행합니다.
- 큰 파일이 필요하지 않으므로 크기를 부풀리지 않았습니다. 별도의 자체 공통 라이브러리 원격 저장소는 만들지 않았습니다.

## Yocto / ARM64

[실행 가이드](docs/yocto-runbook.md)를 따릅니다.
Poky **yocto-5.0.13 / scarthgap** commit `f16cffd030d21d12dd57bb95cfc310bda41f8a1f`를 고정했습니다.
`qemuarm64` + `core-image-minimal`을 상속한 `automotive-lab-image`를 사용합니다.

Bazel 호스트 ELF를 rootfs에 복사하지 않습니다. 검증한 동일 소스를 결정적인 tar.gz로 만들고,
BitBake의 `${CXX}`, `${AR}`, `${CPPFLAGS}`, `${CXXFLAGS}`, `${LDFLAGS}`로 타깃 바이너리를 컴파일합니다.
이는 **Bazel 호스트 빌드 + BitBake 타깃 컴파일 task 연결**입니다. Bazel ARM64 toolchain 구현으로 표현하면 안 됩니다.
Yocto의 아키텍처/라이선스/package QA를 비활성화하지 않았습니다.

```bash
bash tools/yocto-build.sh
# 내부 실행:
# bitbake vehicle-status
# bitbake automotive-lab-image
# bitbake -c testimage automotive-lab-image
```

OEQA는 QEMU 안에서 `uname -m`, 버전·revision 일치, fixture에 대응하는 정상 입력,
잘못된 입력의 exit code와 self-test를 확인합니다. `testimage`가 실패하면 검증 marker가 생성되지 않습니다.

## 패키징과 릴리스

마일스톤 10 재현 시작점은 `python3 tools/release-rehearsal.py`입니다.
이 명령은 오프라인 네이티브 호스트 리허설을 수행하며 Bazel 또는 ARM64 인증을 수행하지 않습니다.
재현 절차와 결과 해석은 [Milestone 10 재현 절차](docs/milestone-10-reproduction.md)를 참조합니다.
현재 리허설 결과는 `host_rehearsal: PASS` (13/13), `final_release: BLOCKED`입니다.

```bash
bazel build --config=release //service:vehicle_status_service
python3 tools/package-host.py
(cd out/release && sha256sum -c SHA256SUMS)
```

호스트 `.tar.gz`, manifest, SHA256SUMS와 **애플리케이션 바이너리 범위** SPDX 2.3을 생성합니다.
이 SPDX는 OS/동적 런타임 의존성을 전부 포함한 이미지 SBOM이 아닙니다.
ARM64 이미지 SBOM은 Yocto `create-spdx`가 생성하며 실제 이미지 빌드 후 확인해야 합니다.

| Workflow | 실행 위치 | 결과 |
|---|---|---|
| host-quality | GitHub-hosted Ubuntu 24.04 | Bazel, 테스트, 분석, 실패 탐지 로그 |
| yocto-arm64 | 전용 non-root self-hosted runner | package/image, QEMU boot, SPDX |
| release-candidate | 같은 전용 runner, tag/manual | host와 QEMU 검증을 다시 수행한 후보 artifact |

예정 schedule은 매일 UTC 17:00 / 한국 시간 다음 날 02:00입니다. GitHub에 workflow를 올리기 전에는 작동하지 않습니다.
Self-hosted job은 fork PR에 연결하지 않습니다.
현재 workflow는 **Actions artifact 후보 생성**까지만 구성되어 있으며 GitHub Release 게시/불변성 설정은 미구현입니다.
태그 보호와 immutable release는 저장소를 만든 뒤 정책을 설정하고 실제 게시 흐름을 검증해야 합니다.
성공한 원격 PR/Actions/Release 링크가 없으면 로컬 로그를 그 증거로 대체해 주장하지 않습니다.

## 포트폴리오 표현

검증 보고서의 완료 항목만 이력서에 기재합니다.
`Built and boot-verified a Yocto/BitBake-generated ARM64 Linux image in QEMU`는
실제 BitBake 성공 및 QEMU runtime 로그가 확보된 뒤에만 사용할 수 있습니다.

범위 밖: AUTOSAR, ISO 26262/ASPICE 인증, 실차/ECU 검증, OTA 안전성, 실제 CAN 수집.

License: MIT. GoogleTest는 해당 submodule의 BSD-3-Clause 라이선스를 따릅니다.
