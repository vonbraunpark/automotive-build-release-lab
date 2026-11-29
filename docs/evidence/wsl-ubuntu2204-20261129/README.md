# WSL Ubuntu 22.04 Runner 실제 검증 — 2026-11-29

## 실행 구성
- 제어 노드: WSL Ubuntu 24.04, Python 3.12.3, ansible-core 2.19.3
- 대상 노드: 별도 WSL Ubuntu 22.04.5 LTS, x86_64
- SSH 키 인증으로 연결하고 대상 Python 3.10.12에서 모듈 실행
- 검증 Commit: 7a1d717cc44bfc76d69e08e0103015613d490dd0
- 대상 GCC 11.4.0, CMake 3.22.1, Bazel 7.4.1, ccache 4.5.1

## 실제 검증 결과
- Ansible 연결: ping=pong
- Runner 최초 구성: changed=5, failed=0
- 동일 구성 재실행: changed=0, failed=0
- C++ 릴리스 리허설: HOST REHEARSAL PASS, 종료 코드 0
- 산출물 목록 및 SHA256 검증: PASS
- 별도 디렉터리에 설치한 CLI: 8개 시나리오 PASS
- 동일 Toolchain의 두 경로 빌드: 바이너리 및 패키지 재현성 PASS
- 오류 입력 8종: 모두 정상 차단
- ccache: cache_hits_delta=1, PASS
- 설정 변경 후 정상 설정 복구: changed=1, 변경 전 파일과 diff 일치
- 복구 후 재실행: changed=0, failed=0
- 대상 out 파일 8개와 제어 노드 보관 복사본의 SHA256 일치

## 실패와 수정
최초 빌드 호출에서 project_dir 변수를 전달해 대상 경로를 찾지 못했다.
Playbook이 사용하는 runner_project_dir로 수정한 뒤 검증이 통과했다.
실패 로그는 ansible-build-path-error.log로 보존한다.
이 경로 오류는 실제 C++ 빌드 시작 전에 발생했다.

## 증거와 범위
원본 로그 8개, 검증 Commit, 변경 전후 설정, 대상 환경 정보,
산출물 체크섬 목록과 해당 증거 파일들의 체크섬을 포함한다.
확인 명령: sha256sum -c demo-evidence-final.sha256

빌드 산출물 원본과 out-after 복사본은 로컬에 별도로 보관한다.
target-out.sha256 검증은 out-after 폴더에서 실행한다.
이번 Git 기록에는 산출물 바이너리를 포함하지 않는다.

이번 검증은 OS별로 별도 빌드한 호스트 릴리스 리허설이다.
동일 바이너리의 Ubuntu 버전 간 호환성을 입증한 것은 아니다.
최종 ARM64 릴리스는 필수 증거 누락으로 차단 상태를 유지했다.
Ubuntu 20.04는 이번 PC에서 아직 재시현하지 않았다.
