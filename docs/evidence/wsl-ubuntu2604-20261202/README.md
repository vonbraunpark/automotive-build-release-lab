# WSL Ubuntu 26.04 Runner 신규 검증 — 2026-12-02

## 목적과 실행 환경
새 OS 환경에서 Build Runner 구성과 릴리스 리허설의 확장성을 확인했다.
- 제어 노드: WSL Ubuntu 24.04, Python 3.12.3, ansible-core 2.19.3
- 대상 노드: WSL Ubuntu 26.04.1 LTS, x86_64, Python 3.14.4
- GCC 15.2.0, CMake 4.2.3, Bazel 7.4.1, ccache 4.12.3
- 빌드 소스 Commit: 26c7021d106d91c03d7fa35540cf279ec4b0b413
- 제어 노드의 미커밋 Runner 변경: runner-support.patch 참조

## 실제 검증 결과
- SSH 키 인증 및 Ansible ping: PASS
- 실험용 옵션을 명시한 Runner 최초 구성: changed=5, failed=0
- 동일 구성 재실행: changed=0, failed=0
- 실제 C++ 릴리스 리허설: HOST REHEARSAL PASS, 종료 코드 0
- 산출물 목록 및 SHA256: PASS
- 별도 디렉터리에 설치한 CLI: 8개 시나리오 PASS
- 동일 Toolchain의 두 경로 빌드: 바이너리·패키지 재현성 PASS
- 오류 입력 8종: 모두 정상 차단
- ccache: cache_hits_delta=1, PASS
- 의도적인 설정 변경: changed=1
- 정상 설정 복구: changed=1, 변경 전 파일과 diff 일치
- 복구 후 재실행: changed=0, failed=0
- 대상 산출물 파일 8개와 보관 복사본의 SHA256 일치

## 호환 문제와 적용 조건
기본 sudo-rs 0.2.13 사용 시 Ansible 권한 상승 프롬프트 대기가
시간 초과됐다. 원격 대화형 sudo 인증은 성공했다.
Ansible에 ansible_become_exe=/usr/bin/sudo.ws를 지정한 뒤
권한 상승 검사와 Runner 구성·복구가 성공했다.
sudo.ws 버전은 1.9.17p2이며 시스템 기본 sudo는 변경하지 않았다.

26.04는 runner_allow_experimental_ubuntu=true를 명시해야 허용한다.
기존 22.04·24.04 기본 허용과 20.04의 legacy 옵션은 유지한다.
선택적 LLVM 18 품질 도구는 이번에 설치·검증하지 않았다.

## 미해결 사항과 범위
user@1000.service가 Device or resource busy로 실패한 기록이 있다.
이 오류는 해결 완료로 처리하지 않는다.
SSH 원격 명령과 이번 Ansible 구성·빌드 작업은 성공했다.

최종 ARM64 릴리스는 필수 증거 누락으로 차단 상태를 유지했다.
동일 바이너리의 Ubuntu 버전 간 호환성을 검증한 것은 아니다.
Bazel은 버전 실행을 확인했으며 실제 C++ 빌드는 호스트 리허설 경로다.
CMake 버전 수집은 CMake 기반 빌드 검증을 의미하지 않는다.

## 증거 보관
원본 로그 9개와 Commit·Runner 패치·설정·환경·산출물 체크섬을 보관한다.
이 폴더에서 실행: sha256sum -c demo-evidence-final.sha256
바이너리와 out-after 복사본은 로컬에 별도로 보관한다.
target-out.sha256은 해당 out-after 폴더에서 검증한다.
