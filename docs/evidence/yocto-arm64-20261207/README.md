# Yocto ARM64 이미지·QEMU 후속 검증 — 2026-12-07

## 실행 구성

- 호스트: WSL Ubuntu 24.04.5 LTS, x86_64
- Yocto/Poky: 5.0.13 Scarthgap, BitBake 2.8.1
- Poky 커밋: f16cffd030d21d12dd57bb95cfc310bda41f8a1f
- 대상: qemuarm64 / aarch64-poky-linux
- 애플리케이션 소스: f625da6578f7d358a39efbb8f3626c908b092daf
- 버전: 0.1.0
- 소스 묶음을 위 커밋으로 생성한 뒤 미커밋 상태에서 빌드했다.
- 실제 레이어 변경은 runner-source.patch에 보관했다.
- 검증은 12월 6일 시작해 12월 7일 완료했다.
- 로그 파일 시각은 호스트 표시 시각과 차이가 있어 원본 이름을 유지했다.

## 실행 결과

- 서비스 패키지: 841개 작업 성공, 822개는 재실행 불필요
- do_compile·패키징·패키지 QA·SPDX 생성 실행 성공
- 생성 바이너리: ELF 64비트 ARM aarch64
- 소스·빌드 헤더·설치 파일·이미지 내부 소스 커밋 일치
- 이미지: 3,944개 작업 성공, 3,933개는 재실행 불필요
- Manifest에 vehicle-status cortexa57 0.1.0-r0 포함
- QEMU: ping·SSH·서비스 검사 3개 통과
- successes=3, skipped=0, failures=0, errors=0
- 패키지·이미지·최종 QEMU 시험 종료 코드 모두 0

## 최초 실패와 복구

최초 QEMU 시험은 사용 가능한 TAP 장치가 없어 부팅 전에 실패했다.
기존 /etc/runqemu-nosudo 설정으로 자동 sudo 생성도 수행되지 않았다.

설치된 Poky의 runqemu-gen-tapdevs에 현재 사용자 GID와 장치 수 1을
전달해 TAP 장치를 준비한 뒤 동일 시험이 통과했다.
이미지나 시험 항목을 변경해 실패를 우회하지 않았다.
최초 실패 로그와 TAP 준비·재시험 결과를 함께 보관한다.

## 산출물과 증거

커널·rootfs·Manifest·QEMU 설정·이미지 SPDX 묶음은
원본과 보관 복사본의 내용 일치를 확인했다.
커널은 기존 빌드 결과를 재사용했고 rootfs는 이번 생성 결과다.

전체 이미지·IPK·SPDX·설정 백업과 과거 로그를 포함한 로컬 보관 파일
27,045개의 체크섬 검사가 통과했다.
이 수는 이번 시험 수나 새로 생성된 산출물 수를 뜻하지 않는다.

Git에는 핵심 증거와 이번 실행의 부팅 로그만 선별 보관한다.
current-image-inventory.log에서 실제 산출물 경로와 SHA256을 확인한다.
전체 원본의 yocto-evidence.sha256은 로컬 보관 폴더에 유지한다.

이 폴더의 선별 증거 확인:
sha256sum -c evidence.sha256

## 범위

ARM64 컴파일은 Yocto 대상 도구 모음으로 수행했다.
Bazel ARM64 교차 빌드나 실제 차량·보드 시험은 포함하지 않는다.
직접 관리하는 원격 Runner 등록·Terraform·승인 자동화와
전체 통합 릴리스 검증은 별도 후속 단계다.
