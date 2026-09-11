#!/usr/bin/env bash
set -euo pipefail

rdd_repo_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
rdd_mock_image=rdd-noetic-mock:local
rdd_mock_action=${1:-test}

case "$rdd_mock_action" in
  build)
    exec docker build --tag "$rdd_mock_image" "$rdd_repo_dir/docker/noetic-mock"
    ;;
  test|mock|shell) ;;
  *) echo "Usage: bash tools/noetic_mock.sh {build|test|mock|shell}" >&2; exit 2 ;;
esac

if ! docker image inspect "$rdd_mock_image" >/dev/null 2>&1; then
  echo 'Build the local image first: bash tools/noetic_mock.sh build' >&2
  exit 1
fi

rdd_tty_args=()
if [[ -t 0 && -t 1 ]]; then
  rdd_tty_args=(-it)
elif [[ "$rdd_mock_action" == shell ]]; then
  rdd_tty_args=(-i)
fi

exec docker run --rm --init "${rdd_tty_args[@]}" \
  --network none \
  --user "$(id -u):$(id -g)" \
  --read-only \
  --tmpfs /tmp:rw,exec,nosuid,size=512m \
  --cap-drop ALL \
  --security-opt no-new-privileges \
  --mount "type=bind,source=$rdd_repo_dir/ros1_bot/bot_mock,target=/source/bot_mock,readonly" \
  "$rdd_mock_image" "$rdd_mock_action"
