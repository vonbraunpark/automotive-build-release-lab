# Ansible Ubuntu Build Runner · 실제 검증 결과

2026-11-15 KST · **구성·멱등성·설정 복구·실제 C++ 빌드 PASS**

검증 코드 커밋: `b3d6a856d7f203f6e7f6c9c0e9d03da0b25e7007`.
검증 후 추가한 변경은 본 보고서와 README 링크뿐이다.

## 수행한 작업

`infra/ansible/configure.yml`과 `build_runner` role을 추가했다.
Ubuntu 빌드 패키지 설치, 고정 SHA256의 Bazel 7.4.1 설치, ccache 정책과 빌드 환경 파일을 Ansible로 관리한다.
`build.yml`이 관리된 환경을 읽고 기존 C++ 릴리스 리허설과 실제 라이브러리의 ccache 검사를 실행한다.
`validate.py`는 적용·재적용·설정 오류 삽입·복구·빌드를 연결하고 실제 recap 수치와 산출물을 검사한다.

전용 경로: `/opt/automotive-build-runner`.
추가한 원격 수동 CI 파일은 `.github/workflows/ansible-runner.yml`이며 **원격 실행은 하지 않았다**.
GitHub/GitLab Runner agent 등록이나 상주 서비스 설치도 수행하지 않았다.

## 실행 환경

| 항목 | 실제 환경 |
|---|---|
| Ubuntu | 공식 Ubuntu Base 24.04.3 amd64 rootfs |
| rootfs SHA256 | `6bc2cde3930ad088b3bb46fa45279e96d25bc3810f209850ecbe4722711874f9` |
| 격리 방식 | unprivileged user namespace + chroot + private PID/proc mount |
| 커널 | 호스트 커널 공유, 독립 VM 아님 |
| 권한 | namespace 안 UID 0, 호스트 UID 1000으로 매핑 |
| Ansible | core 2.19.3, Python 3.12 |
| 컴파일러 | Ubuntu GCC 13.3.0 |
| Bazel | 7.4.1 다운로드 SHA256 및 실행 버전 확인 |
| ccache | 4.9.1, 1G 제한 및 압축 사용 |

일반 Ubuntu/WSL용 Playbook의 build task는 `become: false`다.
그러나 **이번 실행은 namespace 안 UID 0**이므로, 별도 일반 빌드 계정의 권한 분리·sudo 경로를 검증한 것으로 표현하지 않는다.
Ubuntu 전체 OS 부팅·systemd·VM/SSH Runner 운영을 검증한 결과도 아니다.
패키지 버전 원본: `out/ansible/tool-versions.txt`. 환경 설명: `environment.json`.

## 실제 결과

| 검사 | changed | failed | 판정 |
|---|---:|---:|---|
| 환경 보정 후 구성 수렴 확인 | 0 | 0 | PASS |
| 동일 구성 재실행 | 0 | 0 | PASS |
| 의도적인 ccache 설정 변경 | 1 | 0 | 오류 삽입 완료 |
| Ansible로 설정 복구 | 1 | 0 | 원래 파일 내용과 정확히 일치 |
| 복구 후 재실행 | 0 | 0 | PASS |
| 실제 C++ 빌드 Playbook | 1 | 0 | 산출물을 생성하므로 변경 1이 정상 |

처음 설치 시 Ansible은 패키지·디렉터리·Bazel·두 설정 파일을 변경했다(`changed=5`).
그 실행은 마지막 Bazel 버전 확인에서 `/proc` 부재로 실패했다.
private proc mount를 준비한 뒤 재실행해 모든 태스크가 수렴했고 위 표의 결과를 얻었다.
따라서 위 구성 수렴 확인을 “완전히 빈 머신 최초 실행이 변경 0”으로 해석하면 안 된다.

성공한 configure 단계의 `skipped=1`은 명시적으로 비활성화한 선택 품질 도구 설치 태스크다.
APT·템플릿 변경을 `changed_when: false`로 숨기지 않았다. 버전 조회만 읽기 전용으로 처리했다.

| 실제 빌드·검증 | 관찰 결과 |
|---|---|
| GTest/GMock | Debug 13개 + Release 13개, 총 26회 통과 |
| 패키지 실행 | 새 디렉터리에 바이너리 복원 후 기능 시나리오 8개 통과, 별도 버전·커밋 일치 확인 |
| 무결성 | manifest·tar.gz의 SHA256SUMS 검증 통과 |
| 재현성 | 같은 도구 체인, 다른 빌드 경로 두 곳의 바이너리·패키지 해시 일치 |
| 후보 오류 탐지 | 태그 불일치·잘못된 태그·변조·누락·추가·위험 경로·중복·내부 binary hash 불일치 8종 차단 |
| ccache | 실제 `vehicle_status.cpp` object 컴파일에서 cache miss 1회 후 direct hit 1회, object 해시 일치 |
| ARM64 최종 게이트 | 필요한 이미지·QEMU 증거가 없어 예상대로 BLOCKED |

