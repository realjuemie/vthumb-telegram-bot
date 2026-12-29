#!/bin/bash
# Midnight panel restart. Notifies admins first. Does not touch nginx, PHP, or MySQL.
set -u
set -a
# shellcheck disable=SC1091
source /opt/vthumb-bot/.env
set +a
TEXT='系统即将重启，以保证运行流畅。
预计大约 5～10 分钟。'
IFS=',' read -ra IDS <<< "${ADMIN_IDS:-}"
for id in "${IDS[@]}"; do
  id="${id//[[:space:]]/}"
  [ -n "$id" ] || continue
  curl -fsS --max-time 20 -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
    -d "chat_id=${id}" \
    --data-urlencode "text=${TEXT}" \
    >/dev/null || echo "notify failed" >&2
done
/etc/init.d/bt restart
