# automotive-build-release-infra-lab · 릴리스 파이프라인 실검증

2026-11-15 KST. 기존 `automotive-build-release-lab-validated.zip`을 복원해 이어서 작업했다.
내부 폴더명과 기존 Bazel/Yocto 이름은 호환성을 위해 유지한다.

**결과: 네이티브 호스트 릴리스 리허설 PASS. ARM64 최종 릴리스 BLOCKED.**

## 설계와 현재 실행 범위

| 단계 | 입력 → 출력 | 차단 조건 | 이번 실행 |
|---|---|---|---|
| 소스 기준점 | VERSION·Git SHA → 빌드 메타데이터 | 추적된 앱/테스트 소스의 미커밋 변경 | 통과 |
| 호스트 검증 | C++ → Debug/Release GTest/GMock | 컴파일 오류, 테스트 실패·disabled·JUnit 오류 | g++ 직접 빌드로 통과 |
| 후보 패키징 | Release ELF·LICENSE → tar.gz·manifest·SHA256SUMS | 바이너리/버전/커밋 불일치 | 통과 |
| 후보 검증 | 후보 파일 → 정확한 파일 목록·SHA256 검증 | 누락·추가·변조·위험 경로·중복·내부 바이너리 불일치 | 통과 |
| 설치 리허설 | 검증 후보 → 새 임시 디렉터리 CLI 실행 | 종료 코드/출력/버전/커밋 불일치 | 8개 시나리오 통과 |
| 재현성 | 다른 절대 경로에서 서비스 재빌드·패키징 | 두 SHA256SUMS 불일치 | 같은 도구 체인에서 byte 일치 |
| ARM64 통합 | 동일 소스 → BitBake 이미지·SPDX·QEMU OEQA | 이미지·로그·커밋 결속 증거 부족 | 미실행, 게이트 차단 |
| 원격 후보/게시 | 신뢰된 CI 결과 → 승인된 릴리스 | 신뢰된 생산자, 서명, 불변 게시 정책 부재 | 미실행·게시 비활성 |

기존 PR용 Bazel/format/tidy/Valgrind workflow와 Yocto 전용 runner workflow는 보존했다.
이번 환경에는 Bazel, LLVM 분석 도구, Valgrind, BitBake, QEMU가 설치돼 있지 않다.
디스크 여유도 기존 Yocto 스크립트가 요구하는 100 GiB보다 작다.
따라서 이번 결과는 g++ 직접 컴파일로 수행한 호스트 릴리스 리허설이다.
이전 `docs/validation-report.md`는 10월 28일 기록이며 이번 실행 결과와 구분한다.

## 실제 실행 증거

- 구현: `tools/release-rehearsal.py`.
- 검증 기준 커밋: `68b550589ad3fbfaa27d03e28ab354a71eae27cd`.
- 컴파일러: Debian GCC 14.2.0, 실행 아키텍처 x86_64.
- 테스트: 기존 GTest/GMock 13 cases × Debug/Release, 총 26 executions, 실패 0.
- CLI: version, self-test, MOVING, PARKED, LOW_BATTERY, NaN, 속도 초과, 배터리 초과, 문자열 오류를 검사했다. version 검사는 별도이며 기능 시나리오는 8개다.
- 재현성: 같은 컴파일러에서 두 경로의 Release ELF·결정적 tar.gz·manifest 해시 일치. 다른 OS나 전체 Yocto 이미지 재현성은 검증하지 않았다.
- 결과 원본: `out/rehearsal/summary.json`, `execution.log`, `debug.xml`, `release.xml`.
- 산출물: `out/rehearsal/candidate/`의 tar.gz, manifest.json, SHA256SUMS.
- 바이너리 SHA256: `b09965ec4b472cc349ede796f7a6ea161cfdaa37701ea93125ed7caff17adcbb`.

## 실패 시현

