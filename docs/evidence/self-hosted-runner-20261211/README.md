# 마일스톤 6 — self-hosted Runner 원격 실행 검증

## 검증 대상

- 실행 완료일: 2026-12-11, 한국 시간
- Runner: wsl-ubuntu2404-yocto
- 환경: WSL Ubuntu 24.04, Linux x64, non-root 사용자
- Runner 버전: 2.338.2
- 검증 소스: c7912baca94f5cc65ba1c6be78fa23655faa0a08
- Poky: 5.0.13
- Poky 커밋: f16cffd030d21d12dd57bb95cfc310bda41f8a1f
- 대상: qemuarm64 / aarch64
- GitHub Actions 실행: #14
- 실행 주소: https://github.com/vonbraunpark/automotive-build-release-lab/actions/runs/48577936442

## 실행 결과

- GitHub Actions에서 self-hosted Runner 작업 수신·실행 성공
- Yocto 패키지·이미지 빌드 스크립트 종료 코드 0
- QEMU ping·SSH·애플리케이션 시험 3개 통과
- successes=3, skipped=0, failures=0, errors=0
- validated-commit과 검증 소스 커밋 일치
- 증거를 tar.gz로 묶어 GitHub Actions Artifact 업로드 성공
- 로컬 원본 압축 파일의 SHA256 검사 통과
- 로컬 원본 압축 파일의 구조 검사 통과

## 실패와 복구

최초 원격 실행은 do_package에서 Pseudo의 디렉터리 추적 관련
오류와 tar 복사 실패로 중단됐다. 라이브러리 파일은 존재했다.

기존 성공 환경과 CI의 tar 경로가 달랐다.
기존 Poky buildtools 환경을 workflow에 적용하고 CI hosttools를
백업 이동한 뒤 후속 실행에서 패키징과 빌드·시험이 통과했다.
단일 내부 원인까지 확정한 것으로 표현하지 않는다.

이후 SPDX 경로의 콜론 때문에 Artifact 업로드가 실패했다.
파일명을 변경하지 않고 결과를 tar.gz로 묶어 업로드해 해결했다.

## 운영 조건

- CI 빌드 경로와 기존 검증용 빌드 경로를 분리했다.
- 기존 다운로드·sstate 캐시를 공유했다.
- QEMU는 nographic 설정으로 실행했다.
- WSL 재시작 후 TAP 장치를 확인하고 필요하면 다시 준비한다.
- Runner는 run.sh로 수동 시작하고 작업 종료 후 Ctrl+C로 종료한다.
- workflow는 해당 호스트의 buildtools·캐시 절대 경로에 의존한다.

## 증거 확인

이 폴더의 선별 증거:
sha256sum -c evidence.sha256

artifact-archive.sha256은 별도 보관된 원본 tar.gz의 체크섬이다.
이 폴더에는 대용량 이미지와 원본 tar.gz를 포함하지 않는다.
다운로드한 Artifact의 내용·체크섬 대조는 아직 별도 검증하지 않았다.

## 범위와 제한

- 기존 캐시를 재사용한 원격 빌드·QEMU 시험 결과다.
- 완전 신규 빌드나 전체 이미지의 바이트 단위 재현성 검증이 아니다.
- 상시 서비스 운영과 재부팅 후 자동 복구는 미검증이다.
- Terraform·승인 자동화·통합 릴리스 리허설 완료를 의미하지 않는다.
- 실제 차량·ECU·보드 시험은 포함하지 않는다.
- 이 보고서 추가 커밋 자체를 빌드한 결과로 표현하지 않는다.
