# Daily Paper Reader 外部定时调度（本机 cron → workflow_dispatch）

## 为什么使用外部调度

GitHub Actions 原生 `schedule` 触发器是尽力而为（best-effort）机制，在平台高负载时会出现数小时延迟，甚至直接丢弃事件且不补跑（2026 年 5 月以来 GitHub 官方已确认为平台侧已知问题）。

本方案将每日定时任务迁移到**本机 Linux `cron`**：到点通过 GitHub REST API 调用 `workflow_dispatch`，走实时事件通道触发工作流，避免原生 `schedule` 的延迟与丢单。

## 调度时间表（本机时区 `Asia/Shanghai`）

| 北京时间 | 工作流 | 说明 |
|---|---|---|
| 每天 `02:23` | `daily-paper-reader.yml` | 生成每日论文推荐日报 |
| 每天 `03:23` | `maintain-openalex.yml` | 同步个人 OpenAlex 期刊库 |
| 每天 `03:25` | `maintain-chemrxiv.yml` | 同步个人 ChemRxiv 库（错开 2 分钟避免同时写个人 Supabase） |
| 每天 `00:21` / `08:21` / `16:21` | `maintain-supabase.yml` | arXiv / 会议公共库（YAML 内有上游仓库白名单，个人 Fork 会跳过实际 job） |
| 每天 `00:43` / `08:43` / `16:43` | `maintain-biorxiv.yml` | bioRxiv 公共库（同上，仅上游白名单仓库执行） |
| 每天 `09:13` | `maintain-medrxiv.yml` | medRxiv 公共库（同上，仅上游白名单仓库执行） |

> 注意：本机处于关机或休眠状态时 cron 不会执行；需保持机器在对应时间点开机且联网。

## 安装与卸载

```bash
# 预览将写入的 crontab（不修改系统）
bash scripts/external_scheduler/install_cron.sh --dry-run

# 安装 / 更新到当前用户 crontab（幂等，只替换托管标记区块，不影响其他条目）
bash scripts/external_scheduler/install_cron.sh

# 卸载本项目的定时任务
bash scripts/external_scheduler/uninstall_cron.sh
```

## 工作原理与凭据

- `dpr-daily.cron`：定时任务模板，`install_cron.sh` 会把 `__DPR_DISPATCH__` 替换为 `dispatch_workflow.sh` 的绝对路径。
- `dispatch_workflow.sh`：调用 `POST /repos/{owner}/{repo}/actions/workflows/{file}/dispatches`，内置最多 5 次网络重试（应对偶发 TLS 握手失败），成功返回 HTTP `204`。
- **凭据**：优先读取 `GH_TOKEN` / `GITHUB_TOKEN` 环境变量；未设置时自动调用本机 `gh auth token` 获取已登录的 GitHub 凭据，**无需在磁盘上保存明文 PAT**。
- **去重**：所有工作流 YAML 中的 `schedule:` 均已移除，仅保留 `workflow_dispatch`，不会与 GitHub 原生定时重复触发。

## 日志与手动测试

- 调度日志：`.local-runs/external-scheduler/dispatch.log`
- 手动触发某个工作流（与 cron 调用方式完全一致）：

```bash
bash scripts/external_scheduler/dispatch_workflow.sh daily-paper-reader.yml
bash scripts/external_scheduler/dispatch_workflow.sh maintain-openalex.yml fetch_days=9
```
