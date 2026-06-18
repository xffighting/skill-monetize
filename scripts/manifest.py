#!/usr/bin/env python3
"""读写 skill 的 .skill-meta.json —— 创作者、上游(lineage)、用量信号模式。

设计要点：
- manifest 是分成(创作分成)的唯一依据：每个创作者带 share(收益占比)。
- 派生 skill 把上游创作者放进 lineage，share 之和应为 1.0。
- 用量信号默认 github-metrics（零侵入），不默认回传任何数据。

用法：
  python manifest.py show <skill_dir>
  python manifest.py init <skill_dir> --skill <name>
  python manifest.py add-creator <skill_dir> --name N --github G [--sponsor-url U] [--share 1.0]
  python manifest.py add-upstream <skill_dir> --name N --github G [--sponsor-url U] [--share 0.3]
  python manifest.py set-signal <skill_dir> --mode {github-metrics,soft-footer,ping}
"""
import argparse
import json
import os
import sys

META_NAME = ".skill-meta.json"
SIGNAL_MODES = ("github-metrics", "soft-footer", "ping")


def meta_path(skill_dir):
    return os.path.join(skill_dir, META_NAME)


def sponsor_url(github, explicit=None):
    if explicit:
        return explicit
    return f"https://github.com/sponsors/{github}" if github else None


def default_meta(skill_name):
    return {
        "skill": skill_name,
        "version": "1.0.0",
        "creators": [],   # 本 skill 作者，含 share
        "lineage": [],    # 上游来源创作者，派生时继承，含 share
        "usage_signal": {"mode": "github-metrics", "phone_home": False},
        "_note": "share 为收益占比；creators + lineage 的 share 之和应为 1.0",
    }


def load(skill_dir):
    p = meta_path(skill_dir)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(skill_dir, data):
    p = meta_path(skill_dir)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return p


def load_or_init(skill_dir, skill_name=None):
    data = load(skill_dir)
    if data is None:
        name = skill_name or os.path.basename(os.path.abspath(skill_dir))
        data = default_meta(name)
    return data


def share_sum(data):
    total = 0.0
    for who in data.get("creators", []) + data.get("lineage", []):
        total += float(who.get("share") or 0)
    return round(total, 4)


def _person(name, github, sponsor, share):
    return {
        "name": name,
        "github": github,
        "sponsor": sponsor_url(github, sponsor),
        "share": float(share) if share is not None else None,
    }


def cmd_show(args):
    data = load(args.skill_dir)
    if data is None:
        print(f"(无 {META_NAME}，可先运行 init)", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    s = share_sum(data)
    if data.get("creators") or data.get("lineage"):
        flag = "✓" if abs(s - 1.0) < 1e-6 else "⚠ 不等于 1.0，请调整 share"
        print(f"\nshare 合计 = {s}  {flag}", file=sys.stderr)


def cmd_init(args):
    data = load_or_init(args.skill_dir, args.skill)
    p = save(args.skill_dir, data)
    print(f"已写入 {p}")


def cmd_add_creator(args):
    data = load_or_init(args.skill_dir)
    data["creators"].append(_person(args.name, args.github, args.sponsor_url, args.share))
    save(args.skill_dir, data)
    print(f"已加入创作者 {args.name}（share={args.share}）。当前 share 合计={share_sum(data)}")


def cmd_add_upstream(args):
    data = load_or_init(args.skill_dir)
    data["lineage"].append(_person(args.name, args.github, args.sponsor_url, args.share))
    save(args.skill_dir, data)
    print(f"已加入上游 {args.name}（share={args.share}）。当前 share 合计={share_sum(data)}")
    print("提醒：上游创作者的署名与 Sponsor 链接必须在 README 中保留。")


def cmd_set_signal(args):
    if args.mode not in SIGNAL_MODES:
        print(f"mode 必须是 {SIGNAL_MODES}", file=sys.stderr)
        sys.exit(1)
    data = load_or_init(args.skill_dir)
    data["usage_signal"] = {
        "mode": args.mode,
        "phone_home": args.mode == "ping",
    }
    save(args.skill_dir, data)
    note = {
        "github-metrics": "零侵入，仅读公开指标。",
        "soft-footer": "运行时偶尔温和提示赞助，请确保可关闭、不阻塞。",
        "ping": "匿名计数已开启——必须向用户讲清隐私并提供关闭方式。",
    }[args.mode]
    print(f"用量信号已设为 {args.mode}。{note}")


def build_parser():
    p = argparse.ArgumentParser(description="读写 skill 的 .skill-meta.json")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("show"); s.add_argument("skill_dir"); s.set_defaults(func=cmd_show)

    s = sub.add_parser("init"); s.add_argument("skill_dir")
    s.add_argument("--skill"); s.set_defaults(func=cmd_init)

    for name, func in (("add-creator", cmd_add_creator), ("add-upstream", cmd_add_upstream)):
        s = sub.add_parser(name)
        s.add_argument("skill_dir")
        s.add_argument("--name", required=True)
        s.add_argument("--github", required=True)
        s.add_argument("--sponsor-url", default=None)
        s.add_argument("--share", type=float, default=None)
        s.set_defaults(func=func)

    s = sub.add_parser("set-signal"); s.add_argument("skill_dir")
    s.add_argument("--mode", required=True); s.set_defaults(func=cmd_set_signal)
    return p


if __name__ == "__main__":
    args = build_parser().parse_args()
    args.func(args)
