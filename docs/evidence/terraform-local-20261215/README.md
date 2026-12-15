# 마일스톤 7 — 로컬 Terraform 인프라 검증

## 실행 환경

- Windows WSL Ubuntu 24.04
- Terraform 1.17.3
- Docker Desktop Engine 29.8.0
- Docker provider kreuzwerker/docker 4.7.0
- 클라우드 자원 없이 로컬 Docker에서 실행

## 검증 결과

- Terraform 초기화와 설정 문법 검사 통과
- Docker 네트워크, 이미지, 컨테이너 생성 성공
- HTTP 200 및 Nginx 응답 확인
- 메모리 설정 차이 수정 후 재계획에서 변경 없음 확인
- Nginx 이미지 digest 고정 및 적용 성공
- v1에서 v2로 변경하고 실제 컨테이너 라벨 확인
- v2에서 v1으로 원복하고 HTTP 200 확인
- 각 버전에서 재계획 시 변경 없음 확인
- 삭제 계획 적용 후 Terraform 관리 자원 0개 확인
- 실습 컨테이너와 네트워크 잔여 0개 확인
- keep_locally 설정에 따른 로컬 이미지 보존 확인

## 오류와 해결

최초 적용 시 Docker 엔진에 연결하지 못했다.
Docker 연결을 복구하고 새 실행 계획을 생성한 뒤 적용에 성공했다.

최초 재계획에서는 memory_swap 차이가 발견됐다.
Docker의 실제 메모리 설정을 확인하고 설정에 명시한 뒤
재계획에서 변경이 없음을 확인했다.

## 검증 범위

개인 랩탑의 로컬 Docker 자원 수명주기를 검증했다.
클라우드 인프라와 운영 서비스 배포는 검증 범위에 포함하지 않는다.

이미지는 digest로 고정했다. 컨테이너 라벨 변경은
Docker provider에서 컨테이너 교체로 적용됐다.

## 증거 무결성 확인

이 디렉터리에서 다음 명령을 실행한다.

    sha256sum -c evidence.sha256
