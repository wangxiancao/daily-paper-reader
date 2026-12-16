#!/usr/bin/env bash
# 将 Daily Paper Reader 的外部定时任务幂等安装到当前用户的 crontab。
# 用法：
#   bash scripts/external_scheduler/install_cron.sh            # 安装 / 更新
#   bash scripts/external_scheduler/install_cron.sh --dry-run  # 仅预览，不修改 crontab
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
TEMPLATE="${SCRIPT_DIR}/dpr-daily.cron"
DISPATCH_SCRIPT="${SCRIPT_DIR}/dispatch_workflow.sh"
BEGIN_MARK="# >>> daily-paper-reader external scheduler >>>"
END_MARK="# <<< daily-paper-reader external scheduler <<<"
DRY_RUN=0

if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN=1
elif [[ $# -gt 0 ]]; then
  echo "未知参数: $1（仅支持 --dry-run）" >&2
  exit 2
fi

chmod +x "${DISPATCH_SCRIPT}"
RENDERED="$(sed "s#__DPR_DISPATCH__#${DISPATCH_SCRIPT}#g" "${TEMPLATE}")"

EXISTING="$(crontab -l 2>/dev/null || true)"
# 去掉旧的托管区块（若存在）
FILTERED="$(printf '%s\n' "${EXISTING}" | awk -v begin="${BEGIN_MARK}" -v end="${END_MARK}" '
  $0 == begin { in_block = 1; next }
  $0 == end   { in_block = 0; next }
  !in_block   { print }
' | sed -e :a -e '/^\n*$/{$d;N;ba' -e '}')"

NEW_CRON="${FILTERED}"
if [[ -n "${NEW_CRON}" ]]; then
  NEW_CRON="${NEW_CRON}"$'\n\n'
fi
NEW_CRON="${NEW_CRON}${BEGIN_MARK}"$'\n'"${RENDERED}"$'\n'"${END_MARK}"$'\n'

if (( DRY_RUN == 1 )); then
  printf '%s' "${NEW_CRON}"
  exit 0
fi

printf '%s' "${NEW_CRON}" | crontab -
echo "已安装/更新当前用户（$(whoami)）的 Daily Paper Reader 定时任务："
crontab -l | awk -v begin="${BEGIN_MARK}" -v end="${END_MARK}" '
  $0 == begin { in_block = 1 }
  in_block    { print }
  $0 == end   { in_block = 0 }
'

if command -v systemctl >/dev/null 2>&1; then
  if systemctl is-active --quiet cron 2>/dev/null || systemctl is-active --quiet crond 2>/dev/null; then
    echo "cron 服务运行正常。日志文件：${REPO_DIR}/.local-runs/external-scheduler/dispatch.log"
  else
    echo "警告：未检测到运行中的 cron/crond 服务，请检查 systemctl status cron" >&2
  fi
fi
