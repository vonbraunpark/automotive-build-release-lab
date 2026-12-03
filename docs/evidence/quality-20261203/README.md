# 정적·동적 품질 검사 증거 확인 — 2026-12-03

## 증거 출처

- GitHub Actions: host-quality
- 실행 번호: 46928146140
- 실행 방식: workflow_dispatch
- 검증 커밋: dc9de09e2bbf7a695b78fb3c6b80a69493a2fba0
- 실행 환경: GitHub 제공 Ubuntu 24.04
- 전체 작업과 검사 단계: success
- 실행 주소:
  https://github.com/vonbraunpark/automotive-build-release-lab/actions/runs/46928146140

이번 작업은 기존 CI 실행의 로그와 산출물을 내려받아 확인한 것이다.
로컬 WSL에서 품질 검사를 새로 실행한 결과로 기록하지 않는다.

## 정상 코드 검사

- clang-format: lib·service·tests의 C++ 소스와 헤더 검사 통과
- clang-tidy: lib/vehicle_status.cpp와 service/main.cpp 검사 통과
- 정적 분석 경고는 오류로 처리하도록 설정
- 정상 정적 분석은 별도 진단 출력이 없으며, 실행 스크립트와
  오류 시 중단 설정 및 CI 단계 성공을 연결해 통과를 확인
- Valgrind: 테스트 실행 파일 2개와 서비스 실행 3가지 검사
- Valgrind 정상 실행 5회 모두 ERROR SUMMARY 0건
- Mock 테스트의 definitely/indirectly/possibly lost는 모두 0바이트

위 결과는 지정한 소스와 실행 경로에 대한 검사 결과이며,
모든 결함이나 모든 메모리 문제의 부재를 보장하지 않는다.

## 의도적인 결함 탐지

다음 6종 모두 예상 종료 코드와 진단 문구를 확인했다.

- 경계값 회귀: 테스트 실패 탐지
- 코드 형식 위반: 형식 검사 실패 탐지
- 널 포인터 역참조: clang-tidy 진단 및 오류 처리
- 메모리 누수: Valgrind가 64바이트 definitely lost 탐지
- Git LFS 미복원 파일: 입력 검사 실패 탐지
- 하위 모듈 누락: 입력 검사 실패 탐지

CI 로그에서 다음 결과를 확인했다.
Negative controls detected and original tests restored: 6 PASS

## 보관 범위

CI 실행 정보·작업별 결과·전체 로그와 산출물의 텍스트 자료를 보관한다.
결함 주입용 실행 파일 negative/leak은 Git에 포함하지 않는다.
다운로드 원본 전체와 원본 체크섬 목록은 로컬 기록 폴더에 보존한다.

fault.cpp는 검사 과정에서 덮어쓰는 임시 소스다.
보관된 최종 파일 하나가 모든 결함 검사의 소스를 나타내지는 않는다.
각 결함의 근거는 검사 스크립트·결과 JSON·해당 진단 로그로 확인한다.

이 폴더에서 보관 파일을 검사하는 명령:
sha256sum -c quality-evidence.sha256

이번 기록은 품질 검사 증거 확인이며 ARM64·Yocto/QEMU,
직접 관리하는 원격 Runner·Terraform 검증을 포함하지 않는다.
