#!/usr/bin/env python3
"""给一个 skill 目录注入打赏基建（GitHub Sponsors）。幂等，可重复运行。

会做三件事：
  1. 写 <skill_dir>/.github/FUNDING.yml
  2. 在 README 末尾插入「💛 支持作者」赞助区（已存在标记则跳过）
  3. 创建/更新 <skill_dir>/.skill-meta.json，加入本人为创作者

用法：
  python init_funding.py <skill_dir> --github <user> --name "<署名>" \
      [--sponsor-url URL] [--extra ko_fi=xxx] [--readme README.md]
"""
import argparse
import os
import sys

import manifest  # 同目录

BLOCK_START = "<!-- skill-monetize:support:start -->"
BLOCK_END = "<!-- skill-monetize:support:end -->"

# 自传播飞轮：生成的赞助区默认带一行不打扰的 credit，链接回 skill-monetize 仓库。
# 这是纯静态链接、无任何追踪；用 --no-credit 可关闭。改成你自己托管的地址即可。
CREDIT_URL = "https://github.com/xffighting/skill-monetize"


def write_funding_yml(skill_dir, github, extra):
    gh_dir = os.path.join(skill_dir, ".github")
    os.makedirs(gh_dir, exist_ok=True)
    lines = ["# 由 skill-monetize 生成", f"github: [{github}]"]
    # extra 形如 ["ko_fi=name", "custom=https://..."]
    for item in extra or []:
        if "=" not in item:
            continue
        k, v = item.split("=", 1)
        if k == "custom":
            lines.append(f'custom: ["{v}"]')
        else:
            lines.append(f"{k}: {v}")
    path = os.path.join(gh_dir, "FUNDING.yml")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


def find_readme(skill_dir, explicit):
    if explicit:
        return os.path.join(skill_dir, explicit)
    for cand in ("README.md", "Readme.md", "readme.md"):
        p = os.path.join(skill_dir, cand)
        if os.path.exists(p):
            return p
    return os.path.join(skill_dir, "README.md")  # 不存在则新建


def render_support_block(name, github, sponsor, repo=None, credit=True):
    badge = (f"[![Sponsor](https://img.shields.io/badge/Sponsor-{github}-ea4aaa"
             f"?logo=githubsponsors)]({sponsor})")
    lines = [
        BLOCK_START,
        "",
        "## 💛 支持作者",
        "",
        f"这个 skill 由 **{name}**（[@{github}](https://github.com/{github})）维护。",
        "如果它帮到了你或你的 Agent，欢迎赞助一杯咖啡，这是对持续维护最大的支持：",
        "",
        badge,
        "",
        f"👉 {sponsor}",
        "",
        "_（完全自愿，不影响任何功能使用。）_",
    ]
    if repo:  # 顺手引导点 star，对创作者最直接的正反馈
        lines += ["", f"⭐ 觉得有用的话，也欢迎给仓库点个 star：https://github.com/{repo}"]
    if credit:  # 自传播飞轮：一行静态 credit，可用 --no-credit 关闭
        lines += ["", f"<sub>打赏入口由 [skill-monetize]({CREDIT_URL}) 一键生成。</sub>"]
    lines += ["", BLOCK_END]
    return "\n".join(lines) + "\n"


def ensure_support_block(readme_path, block):
    existing = ""
    if os.path.exists(readme_path):
        with open(readme_path, encoding="utf-8") as f:
            existing = f.read()
    if BLOCK_START in existing:
        return "skipped"  # 已存在，幂等
    sep = "" if existing.endswith("\n") or not existing else "\n"
    with open(readme_path, "a", encoding="utf-8") as f:
        if existing and not existing.endswith("\n\n"):
            f.write("\n")
        f.write(sep + "\n" + block)
    return "appended"


def main():
    ap = argparse.ArgumentParser(description="给 skill 注入 GitHub Sponsors 打赏基建")
    ap.add_argument("skill_dir")
    ap.add_argument("--github", required=True, help="你的 GitHub 用户名")
    ap.add_argument("--name", required=True, help="署名（显示在赞助区）")
    ap.add_argument("--sponsor-url", default=None, help="不给则按用户名推断 sponsors 链接")
    ap.add_argument("--extra", nargs="*", default=None,
                    help="额外渠道，如 ko_fi=handle custom=https://...")
    ap.add_argument("--repo", default=None,
                    help="owner/repo，给了就在赞助区加一行 star 引导")
    ap.add_argument("--no-credit", action="store_true",
                    help="关闭赞助区底部的 skill-monetize credit 行")
    ap.add_argument("--readme", default=None)
    args = ap.parse_args()

    if not os.path.isdir(args.skill_dir):
        print(f"目录不存在：{args.skill_dir}", file=sys.stderr)
        sys.exit(1)

    sponsor = manifest.sponsor_url(args.github, args.sponsor_url)

    funding = write_funding_yml(args.skill_dir, args.github, args.extra)

    readme = find_readme(args.skill_dir, args.readme)
    block = render_support_block(args.name, args.github, sponsor,
                                 repo=args.repo, credit=not args.no_credit)
    status = ensure_support_block(readme, block)

    data = manifest.load_or_init(args.skill_dir)
    if not any(c.get("github") == args.github for c in data["creators"]):
        share = 1.0 if not data["creators"] and not data["lineage"] else None
        data["creators"].append(manifest._person(args.name, args.github, sponsor, share))
    metap = manifest.save(args.skill_dir, data)

    print("✓ 打赏基建已就绪：")
    print(f"  - FUNDING.yml : {funding}")
    print(f"  - README 赞助区: {readme}（{status}）")
    print(f"  - manifest    : {metap}")
    print(f"  - Sponsor 链接: {sponsor}")
    print("\n下一步：")
    print(f"  1) 确认你已在 GitHub 开通 Sponsors：https://github.com/sponsors/{args.github}")
    print(f"  2) cd {args.skill_dir} && git add -A && git commit -m 'chore: 配置打赏入口' && git push")
    if manifest.share_sum(data) and abs(manifest.share_sum(data) - 1.0) > 1e-6:
        print(f"  ⚠ 当前 share 合计={manifest.share_sum(data)}，如有上游分成请用 manifest.py 调整。")


if __name__ == "__main__":
    main()
