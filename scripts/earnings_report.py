#!/usr/bin/env python3
"""用 gh CLI 拉取 GitHub 公开指标 + Sponsors，生成收益报表，并按 lineage 拆分成。

诚实原则：拿不到的数据（如无 push 权限的流量、未公开的赞助金额）一律标"不可得"，绝不臆造。

用法：
  python earnings_report.py <owner/repo> [--meta path/.skill-meta.json] [--net 数字] [--out report.md]

依赖：gh CLI 已登录（gh auth status）。
"""
import argparse
import json
import subprocess
import sys


def gh_json(args):
    """跑 gh 子命令，返回 (data, error)。失败不抛异常，返回 (None, 原因)。"""
    try:
        out = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=30)
    except FileNotFoundError:
        return None, "未找到 gh CLI"
    except subprocess.TimeoutExpired:
        return None, "gh 调用超时"
    if out.returncode != 0:
        return None, (out.stderr.strip() or "gh 调用失败")
    try:
        return json.loads(out.stdout), None
    except json.JSONDecodeError:
        return out.stdout.strip(), None


def fetch_repo(repo):
    data, err = gh_json(["api", f"repos/{repo}"])
    if err:
        return {"_error": err}
    return {
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
        "watchers": data.get("subscribers_count"),
        "open_issues": data.get("open_issues_count"),
    }


def fetch_traffic(repo):
    """clone/views 需要仓库 push 权限，无权限会 403——如实记录。"""
    result = {}
    for kind in ("clones", "views"):
        data, err = gh_json(["api", f"repos/{repo}/traffic/{kind}"])
        if err:
            result[kind] = {"_error": "不可得（通常需仓库 push 权限）"}
        else:
            result[kind] = {"count": data.get("count"), "uniques": data.get("uniques")}
    return result


def fetch_releases(repo):
    data, err = gh_json(["api", f"repos/{repo}/releases", "--paginate"])
    if err:
        return {"_error": err}
    if not isinstance(data, list):
        return {"total_downloads": 0, "releases": 0}
    total = sum(a.get("download_count", 0) for rel in data for a in rel.get("assets", []))
    return {"total_downloads": total, "releases": len(data)}


def fetch_sponsors(login):
    """用 GraphQL 拉赞助者数量。login 可能是 user 或 org，分别尝试。
    精确金额 GitHub 一般仅本人 token 可读 -> 否则标不可得。"""
    # gh 在 GraphQL 返回 errors 时会非零退出，故 user / org 分开查，任一命中即可。
    queries = {
        "user": 'query($l:String!){ user(login:$l){ sponsors{ totalCount } '
                'monthlyEstimatedSponsorsIncomeInCents } }',
        "organization": 'query($l:String!){ organization(login:$l){ sponsors{ totalCount } } }',
    }
    last_err = None
    for field, q in queries.items():
        data, err = gh_json(["api", "graphql", "-f", f"query={q}", "-F", f"l={login}"])
        if err:
            last_err = err
            continue
        node = (data.get("data") or {}).get(field) or {}
        if not node:
            continue
        cents = node.get("monthlyEstimatedSponsorsIncomeInCents")
        income = round(cents / 100, 2) if isinstance(cents, (int, float)) else None
        return {
            "sponsor_count": (node.get("sponsors") or {}).get("totalCount"),
            "monthly_estimated_income_usd":
                income if income is not None else "不可得（需本人 token 才暴露）",
        }
    return {"_error": last_err or "未找到该账号的 Sponsors 信息"}


def split_income(meta, net):
    """按 creators + lineage 的 share 拆分 net 净收入。"""
    people = (meta.get("creators") or []) + (meta.get("lineage") or [])
    total_share = sum(float(p.get("share") or 0) for p in people)
    rows = []
    for p in people:
        share = float(p.get("share") or 0)
        amount = round(net * share, 2) if net is not None and total_share else None
        rows.append({"name": p.get("name"), "github": p.get("github"),
                     "share": share, "amount": amount})
    return rows, round(total_share, 4)


def render(repo, login, repo_m, traffic, releases, sponsors, split_rows, total_share, net):
    L = [f"# 收益报表 · {repo}", ""]

    L += ["## 用量指标（GitHub 公开）", ""]
    if "_error" in repo_m:
        L.append(f"- 仓库信息读取失败：{repo_m['_error']}")
    else:
        L += [f"- ⭐ Stars: {repo_m['stars']}",
              f"- 🍴 Forks: {repo_m['forks']}",
              f"- 👀 Watchers: {repo_m['watchers']}"]
    def tline(label, d):
        if "_error" in d:
            return f"- {label}: {d['_error']}"
        return f"- {label}: {d.get('count')}（独立 {d.get('uniques')}）"
    L += [tline("📥 14 天 Clone", traffic["clones"]),
          tline("📈 14 天访问", traffic["views"])]
    if "_error" in releases:
        L.append(f"- ⬇ Release 下载: {releases['_error']}")
    else:
        L.append(f"- ⬇ Release 下载累计: {releases['total_downloads']}（{releases['releases']} 个 release）")

    L += ["", "## 赞助（GitHub Sponsors）", ""]
    if "_error" in sponsors:
        L.append(f"- 读取失败：{sponsors['_error']}")
    else:
        L += [f"- 赞助者数量: {sponsors['sponsor_count']}",
              f"- 月度预估收入(USD): {sponsors['monthly_estimated_income_usd']}"]

    L += ["", "## 创作分成", ""]
    if not split_rows:
        L.append("- 未提供 .skill-meta.json，跳过分成计算（用 --meta 指定）。")
    else:
        flag = "" if abs(total_share - 1.0) < 1e-6 else f"  ⚠ share 合计={total_share}，不等于 1.0"
        L.append(f"- 净收入基数: {net if net is not None else '未提供（用 --net 代入）'}{flag}")
        L += ["", "| 创作者 | GitHub | 占比 | 应得 |", "|---|---|---|---|"]
        for r in split_rows:
            amt = r["amount"] if r["amount"] is not None else "—"
            L.append(f"| {r['name']} | @{r['github']} | {r['share']:.0%} | {amt} |")

    L += ["", "---", "_由 skill-monetize 生成。流量/赞助金额标注'不可得'者，请在对应后台手动核对。_"]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description="GitHub 收益报表 + 分成计算")
    ap.add_argument("repo", help="owner/repo")
    ap.add_argument("--meta", default=None, help=".skill-meta.json 路径，用于分成")
    ap.add_argument("--net", type=float, default=None, help="本期净收入，用于拆分")
    ap.add_argument("--out", default=None, help="输出 markdown 文件，不给则打印")
    args = ap.parse_args()

    login = args.repo.split("/")[0]
    repo_m = fetch_repo(args.repo)
    traffic = fetch_traffic(args.repo)
    releases = fetch_releases(args.repo)
    sponsors = fetch_sponsors(login)

    split_rows, total_share = [], 0.0
    if args.meta:
        try:
            with open(args.meta, encoding="utf-8") as f:
                meta = json.load(f)
            split_rows, total_share = split_income(meta, args.net)
        except (OSError, json.JSONDecodeError) as e:
            print(f"读取 meta 失败：{e}", file=sys.stderr)

    report = render(args.repo, login, repo_m, traffic, releases, sponsors,
                    split_rows, total_share, args.net)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"已写入 {args.out}")
    else:
        print(report)


if __name__ == "__main__":
    main()
