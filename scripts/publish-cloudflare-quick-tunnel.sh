#!/usr/bin/env bash
set -Eeuo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

for command_name in uv cloudflared; do
  if ! command -v "$command_name" >/dev/null 2>&1; then
    printf 'Required command not found: %s\n' "$command_name" >&2
    exit 1
  fi
done

export DJANGO_DEPLOYMENT_MODE=cloudflare_quick_tunnel
export DJANGO_DEBUG=False

if [[ -z "${DJANGO_SECRET_KEY:-}" ]]; then
  secret_dir="${XDG_CONFIG_HOME:-$HOME/.config}/soul-v2"
  secret_file="$secret_dir/django-secret-key"
  mkdir -p "$secret_dir"
  chmod 700 "$secret_dir"
  if [[ ! -s "$secret_file" ]]; then
    (umask 077; uv run python -c \
      'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())' \
      > "$secret_file")
  fi
  chmod 600 "$secret_file"
  export DJANGO_SECRET_KEY
  DJANGO_SECRET_KEY="$(<"$secret_file")"
fi

uv run python manage.py check
uv run python manage.py migrate --noinput
uv run python manage.py disable_demo_accounts
uv run python manage.py collectstatic --noinput

uv run gunicorn config.wsgi:application \
  --bind 127.0.0.1:8000 \
  --workers 2 \
  --access-logfile - \
  --error-logfile - &
django_pid=$!

cleanup() {
  if kill -0 "$django_pid" 2>/dev/null; then
    kill "$django_pid"
    wait "$django_pid" || true
  fi
}
trap cleanup EXIT

sleep 1
if ! kill -0 "$django_pid" 2>/dev/null; then
  wait "$django_pid"
  printf 'Django failed to start; see the server output above.\n' >&2
  exit 1
fi

cloudflared tunnel --url http://127.0.0.1:8000
