# Build & Release 검증 증거 인덱스

## 기준 커밋과 PR

| 항목 | 확인된 값 |
|---|---|
| 마일스톤 10 작업 브랜치 기준 | `docs/milestone-10` |
| 마일스톤 10 브랜치 생성 기준 커밋 | `4cea295` (`origin/main`) |
| PR #12 병합 커밋 | `c7fe074592d5fd6f14dc5422fa874699c089b5e8` |
| 리허설 기준 커밋 | `a879281…` |
| 기존 Yocto 검증 커밋 | `a29ead4…` |

`4cea295`는 마일스톤 10 작업 브랜치의 기준이고, `c7fe074…`는 PR #12의 병합 커밋이다. 리허설 증거가 생성된 기준 커밋은 `a879281…`이다. 서로 다른 역할의 커밋을 혼동하지 않는다.

## 마일스톤별 증거 경로와 상태

| 마일스톤 / 영역 | 증거 경로 | 상태 | 범위와 한계 |
|---|---|---|---|
| Ansible 및 Runner 검증 | `docs/ansible-runner-validation-20261115.md` | 문서화된 검증 | 문서에 기록된 결과 범위만 근거로 사용 |
| Ubuntu 구성 매트릭스 | `docs/ubuntu-matrix-validation-20261115.md` | 문서화된 검증 | 기록된 실행 환경과 결과에 한정 |
| 프로젝트 검증 요약 | `docs/validation-report.md` | 참조 문서 | 개별 로그의 대체 근거로 취급하지 않음 |
| 아키텍처 | `docs/architecture.md` | 설계 문서 | 설계 설명 자체는 실행 검증 증거가 아님 |
| Yocto C1 | `docs/yocto-c1-validation-20261128.md` | 기존 검증 문서 | 실제 로그 및 산출물과 함께 범위를 판단 |
| Yocto 실행 절차 | `docs/yocto-runbook.md` | 절차 문서 | 절차 문서는 신규 빌드 성공을 증명하지 않음 |
| 기존 Yocto 산출물 | `out/yocto.SHA256SUMS`, `out/yocto/validated-commit`, `out/yocto/image-build.log`, `out/yocto/package-build.log`, `out/yocto/testimage.log` | 기존 증거 보존 | `validated-commit`은 `a29ead4…`; 리허설 기준 `a879281…`과 불일치 |
| 기존 Yocto 배포 파일 | `out/yocto/deploy/Image`, `out/yocto/deploy/Image-qemuarm64.bin`, `out/yocto/deploy/automotive-lab-image-qemuarm64.rootfs.*`, `out/yocto/deploy/modules-qemuarm64.tgz` | 파일 존재 확인 | 이번 리허설에서 신규 생성하거나 실기기 검증하지 않음 |
| 호스트 릴리스 리허설 | `out/rehearsal/summary.json`, `out/rehearsal/execution.log` | `host_rehearsal: PASS` | 13/13 검사 통과 |
| 호스트 진단 및 릴리스 결과 | `out/rehearsal/debug.xml`, `out/rehearsal/release.xml` | 리허설 증거 | 호스트 리허설 범위 |
| 기준선과 승인 | `out/rehearsal/approval/baseline.json`, `out/rehearsal/approval/approval.json` | 리허설 증거 | ARM64 최종 릴리스 차단을 해소하지 않음 |
| 후보 패키지 및 체크섬 | `out/rehearsal/candidate/manifest.json`, `out/rehearsal/candidate/SHA256SUMS`, `out/rehearsal/candidate/vehicle-status-0.1.0-linux-x86_64.tar.gz` | 리허설 산출물 | 호스트 후보 패키지이며 ARM64 실기기 검증을 의미하지 않음 |
| Milestone 10 재현 절차 | `docs/milestone-10-reproduction.md` | 문서 산출물 | 확인된 명령과 결과, 미실행 항목 기록 |
| 증거 인덱스 | `docs/evidence-index.md` | 문서 산출물 | 증거 위치와 상태·한계 연결 |

## 리허설 인터페이스 및 도구

| 구분 | 경로 | 역할 / 확인된 한계 |
|---|---|---|
| 로컬 리허설 | `tools/release-rehearsal.py` | 오프라인 네이티브 호스트 리허설. Bazel 또는 ARM64 인증을 수행하지 않음 |
| 로컬 리허설 워크플로 | `.github/workflows/release-rehearsal.yml` | 로컬 리허설 인터페이스와 연결된 워크플로 정의. 별도 Yocto 릴리스 워크플로와 구분 |
| 호스트 CI 및 검사 도구 | `tools/ci.sh`, `tools/check-format.sh`, `tools/check-inputs.py`, `tools/smoke-host.py` | 도구 경로 목록. 이번 리허설에서 각 도구를 별도로 실행했다는 뜻은 아님 |
| 패키지·릴리스 도구 | `tools/package-host.py`, `tools/checksum-candidate.py`, `tools/release-baseline.py` | 호스트 패키징 및 후보 증거 관련 도구 경로 |
| 저장소·재현 도구 | `tools/clean-checkout.sh`, `tools/reproducibility.sh`, `tools/workspace-status.sh` | 도구 경로 목록. 이번 실행 여부를 추가로 주장하지 않음 |
| 분석·검증 도구 | `tools/run-clang-tidy.sh`, `tools/run-valgrind.sh`, `tools/negative-controls.py`, `tools/verify-ccache.py` | 도구 경로 목록. 이번 리허설 결과에 포함됐다고 간주하지 않음 |
| Yocto 도구 | `tools/stage-yocto-source.py`, `tools/yocto-build.sh` | Yocto 관련 도구 경로. 이번 리허설에서 신규 Yocto 빌드를 수행하지 않음 |

## 최종 상태와 한계

| 검증 항목 | 상태 | 근거 및 한계 |
|---|---|---|
| 호스트 통합 리허설 | `PASS` | `out/rehearsal/summary.json`; 13/13 검사 통과 |
| 최종 릴리스 게이트 | `BLOCKED` | `out/yocto/validated-commit`의 `a29ead4…`와 리허설 기준 커밋 `a879281…` 불일치 |
| 기존 Yocto 증거 보존 | 유지 | 증거를 리허설 기준에 맞춰 수정하거나 덮어쓰지 않음 |
| Bazel 빌드 | 미실행 | 이번 리허설 범위 밖 |
| 원격 CI | 미실행 | 로컬 실행 결과로 원격 CI 성공을 주장하지 않음 |
| 신규 Yocto 빌드 | 미실행 | 기존 Yocto 로그·산출물과 구분 |
| 실기기 ARM64 검증 | 미실행 | `final_release` 차단 상태 |
