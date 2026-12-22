# Milestone 10: 재현 및 증거 문서화

## 목적과 검증 범위

이 문서는 마일스톤 9 통합 릴리스 리허설의 실행 환경, 재현 절차, 결과와 한계를 기록한다.

실행 진입점은 다음과 같다.

- 로컬 리허설: `python3 tools/release-rehearsal.py`
- 로컬 리허설 워크플로 정의: `.github/workflows/release-rehearsal.yml`
- 로컬 호스트 리허설과 별도 Yocto 릴리스 워크플로를 구분한다.

리허설 도구 설명: `Offline native-host release rehearsal. Does not certify Bazel or ARM64.`

## 사전 조건

- 프로젝트 저장소와 필요한 호스트 도구가 준비되어 있어야 한다.
- 저장소 기준 커밋과 `out/yocto/validated-commit`의 값을 확인한다.
- 기존 Yocto 증거 파일을 수정하거나 덮어쓰지 않는다.
- 이 절차는 기록된 기존 결과를 확인한다. 신규 Yocto 빌드는 수행하지 않는다.

## 확인된 실행 환경

- OS: Ubuntu 24.04 WSL
- 프로젝트 위치: `~/build-release-infra-restore/work/project/automotive-build-release-lab-c1-yocto`
- 리허설 기준 커밋: `a879281…`
- 기존 Yocto 검증 커밋: `a29ead4…`
- 리허설 명령: `python3 tools/release-rehearsal.py`

전체 도구 버전과 모든 환경 변수 값은 확인된 근거가 없어 기재하지 않는다.

## 실행 순서

### 1. 저장소와 기준 커밋 확인

```bash
cd "$HOME/build-release-infra-restore/work/project/automotive-build-release-lab-c1-yocto"
git status --short --branch
git rev-parse HEAD
git log -1 --format='%H%n%s'
```

### 2. 리허설 인터페이스 확인

```bash
python3 tools/release-rehearsal.py --help
```

이 도구는 오프라인 네이티브 호스트 리허설이며 Bazel 또는 ARM64 인증을 수행하지 않는다.

### 3. 로컬 리허설 실행

```bash
python3 tools/release-rehearsal.py
```

### 4. 결과와 연결 증거 확인

```bash
cat out/rehearsal/summary.json
cat out/yocto/validated-commit
```

주요 호스트 리허설 증거:

- `out/rehearsal/summary.json`
- `out/rehearsal/execution.log`
- `out/rehearsal/debug.xml`
- `out/rehearsal/release.xml`
- `out/rehearsal/approval/approval.json`
- `out/rehearsal/approval/baseline.json`
- `out/rehearsal/candidate/SHA256SUMS`
- `out/rehearsal/candidate/manifest.json`
- `out/rehearsal/candidate/vehicle-status-0.1.0-linux-x86_64.tar.gz`

## 확인된 결과

| 항목 | 결과 | 해석 |
|---|---|---|
| `host_rehearsal` | `PASS` | 13개 검사 중 13개 통과 |
| `final_release` | `BLOCKED` | ARM64 증거 게이트에서 최종 릴리스 차단 |
| 차단 원인 | 예상된 기준 커밋 불일치 | `out/yocto/validated-commit`의 `a29ead4…`와 리허설 기준 커밋 `a879281…`이 다름 |

`BLOCKED`는 호스트 리허설 실패를 뜻하지 않는다. 기존 Yocto 증거가 현재 리허설 기준 커밋에 대응하지 않아 최종 ARM64 릴리스 승인을 내릴 수 없다는 뜻이다. 기존 Yocto 증거를 새 기준 커밋에 맞는 것처럼 수정하거나 덮어쓰지 않는다.

## 미실행 및 한계

이번 리허설에는 다음 작업이 포함되지 않았다.

- Bazel 빌드 또는 Bazel 테스트
- 원격 CI 실행
- 신규 Yocto 빌드
- 실기기 ARM64 검증
- ARM64 기준 커밋 불일치를 해소하는 재빌드 및 최종 승인

따라서 이 결과만으로 Bazel, 원격 CI, 신규 Yocto 산출물 또는 실기기 동작을 검증했다고 표현하지 않는다. `final_release`는 `BLOCKED` 상태로 기록한다.