전체 compile-and-link 명령 6회는 ccache가 캐시하지 않았다.
ccache hit는 별도의 동일 라이브러리 object 컴파일 두 번에서 확인한 결과이며 전체 빌드 속도 향상률은 측정하지 않았다.

## 실패와 수정 기록

1. `/dev/shm` 부재로 Ansible multiprocessing 실행 실패 → namespace용 디렉터리를 준비하고 재실행.
2. HTTPS 사전 검사에서 실행 환경 CA 부재로 인증서 검증 실패 → 호스트의 공개 CA 인증서를 격리 Ubuntu trust store에 추가. TLS 검증은 비활성화하지 않았음.
3. Ansible의 Bazel 버전 확인이 `/proc/self/exe` 부재로 exit 37 → private PID/proc namespace를 준비. role의 버전 확인을 생략하거나 성공으로 덮어쓰지 않았음.
4. Debian 대상에 `--check`로 사전 검사 → Ubuntu 대상 조건에서 예상대로 거부되고 패키지 변경 없음.

초기 단일 UID namespace에서 apt의 `_apt` UID 전환이 불가능해 **격리 rootfs 안에만** `APT::Sandbox::User "root"`를 bootstrap 설정했다.
일반 Ubuntu용 Ansible role은 이 설정을 추가하지 않는다. rootfs bootstrap은 일반 VM 운영 조건과 구분해야 한다.
패키지 다운로드가 길어 필요한 파일을 호스트에서 병렬 확보하고, Ubuntu apt 메타데이터 SHA256으로 84개 파일을 검증했다. 실제 패키지 설치는 Ansible apt 태스크가 수행했다.

원본 증거:
- `out/ansible/summary.json`: 성공한 단계의 recap과 호스트 빌드 요약.
- `out/ansible/01-configure.log`, `02-idempotency.log`, `03-inject-drift.log`, `03-repair-drift.log`, `04-after-repair.log`, `05-build.log`.
- `out/ansible/initial-missing-proc.log`, `bootstrap-missing-shm.log`, `debian-rejected.log`: 실제 초기 실패/예상 거부 기록.
- `out/ansible/ccache.json`, `tool-versions.txt`, `validation-session.log`.
- `out/rehearsal/debug.xml`, `release.xml`, `execution.log`, `summary.json`, `candidate/`.

## 재현

일반 Ubuntu 24.04 amd64/WSL2에서 `infra/ansible/README.md`의 bootstrap 이후 실행한다.
통합 harness는 암호 없이 sudo가 가능한 실습 계정 또는 root 환경을 전제로 한다.
sudo 암호가 필요한 계정에서는 README의 개별 Playbook 명령에 `--ask-become-pass`를 사용한다.

```bash
export PATH="/tmp/lab-ansible/bin:$PATH"
python3 infra/ansible/validate.py
```

이번 rootfs 실행에서 사용한 핵심 명령은 다음과 같다. ROOTFS는 준비한 공식 Ubuntu rootfs의 절대 경로다.

```bash
unshare -Urmpf --mount-proc="$ROOTFS/proc" \
  chroot "$ROOTFS" /bin/bash -c \
  'export PATH="/opt/ansible-venv/bin:$PATH"; cd /lab; python3 infra/ansible/validate.py --become-method su'
```

배포 ZIP에는 프로젝트 소스·로컬 Git 이력·Playbook·로그·산출물을 넣었다. Ubuntu rootfs와 설치된 도구 바이너리, namespace 전용 CA 인증서는 포함하지 않는다.

## 현재 완료 범위

**완료:** Ansible 기반 Ubuntu 빌드 환경 구성, 재실행 변경 0, 설정 복구, Ansible이 실행한 실제 호스트 C++ 빌드·테스트·패키징, ccache object hit 확인.

**미검증:** Bazel을 사용한 실제 빌드/테스트, clang-format/tidy·Valgrind의 이번 환경 실행, Yocto/ARM64·QEMU, 비특권 Runner 계정 분리, 원격 CI 실행, Runner agent 등록, 공개 릴리스.
네이티브 리허설의 `bazel_this_session: NOT_RUN`은 Bazel **빌드/테스트** 미실행을 뜻한다. 이번에는 Bazel 설치와 `--version` 실행을 별도로 통과했다.

이력서 표현:
“개인 프로젝트에서 Ansible로 Ubuntu C++ 빌드 환경을 구성하고, 재실행 변경 0·설정 복구·Debug/Release 테스트 26회·패키지 검증·ccache hit를 검증했습니다.”
상용 프로덕션 운영 경력으로 표현하지 않는다.
