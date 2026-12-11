#!/usr/bin/env bash
set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
project_image="${TEMPORAL_DOCKER_IMAGE:-kist-temporal:local}"
project_cpus="${TEMPORAL_DOCKER_CPUS:-20}"
project_memory="${TEMPORAL_DOCKER_MEMORY:-12g}"
docker_cmd=(docker)

if ! command -v docker >/dev/null 2>&1; then
  echo 'Docker가 설치되어 있어야 합니다.' >&2
  exit 1
fi
if ! docker_error="$(docker info 2>&1)"; then
  if [[ "$docker_error" == *'permission denied'* ]] && command -v sudo >/dev/null 2>&1; then
    echo 'Docker 접근 권한이 없어 sudo로 재시도합니다. 요청되면 호스트 사용자 비밀번호를 입력하세요.' >&2
    docker_cmd=(sudo docker)
    if ! "${docker_cmd[@]}" info >/dev/null; then
      echo 'sudo Docker 접근에 실패했습니다. 위 오류를 확인하세요.' >&2
      exit 1
    fi
  else
    printf '%s\n' "$docker_error" >&2
    echo 'Docker daemon 실행 상태와 Docker 연결 설정을 확인하세요.' >&2
    exit 1
  fi
fi

rebuild=false
if [[ "${1:-}" == '--rebuild' ]]; then
  rebuild=true
  shift
fi
if [[ "$rebuild" == true ]] || ! "${docker_cmd[@]}" image inspect "$project_image" >/dev/null 2>&1; then
  "${docker_cmd[@]}" build --tag "$project_image" \
    --build-arg "HOST_UID=$(id -u)" --build-arg "HOST_GID=$(id -g)" \
    --file "$project_root/Dockerfile" "$project_root"
fi

docker_args=(run --rm --init
  --cpus "$project_cpus"
  --memory "$project_memory"
  --memory-swap "$project_memory"
  --hostname KIST-temporalPlanning
  --user "$(id -u):$(id -g)"
  --env HOME=/home/KIST-temporalPlanning
  --env "TERM=${TERM:-xterm-256color}"
  --mount "type=bind,source=$project_root,target=/workspace"
  --workdir /workspace)
if [[ -t 0 ]]; then
  docker_args+=(-i)
  if [[ -t 1 ]]; then
    docker_args+=(-t)
  fi
elif [[ "$#" -gt 0 ]]; then
  docker_args+=(-i)
fi

if [[ "$#" -eq 0 ]]; then
  set -- bash
fi
echo "Docker 자원 제한: CPU ${project_cpus}코어 상당, 메모리 ${project_memory}, 추가 swap 없음" >&2
exec "${docker_cmd[@]}" "${docker_args[@]}" "$project_image" "$@"
