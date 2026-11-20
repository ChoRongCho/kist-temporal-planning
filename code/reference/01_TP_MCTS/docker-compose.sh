#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

docker_app_bin=/Applications/Docker.app/Contents/Resources/bin
docker_cli=$(command -v docker || true)
if [ -z "$docker_cli" ] && [ -x "$docker_app_bin/docker" ]; then
    docker_cli="$docker_app_bin/docker"
    export PATH="$docker_app_bin:$PATH"
fi

# This project has one image. Direct builds support macOS Unicode paths without
# Compose Bake's NFC/NFD path entitlement mismatch.
if [ "${1:-}" = build ] && [ -n "$docker_cli" ]; then
    shift
    exec "$docker_cli" build --tag tp-mcts:local "$@" .
fi

if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
    exec docker compose "$@"
fi

# Docker Desktop includes the CLI even without system-wide command links.
compose_plugin=/Applications/Docker.app/Contents/Resources/cli-plugins/docker-compose
if [ -x "$compose_plugin" ]; then
    export PATH="$docker_app_bin:$PATH"
    exec "$compose_plugin" "$@"
fi

echo "Docker Compose was not found. Install and start Docker Desktop first." >&2
exit 127
