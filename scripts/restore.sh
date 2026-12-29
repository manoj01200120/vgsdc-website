#!/usr/bin/env bash
# Restore a backup into an EMPTY database and a NEW media folder.
# Usage: RESTORE_DATABASE_URL=postgres://... scripts/restore.sh <backup folder> <media folder>
set -euo pipefail

backup="$(realpath "${1:?Give the backup folder}")"
media="$(realpath -m "${2:?Give a new or empty media folder}")"
: "${RESTORE_DATABASE_URL:?Set RESTORE_DATABASE_URL to the address of an empty database}"
cd "$(dirname "$0")/.."
settings="$("${PYTHON:-.venv/bin/python}" scripts/pg_env.py RESTORE_DATABASE_URL)"
eval "$settings"

(cd "$backup" && sha256sum --check --quiet SHA256SUMS)

tables="$(psql -Atqc "select count(*) from information_schema.tables where table_schema = 'public'")"
if [ "$tables" != "0" ]; then
  echo "Stopped: that database already has tables. Create an empty one first." >&2
  exit 1
fi
if [ -d "$media" ] && [ -n "$(ls -A "$media")" ]; then
  echo "Stopped: $media is not empty." >&2
  exit 1
fi

pg_restore --no-owner --exit-on-error --single-transaction --dbname="$PGDATABASE" "$backup/database.dump"
mkdir -p "$media"
tar -xzf "$backup/media.tar.gz" -C "$media"
echo "Restored. Point DATABASE_URL and MEDIA_ROOT at the new copies, then restart the site."
