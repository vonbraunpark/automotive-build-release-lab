# Ubuntu 다중 버전 Build Runner 검증

2026-11-15 KST · **20.04 / 22.04 / 24.04 모두 호스트 빌드 검증 PASS**

이 보고서는 기존 24.04 전용 결과를 확장한다. 기본 허용 대상은 22.04와 24.04, 20.04는 명시적으로 허용한 호환성 시험이다.

## 실제 실행 결과

| Ubuntu | 대상 Python | GCC | GTest/GMock | 재실행 changed | 설정 복구 changed | ccache hit 증가 | 결과 |
|---|---|---|---:|---:|---:|---:|---|
| 20.04 | Python 3.8.10 | 9.4.0 | 26회 | 0 | 1 | 1 | PASS |
| 22.04 | Python 3.10.12 | 11.4.0 | 26회 | 0 | 1 | 1 | PASS |
| 24.04 | Python 3.12.3 | 13.3.0 | 26회 | 0 | 1 | 2 | PASS |

모든 대상에서 복구 후 재실행도 changed=0이었다. 각 대상의 성공 단계는 failed/unreachable/rescued/ignored=0이다.
Debug 13개 + Release 13개를 OS별로 실행하여 총 78회 통과했다. ccache는 실제 라이브러리 object를 두 번 컴파일하고 hit 증가와 object SHA256 일치를 확인했다.
각 OS에서 패키지 무결성, 새 디렉터리 CLI 실행 8종, 같은 도구 체인의 두 경로 재현성, 후보 오류 8종 차단도 통과했다.
Bazel 7.4.1은 세 OS에서 SHA256과 실행 버전을 확인했다. **Bazel을 이용한 실제 빌드/테스트는 이번 범위가 아니다.**

## 수정 사항

- role의 24.04 단일 조건을 22.04/24.04 기본 허용으로 변경했다.
- 20.04는 `runner_allow_legacy_ubuntu=true`가 있어야 실행한다. 기본 옵션으로는 패키지 변경 전 changed=0/failed=1로 거부하는 실제 검사도 통과했다.
- LLVM 18 선택 패키지 설치는 24.04만 허용한다. 여러 OS의 품질 도구 실행을 검증한 것으로 표현하지 않는다.
- Python 3.12 제어 노드와 배포판 기본 Python 대상을 분리했다. `community.general.chroot` 11.4.0을 고정했다.
- `validate-rootfs.py`가 대상별 구성·반복 실행·오류 삽입·복구·빌드를 실행하고 증거를 분리해 저장한다.
- GitHub Actions 설정에 22.04/24.04 matrix 및 고정 SHA의 setup-python/Python 3.12를 추가했다. 원격 실행은 하지 않았다.

## Python 호환성에서 확인한 차이

Ansible core 2.19.3 제어 노드는 Python 3.11 이상이 필요하다. Ubuntu 22.04의 기본 Python 3.10 또는 20.04의 Python 3.8에 기존 24.04용 로컬 제어 노드 설치 명령을 그대로 적용하면 안 된다.
이번에는 별도 Python 3.12 제어 노드에서 chroot 연결을 사용해 대상의 `/usr/bin/python3`으로 Ansible 모듈을 실행했다. 대상 Python을 강제로 교체하지 않았다.
따라서 22.04 **대상 호환성**과 22.04 기본 Python에 Ansible **제어 노드 설치 가능 여부**는 구분해야 한다.

## 실행 조건과 한계

- 공식 Ubuntu Base amd64 rootfs, unprivileged user/PID/mount namespace, private proc mount를 사용했다.
- namespace 안 UID 0은 호스트 UID 1000으로 매핑된다. 호스트 커널을 공유하므로 독립 VM 부팅·systemd·SSH 동작을 검증한 결과가 아니다.
- 각 버전의 패키지는 해당 Ubuntu 저장소에서 설치했다. 20.04 82개, 22.04 72개 build dependency 후보 파일을 저장소 SHA256으로 확인해 사전 다운로드한 뒤 Ansible apt 태스크로 설치했다.
- Bazel은 기존 검증 바이너리를 다운로드 캐시로 미리 배치했으며, get_url의 고정 SHA256 및 실행 버전 검사는 생략하지 않았다. 빈 머신 네트워크 다운로드를 세 번 반복한 시험은 아니다.
- 단일 UID namespace용 apt sandbox 설정과 실행 환경의 공개 CA 인증서는 격리 rootfs bootstrap에만 적용했다. 일반 Ubuntu용 role은 이 설정을 추가하지 않는다.
- 첫 configure의 변경 수는 기존 캐시/설정 상태에 따라 다르다. 멱등성은 두 번째 configure와 복구 후 재실행에서 changed=0으로 판단한다.
- 20.04는 표준 보안 지원이 끝난 버전이므로 이 프로젝트에서는 과거 환경 호환성 시험으로만 취급한다. ESM 활성화나 보안 패치 수준을 검증하지 않았다.
- **각 OS에서 각각 빌드하고 실행했다. 동일한 ELF/패키지 하나가 세 OS 모두에서 실행된다는 의미가 아니다.**
- OS 간 binary hash 일치를 요구하지 않는다. 재현성은 각 OS의 같은 도구 체인에서만 검사했다.
- ARM64, Yocto/QEMU, 별도 일반 사용자 Runner, Runner agent 등록, 원격 CI, 공개 릴리스는 여전히 미검증이다.
- 18.04, 26.04 등 다른 버전은 이번에 검증하지 않았다.

## 증거와 재현

검증 코드 커밋: `f9b5082` (이후 변경은 README와 검증 보고서).
`out/ubuntu-matrix/matrix-summary.json`과 OS별 `summary.json`에 실제 버전·recap·compiler·ccache·소스 커밋을 기록했다.
각 OS 폴더의 단계별 `.log`, `rehearsal/debug.xml`, `release.xml`, `execution.log`, `candidate/`, `ansible/ccache.json`을 확인할 수 있다.
20.04에는 `00-legacy-default-rejected.log`도 있다. 예상 거부의 failed=1과 성공 실행의 failed=0을 구분한다.

준비한 rootfs, Python 3.12 제어 노드와 고정 collection이 필요하다. 설치·실행 절차는 `infra/ansible/README.md`를 따른다.

```bash
ansible-galaxy collection install -r infra/ansible/collections.yml
unshare -Urmpf --mount-proc="$ROOTFS/proc" \
  python3 infra/ansible/validate-rootfs.py --rootfs "$ROOTFS" --version 22.04
# 20.04는 --version 20.04 --allow-legacy
```

ZIP에 rootfs/설치된 도구/collection 본체/CA 인증서는 포함하지 않았다. 프로젝트와 로컬 Git 이력, OS별 검증 로그와 패키지를 포함했다.

공식 참고 문서:
- https://docs.ansible.com/projects/ansible-core/2.19/reference_appendices/release_and_maintenance.html
- https://docs.ansible.com/projects/ansible/latest/collections/community/general/chroot_connection.html
- https://ubuntu.com/security/esm
- https://cdimage.ubuntu.com/ubuntu-base/releases/20.04/release/
- https://cdimage.ubuntu.com/ubuntu-base/releases/22.04/release/
