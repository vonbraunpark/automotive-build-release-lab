# WSL Ubuntu 24.04 Runner 실제 검증 — 2026-11-29

## 실행 환경
- Windows PowerShell 5.1에서 WSL2 Ubuntu 24.04로 진입
- 빌드와 Ansible 실행은 Ubuntu에서 수행
- Python 3.12.3, GCC 13.3.0, ansible-core 2.19.3
- 검증 대상 Commit: validated-commit.txt 참조

## 실제 검증 결과
- Runner 최초 구성: changed=5, failed=0
- 동일 구성 재실행: changed=0, failed=0
- C++ 릴리스 리허설: HOST REHEARSAL PASS, 종료 코드 0
- 산출물 목록 및 SHA256 검증: PASS
- 별도 디렉터리에 설치한 CLI: 8개 시나리오 PASS
- 동일 Toolchain의 두 경로 빌드: 바이너리 및 패키지 재현성 PASS
- 오류 입력 8종: 모두 정상 차단
- ccache: cache_hits_delta=1, PASS
- 의도적인 ccache 설정 변경: changed=1
- 정상 설정 복구: changed=1, 변경 전 설정과 diff 일치
- 복구 후 재실행: changed=0, failed=0

## 환경 문제 해결
기본 Ubuntu 저장소 접속이 Windows와 WSL에서 시간 초과됐다.
기존 APT 설정을 백업하고 HTTPS 카카오 미러로 변경한 뒤
패키지 목록 갱신에 성공했다. Signed-By 설정은 유지했다.

## 검증 범위와 제한
이번 실행은 WSL Ubuntu 24.04 호스트 검증이다.
Ubuntu 20.04 및 22.04는 이번 시현에서 재실행하지 않았다.
최종 ARM64 릴리스는 필수 증거 누락으로 차단 상태를 유지했다.
기존 Yocto C1 결과와 이번 호스트 검증은 별도로 관리한다.

## 증거
로그 6개, 검증 대상 Commit, 변경 전 ccache 설정을 포함한다.
체크섬 확인: sha256sum -c demo-evidence-final.sha256
기존 및 신규 out 산출물과 Python 가상환경은 이 폴더에 포함하지 않는다.