| 의도적으로 넣은 오류 | 실제 관찰 |
|---|---|
| 태그와 VERSION 불일치 | tag/version mismatch |
| 잘못된 SemVer 태그 | invalid stable SemVer tag |
| 압축 파일 뒤에 변조 데이터 추가 | checksum mismatch |
| 필수 압축 파일 삭제 | missing or extra candidate asset |
| 불필요 파일 추가 | missing or extra candidate asset |
| checksum 경로에 `../` 사용 | invalid checksum inventory |
| checksum 파일에 같은 파일 중복 | invalid checksum inventory |
| manifest의 내부 binary hash 변경 후 외부 checksum 재계산 | binary/manifest mismatch |
| ARM64 증거 없이 최종 게이트 진입 | ARM64 evidence missing |

8종 후보 오류와 ARM64 증거 누락을 모두 예상 진단까지 확인했다.
부정 테스트를 잡은 PASS는 릴리스 승인 PASS와 의미가 다르다.

## 재현 명령과 시연 순서

ZIP을 풀고 내부 `automotive-build-release-lab`에서 실행한다. Python 3, Git, g++, pthread 사용이 가능한 Linux가 필요하다.
GoogleTest 소스와 로컬 Git 이력을 포함하므로 호스트 리허설 자체는 외부 다운로드 없이 동작한다.

```bash
python3 tools/release-rehearsal.py
cat out/rehearsal/summary.json
cd out/rehearsal/candidate
sha256sum -c SHA256SUMS
```

명령의 exit 0은 **호스트 리허설과 예상 차단 동작이 통과했다**는 뜻이다.
`summary.json`의 `final_release: BLOCKED`를 함께 보여줘야 한다.
데모에서는 정상 후보 실행 → 패키지 동일성 → 8종 오류 차단 → ARM64 최종 차단 순서로 설명한다.
실행 로그는 명령과 stdout/stderr 및 종료 코드를 보존한다. 임시 빌드 디렉터리는 종료 시 정리된다.

추가한 `.github/workflows/release-rehearsal.yml`은 수동 실행용 **구성 파일**이며 원격 실행하지 않았다.
이 파일과 본 보고서는 검증 커밋 후 추가된 인계 문서/설정이다. ZIP에 포함한 로컬 작업 트리는 공개 원격 저장소가 아니다.

## 완료하지 않은 부분

요청한 이름과 이전 이름 모두 `vonbraunpark` 계정의 저장소 조회에서 404를 받았다. 저장소 부재와 접근 권한 부재는 구분할 수 없다.
이번에는 원격 저장소 생성·push·태그 생성·GitHub Release 게시를 수행하지 않았다.
`arm64_gate`는 증거 파일이 생겨도 자동 승인하지 않으며, 신뢰된 CI 생산자와 이미지 digest에 결속된 런타임 증거를 연결하기 전까지 게시를 계속 차단한다.
이는 호스트 데모에서 검증되지 않은 ARM64 결과가 최종 승인으로 승격되지 않도록 한 명시적 제한이다.
SHA256 검증은 우발적/부분적 변조 탐지이며 서명이나 신뢰된 배포 채널을 대신하지 않는다.
앱 단위 후보에는 새 SBOM을 생성하지 않았다. 기존 SBOM/Yocto create-spdx 구성의 존재를 이번 이미지 SBOM 생성 성공으로 표현하지 않는다.

다음 실행 환경은 최소 100 GiB 여유 공간을 갖춘 non-root 전용 Linux runner다.
그곳에서 기존 `tools/ci.sh` → `tools/yocto-build.sh`를 실행하고, 커밋·이미지 SHA256·QEMU 검사·SPDX를 한 후보 manifest에 결속해야 한다.
그 뒤 원격 candidate workflow 성공과 승인/불변 게시 정책을 검증해야 전체 ARM64 릴리스 완료로 표시할 수 있다.

이력서에 사용할 수 있는 현재 표현:
“자동차 임베디드 C++ CLI의 호스트 릴리스 리허설을 구현하고, Debug/Release 테스트 26회·패키지 실행·동일 도구 체인 재현성·8종 후보 오류 차단을 검증했습니다. Yocto/ARM64·원격 게시는 진행 중입니다.”
