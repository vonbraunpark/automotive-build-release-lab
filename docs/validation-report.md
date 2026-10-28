# 실제 실행 검증 보고서

검증일: 2026-10-28 (한국 시간 기준 날짜)

**호스트 빌드·시험·분석·패키징은 실행 검증 완료했습니다. Yocto 이미지 생성과 QEMU ARM64 부팅은 아직 검증하지 않았습니다.**
프로젝트 전체 완료나 ARM64 부팅 성공으로 표현하지 않습니다.

## 검증 대상

- 코드 revision: `1b6ed3167af6fcf7fd103dd8eb1b4e3e634a99bf`
- 이후 추가되는 검증 보고서/로그 및 소스 아카이브는 위 revision의 결과를 보존합니다.
- Ubuntu 24.04, x86_64, GCC 13, Bazel 7.4.1, LLVM 18.1.3, Valgrind 3.22.0.
- 환경 세부사항: [environment.txt](evidence/environment.txt)
- 실행 환경 제약에 맞춰 Bazel을 `--batch`로 실행하고 Java에 시스템 CA를 지정했습니다.
- LLVM/Valgrind는 Ubuntu 패키지에서 추출해 사용했고, 호스트 libc와 일치하는 debug symbol을 준비했습니다.

## 실제 통과 항목

| 항목 | 관찰 결과 | 증거 |
|---|---|---|
| Bazel Debug / Release | 각 모드에서 프로젝트 전체 target 빌드 성공 | host-quality.log |
| GTest/GMock | 13 cases × 2 modes, failure/error 0 | debug/*.xml, release/*.xml |
| clang-format 18 | 프로젝트 헤더·소스 형식 검사 통과 | host-quality.log |
| clang-tidy 18 | 라이브러리·CLI 분석 통과 | host-quality.log |
| Valgrind | 테스트 2개와 CLI 경로 3개 모두 오류 0 | host-quality.log |
| CLI integration | fixture 입력·잘못된 문자열·NaN·범위 오류·usage 7건 통과 | cli-smoke.log |
| Negative controls | 기대 오류 6개 모두 탐지, 원본 복구 후 Release 테스트 실제 재실행 통과 | negative/*.log, negative/results.json, negative-controls.log |
| 새 checkout | 로컬 Git object에서 새 clone, submodule checkout, LFS hydration, 빌드·테스트·CLI 성공 | clean-checkout.log |
| 호스트 재현성 | 별도 output base 2곳의 Release ELF SHA-256 일치 | reproducibility.log |
| 소스 아카이브 | 2회 생성 byte 일치, 고정 Git revision과 내용 일치, license MD5 일치 | source-archive.log |
| 호스트 패키지 | tar.gz 생성, 압축 해제 후 버전·commit·self-test 실행 성공 | package.log, installed-package.log |
| Checksum | manifest, SPDX, tar.gz 모두 SHA256SUMS 검증 통과 | package.log |
| SPDX | 바이너리 범위 SPDX 2.3 공식 JSON schema 검증 통과 | installed-package.log |
| 구성 문법 | Python AST, shell syntax, workflow YAML 3개 parse 통과 | static-validation.log |

clang-tidy의 시스템 헤더 경고는 도구가 비사용자 코드로 분류하여 표시하지 않았고, 프로젝트 소스 진단 오류는 없었습니다.
GoogleMock 종료 시 160 bytes / 2 blocks가 still reachable로 남습니다. 누수로 분류되는 definite/indirect/possible는 0이며,
CLI는 종료 시 잔여 heap이 0입니다. 이 동작을 suppression으로 숨기지 않았습니다.

호스트 Release ELF SHA-256:

`8087cf8a67342f199bcbf7ba63ee4812b87ca4569c4e82045ad439ad394ac6b3`

이 결과는 같은 환경에서 실행한 호스트 바이너리 재현성입니다. 다른 OS/컴파일러 환경 또는 전체 Yocto 이미지 재현성을 입증하지 않습니다.
새 checkout 검증의 전송 경로는 로컬 Git/LFS object이며, GitHub 인증·LFS 서버 다운로드 성공의 증거는 아닙니다.

## 의도적 실패 탐지

| 삽입한 결함 | 기대 exit | 실제 exit | 판정 |
|---|---:|---:|---|
| 배터리 경계값 `<= 10`을 `< 10`으로 변경 | 3 | 3 | GTest 실패 탐지 |
| 형식에 맞지 않는 C++ 코드 추가 | 123 | 123 | clang-format 실패 탐지 |
| null pointer 역참조 | 1 | 1 | clang-tidy 실패 탐지 |
| 64바이트 malloc 누수 | 99 | 99 | Valgrind 실패 탐지 |
| LFS payload를 pointer 텍스트로 대체 | 1 | 1 | 입력 검증 실패 탐지 |
| submodule worktree 누락 | 1 | 1 | 입력 검증 실패 탐지 |

실제 비정상 exit와 예상 진단 문자열을 함께 검사했습니다. 실패 로그는 로컬 검사 기록이며 실패 PR로 표현하지 않습니다.

## 구현했지만 실행 검증이 남은 항목

| 구성 | 현재 상태 | 완료에 필요한 증거 |
|---|---|---|
| custom Yocto layer 및 source recipe | 작성, 소스/라이선스 checksum 확인 | BitBake parse·compile·package QA 통과 |
| minimal ARM64 image recipe | 작성 | image 생성, package manifest |
| QEMU OEQA test | 작성, Python 문법 확인 | boot/SSH/runtime 테스트 성공 로그 |
| image SPDX | create-spdx 설정 | 실제 생성 파일의 내용 검증 |
| GitHub Actions workflows | 작성, YAML 문법 확인 | 실제 원격 run 및 통과 PR |
| Release candidate workflow | 작성 | self-hosted runner에서 전 단계 성공 |
| GitHub Release 및 immutable policy | 미구현·미설정 | 저장소 생성, 게시 경로 구현, 정책 및 릴리스 검증 |

현재 호스트는 root 사용자이고 여유 공간이 약 29GB입니다.
`tools/yocto-build.sh`를 실제 실행하면 non-root 사전 검사에서 exit 2로 중단됩니다.
[yocto-preflight.log](evidence/yocto-preflight.log)는 이 차단의 기록이며 BitBake 실행 기록이 아닙니다.
non-root 전용 runner와 100GiB 이상 여유 공간을 준비한 뒤 [Yocto 가이드](yocto-runbook.md)로 이어서 검증해야 합니다.

## 패키지 사용

전달 ZIP의 `out/release/`에는 검증한 x86_64 호스트 CLI 패키지와 manifest, SPDX, SHA256SUMS가 있습니다.
이 패키지는 ARM64 이미지가 아니며, SPDX는 애플리케이션 바이너리 범위입니다.

```bash
cd out/release
sha256sum -c SHA256SUMS
tar -xzf vehicle-status-0.1.0-linux-x86_64.tar.gz
./bin/vehicle-status-service --version
./bin/vehicle-status-service --self-test
```

이력서에 지금 사용할 수 있는 검증 범위의 예:

> Built and locally validated a Bazel-based C++ library and CLI with GTest/GMock,
> clang-format, clang-tidy, and Valgrind gates; verified six negative controls,
> fresh-checkout builds, repeatable host executables, and checksum-validated packaging.

Yocto/QEMU 완료 문장은 실제 이미지 생성과 부팅 검증 후에 추가합니다.
