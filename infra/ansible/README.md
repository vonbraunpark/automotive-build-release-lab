# Ubuntu Build Runner

대상: Ubuntu 22.04/24.04 amd64. 20.04는 `runner_allow_legacy_ubuntu=true`를 지정한 호환성 시험만 허용한다.
제어 노드는 Python 3.12 + Ansible core 2.19.3으로 구성하고, 대상은 배포판 기본 Python을 사용한다.
특히 Ubuntu 22.04 기본 Python 3.10에는 이 Ansible 버전의 제어 노드를 그대로 설치할 수 없다.
기존 C++ 차량 상태 CLI의 호스트 릴리스 리허설을 실제 실행하는 독립형 빌드 실행 환경이다.
GitHub/GitLab에 등록한 상주 Runner agent는 설치하지 않으며 등록 토큰도 요구하지 않는다.

## 구성 내용

- apt: g++, make, CMake, Ninja, Git/LFS, ccache, Python, CA 인증서.
- Bazel 7.4.1: 다운로드 SHA256 검증, 전용 경로 설치 및 버전 확인.
- ccache: 1G 제한과 압축 정책을 template으로 관리.
- 빌드 셸이 명시적으로 읽는 환경 파일. 사용자 전체 shell 설정은 변경하지 않는다.
- 선택 품질 도구: Ubuntu 24.04에서 `runner_install_quality_tools=true`일 때 LLVM 18 도구와 Valgrind 설치. 다른 버전에서는 명시적으로 거부한다.

APT 패키지는 Ubuntu 저장소의 `state: present`이며 버전을 고정하지 않는다.
Ansible core와 Bazel만 버전을 고정했다. 전체 도구 체인의 재현 가능한 공급망 lock이라고 표현하지 않는다.
실제 설치 버전은 실행 결과와 함께 기록해야 한다.

## Ubuntu VM 또는 WSL2에서 실행

아래 로컬 제어 노드 bootstrap 명령은 Ubuntu 24.04 amd64와 sudo 권한이 있는 전용 실습 환경 기준이다.
bootstrap 단계는 Ansible 실행에 필요한 Python·패키지 모듈만 준비한다.

```bash
sudo apt-get update
sudo apt-get install -y python3 python3-venv python3-apt ca-certificates
python3 -m venv /tmp/lab-ansible
/tmp/lab-ansible/bin/pip install -r infra/ansible/requirements.txt
export PATH="/tmp/lab-ansible/bin:$PATH"
python3 infra/ansible/validate.py
```

sudo 암호가 필요한 경우 개별 Playbook에 `--ask-become-pass`를 사용한다.
통합 harness는 암호 입력 전달을 구현하지 않았으므로, CI와 암호 없이 sudo를 사용할 수 있는 실습 계정에 적합하다.
실제 빌드는 `become: false`로 연결 사용자 권한으로 실행한다.

```bash
cd infra/ansible
ansible-playbook configure.yml --ask-become-pass
ansible-playbook configure.yml --ask-become-pass
ansible-playbook build.yml
```

두 번째 configure에서 `changed=0`을 확인한다. build task는 파일을 생성하므로 `changed=true`이며 멱등성 집계 대상이 아니다.
읽기 전용 버전 확인만 `changed_when: false`로 처리했다. apt/template의 변경을 숨기지 않는다.

## 자동 검증 순서

`validate.py`는 아래 단계를 실행하고 phase별 로그와 구조화된 요약을 남긴다.

1. configure 실행.
2. configure 재실행. changed=0과 실패/ignored/rescued=0 확인.
3. 명시적으로 opt in한 drift Playbook으로 실습 ccache 설정 변경.
4. configure로 복구하고 원래 내용 SHA256과 비교.
5. 재실행에서 changed=0 확인.
6. build Playbook에서 기존 C++ Debug/Release GTest/GMock·패키지·실행·오류 차단 검증.
7. 실제 라이브러리를 `g++ -c`로 두 번 컴파일하고 ccache hit 증가 및 object SHA256 일치 확인.

기존 릴리스 리허설의 compile-and-link 일괄 명령은 ccache가 캐시하지 않을 수 있다.
따라서 별도 object 컴파일 검사에서 hit를 입증하며, 전체 빌드 가속률을 주장하지 않는다.

증거: `out/ansible/summary.json`, 각 단계 `.log`, `ccache.json`, `out/rehearsal/`.
원격 수동 CI 구성: `.github/workflows/ansible-runner.yml`. 파일 존재만으로 원격 CI 성공으로 표현하지 않는다.

## 실행 범위

이 마일스톤의 실제 빌드는 g++ 기반이다. Bazel은 고정 바이너리 설치와 `--version` 확인 대상이다.
기존 Bazel 품질 workflow, Yocto/BitBake ARM64 이미지, QEMU, 서비스형 Runner, Terraform, ArgoCD는 별도 완료 증거가 필요하다.
호스트 리허설이 성공해도 `final_release: BLOCKED`가 유지되는 것이 정상이다.

## 여러 Ubuntu 버전 검증

동일한 role을 20.04/22.04/24.04 rootfs에 실행하는 `validate-rootfs.py`를 추가했다.
대상별 Python, 컴파일러와 ccache는 해당 Ubuntu 저장소 패키지를 그대로 사용한다.
제어 노드는 별도로 Python 3.12를 사용하고, `community.general.chroot` 연결 플러그인으로 대상 Python에 모듈을 실행한다.
이 연결 플러그인은 Ansible core 기본 포함이 아니므로 먼저 고정한 collection을 설치한다.

```bash
ansible-galaxy collection install -r infra/ansible/collections.yml
# 공식 rootfs, Python/python3-apt/CA, /dev/shm, 프로젝트 /lab을 준비한 후:
unshare -Urmpf --mount-proc="$ROOTFS/proc" \
  python3 infra/ansible/validate-rootfs.py --rootfs "$ROOTFS" --version 22.04
```

`python3`와 `ansible-playbook`은 제어 노드의 Python 3.12 환경을 가리켜야 한다.
20.04 검증에는 `--version 20.04 --allow-legacy`를 사용한다.
20.04에서는 기본 거부 검사를 먼저 실행하여 changed=0/failed=1을 확인한 다음 명시적으로 허용하고 실제 빌드를 진행한다.

대상마다 구성 → 재실행 변경 0 → drift 삽입 → 변경 1로 복구 → 재실행 변경 0 → 실제 빌드·ccache 검증을 수행한다.
증거는 `out/ubuntu-matrix/<version>/`에 각각 보존한다.
새 matrix의 결과 보고서는 `docs/ubuntu-matrix-validation-20261115.md`를 확인한다.

SSH로 실제 VM을 관리할 때도 Ubuntu 24.04 등 별도 제어 노드에서 대상의 `/usr/bin/python3`을 사용하면 된다.
해당 VM에 소스를 배치하고 `build.yml`의 `runner_project_dir`을 실제 소스 경로로 지정한다.
이 프로젝트의 matrix 결과는 rootfs 사용자 공간 검증이며 VM/SSH 실행 성공 기록은 아니다.

GitHub Actions 구성은 Ubuntu 22.04/24.04 matrix와 Python 3.12 setup을 사용한다.
20.04 hosted runner 및 원격 실행 성공은 이 설정만으로 주장하지 않는다.

공식 문서:
- https://docs.ansible.com/ansible/latest/collections/ansible/builtin/apt_module.html
- https://docs.ansible.com/ansible/latest/collections/ansible/builtin/get_url_module.html
- https://docs.ansible.com/ansible/latest/collections/ansible/builtin/template_module.html
