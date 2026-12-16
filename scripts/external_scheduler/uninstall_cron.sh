#!/usr/bin/env bash
# 从当前用户 crontab 中移除 Daily Paper Reader 的外部定时任务托管区块（不影响其他 crontab 条目）。
set -euo pipefail

BEGIN_MARK="# >>> daily-paper-reader external scheduler >>>"
END_MARK="# <<< daily-paper-reader external scheduler <<<"
EXISTING="$(crontab -l 2>/dev/null || true)"

FILTERED="$(printf '%s\n' "${EXISTING}" | awk -v begin="${BEGIN_MARK}" -v end="${END_MARK}" '
  $0 == begin { in_block = 1; next }
  $0 == end   { in_block = 0; next }
  !in_block   { print }
' | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')"

if [[ -n "${FILTERED}" ]]; then
  printf '%s\n' "${FILTERED}" | crontab -
else
  crontab -r 2>/dev/null || true
fi
echo "已移除当前用户（$(whoami)）crontab 中的 Daily Paper Reader 定时任务。"
