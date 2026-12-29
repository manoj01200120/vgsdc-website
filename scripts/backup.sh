#!/usr/bin/env bash
# Back up the database and uploaded media. Usage: scripts/backup.sh [folder]
# Keeps the newest KEEP copies (default 14). Backups contain personal data: keep them private.
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077

target="${1:-backups}"
keep="${KEEP:-14}"
python="${PYTHON:-.venv/bin/python}"

media="$("$python" -c "
import environ
environ.Env.read_env('.env')
print(environ.Env()('MEDIA_ROOT', default='media'))
")"
settings="$("$python" scripts/pg_env.py DATABASE_URL)"
eval "$settings"

folder="$target/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$folder.partial"
pg_dump --format=custom --no-owner --file="$folder.partial/database.dump"
mkdir -p "$media"
tar -czf "$folder.partial/media.tar.gz" -C "$media" .
(cd "$folder.partial" && sha256sum database.dump media.tar.gz > SHA256SUMS)
pg_restore --list "$folder.partial/database.dump" > /dev/null
mv "$folder.partial" "$folder"

# Remove only folders this script names, oldest first.
find "$target" -mindepth 1 -maxdepth 1 -type d -regextype posix-extended -regex '.*/[0-9]{8}-[0-9]{6}' \
  | sort -r | tail -n "+$((keep + 1))" | xargs -r rm -rf --
echo "Backup saved to $folder"
