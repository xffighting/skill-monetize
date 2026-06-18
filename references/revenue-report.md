# 收益报表口径

`earnings_report.py <owner/repo>` 生成的报表分三块。

## 用量指标（GitHub 公开）
| 指标 | 来源 API | 说明 |
|---|---|---|
| Stars / Forks / Watchers | `repos/{repo}` | 公开，任何人可读 |
| Clone / Views（14天） | `repos/{repo}/traffic/*` | **需仓库 push 权限**，否则 403 → 标"不可得" |
| Release 下载累计 | `repos/{repo}/releases` | 统计所有 release 的 asset download_count |

## 赞助（GitHub Sponsors）
| 字段 | 来源 | 说明 |
|---|---|---|
| 赞助者数量 | GraphQL `sponsors.totalCount` | 一般可读 |
| 月度预估收入 | GraphQL `monthlyEstimatedSponsorsIncomeInCents` | **通常仅本人 token 能取到**，否则标"不可得"，去 Sponsors 后台看 |

> 精确历史收入 GitHub 不通过公开 API 暴露。报表对账时以 Sponsors 后台 / Stripe 账单为准，
> 本工具拿不到就如实标注，不臆造金额。

## 创作分成
提供 `--meta <.skill-meta.json>` 后，按 `creators + lineage` 的 `share` 拆分：
- 不提供 `--net`：只列出各方占比，金额留空。
- 提供 `--net <净收入>`：每人应得 = 净收入 × 其 share。
- share 合计 ≠ 1.0 会在报表里标 ⚠。

`--net` 是你本期实际到账的净收入（从 Sponsors 后台/账单得到），工具不自动抓取金额，
避免给出不可靠的数字。

## 典型命令
```bash
# 只看用量与赞助概况
python scripts/earnings_report.py alice/cool-skill

# 已知本月净收入 100，按分成链拆分并存档
python scripts/earnings_report.py alice/cool-skill \
  --meta ./cool-skill/.skill-meta.json --net 100 --out 2026-06.md
```
