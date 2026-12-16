#!/usr/bin/env bash
# 通过 GitHub REST API 触发指定工作流的 workflow_dispatch，绕过 GitHub 原生 schedule 的延迟/丢弃问题。
# 用法：
#   bash scripts/external_scheduler/dispatch_workflow.sh <workflow_file> [key=value ...]
# 示例：
#   bash scripts/external_scheduler/dispatch_workflow.sh daily-paper-reader.yml
#   bash scripts/external_scheduler/dispatch_workflow.sh maintain-openalex.yml fetch_days=9
#
# 凭据优先级：GH_TOKEN / GITHUB_TOKEN 环境变量 > 本机 gh CLI 登录凭据（不落盘明文 PAT）。
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"
LOG_DIR="${REPO_DIR}/.local-runs/external-scheduler"
LOG_FILE="${LOG_DIR}/dispatch.log"

WORKFLOW_FILE="${1:-}"
if [[ -z "${WORKFLOW_FILE}" || "${WORKFLOW_FILE}" != *.yml && "${WORKFLOW_FILE}" != *.yaml ]]; then
  echo "用法: $0 <workflow_file.yml> [key=value ...]" >&2
  exit 2
fi
shift

REPO_SLUG="${DPR_GH_REPO:-}"
if [[ -z "${REPO_SLUG}" ]]; then
  REMOTE_URL="$(git -C "${REPO_DIR}" remote get-url origin 2>/dev/null || true)"
  REPO_SLUG="$(printf '%s' "${REMOTE_URL}" | sed -E 's#^(https://github\.com/|git@github\.com:)##; s#\.git$##')"
fi
if [[ -z "${REPO_SLUG}" || "${REPO_SLUG}" != */* ]]; then
  echo "无法解析 GitHub 仓库（owner/repo），请设置 DPR_GH_REPO" >&2
  exit 2
fi

REF="${DPR_GH_REF:-main}"
TOKEN="${GH_TOKEN:-${GITHUB_TOKEN:-}}"
if [[ -z "${TOKEN}" ]]; then
  TOKEN="$(gh auth token 2>/dev/null || true)"
fi
if [[ -z "${TOKEN}" ]]; then
  echo "未找到 GitHub 凭据，请先运行 gh auth login 或设置 GH_TOKEN" >&2
  exit 2
fi

mkdir -p "${LOG_DIR}"
PAYLOAD="$(python3 - "${REF}" "$@" <<'PY'
import json
import sys

ref = sys.argv[1]
inputs = {}
for item in sys.argv[2:]:
    if "=" not in item:
        raise SystemExit(f"非法输入参数（应为 key=value）: {item}")
    key, value = item.split("=", 1)
    inputs[key] = value
print(json.dumps({"ref": ref, "inputs": inputs}, ensure_ascii=False))
PY
)"

API_URL="https://api.github.com/repos/${REPO_SLUG}/actions/workflows/${WORKFLOW_FILE}/dispatches"
MAX_ATTEMPTS=5
ATTEMPT=1
HTTP_CODE="000"
RESPONSE_BODY=""

while (( ATTEMPT <= MAX_ATTEMPTS )); do
  RESPONSE_BODY="$(mktemp)"
  set +e
  HTTP_CODE="$(curl -sS -o "${RESPONSE_BODY}" -w '%{http_code}' \
    --connect-timeout 15 --max-time 30 \
    -X POST "${API_URL}" \
    -H "Authorization: Bearer ${TOKEN}" \
    -H "Accept: application/vnd.github+json" \
    -H "X-GitHub-Api-Version: 2022-11-28" \
    -H "Content-Type: application/json" \
    --data "${PAYLOAD}" 2>>"${LOG_FILE}")"
  CURL_EXIT=$?
  set -e

  if [[ "${CURL_EXIT}" -eq 0 && "${HTTP_CODE}" == "204" ]]; then
    rm -f "${RESPONSE_BODY}"
    MSG="$(date '+%Y-%m-%d %H:%M:%S %Z') [OK] ${REPO_SLUG}/${WORKFLOW_FILE} ref=${REF} 已触发 workflow_dispatch"
    echo "${MSG}" | tee -a "${LOG_FILE}"
    exit 0
  fi

  # 4xx（除 429 外）属于确定性错误，无需重试
  if [[ "${CURL_EXIT}" -eq 0 && "${HTTP_CODE}" =~ ^4[0-9][0-9]$ && "${HTTP_CODE}" != "429" ]]; then
    break
  fi

  echo "$(date '+%Y-%m-%d %H:%M:%S %Z') [RETRY ${ATTEMPT}/${MAX_ATTEMPTS}] ${WORKFLOW_FILE} curl_exit=${CURL_EXIT} http=${HTTP_CODE}" >>"${LOG_FILE}"
  rm -f "${RESPONSE_BODY}"
  ATTEMPT=$((ATTEMPT + 1))
  if (( ATTEMPT <= MAX_ATTEMPTS )); then
    sleep 15
  fi
done

ERR_DETAIL="$(head -c 500 "${RESPONSE_BODY}" 2>/dev/null || true)"
rm -f "${RESPONSE_BODY}"
MSG="$(date '+%Y-%m-%d %H:%M:%S %Z') [FAIL] ${REPO_SLUG}/${WORKFLOW_FILE} http=${HTTP_CODE} detail=${ERR_DETAIL}"
echo "${MSG}" | tee -a "${LOG_FILE}" >&2
exit 1
