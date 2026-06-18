<div align="center">

# 💸 skill-monetize

#### 分享 skill，也能体面地恰到饭

一行命令，给你开源的 skill 配好打赏入口、记下创作分成、算清收益。

[![License](https://img.shields.io/badge/License-MIT-3B82F6?style=for-the-badge)](./LICENSE)
[![GitHub Sponsors](https://img.shields.io/badge/Powered_by-GitHub_Sponsors-ea4aaa?style=for-the-badge&logo=githubsponsors)](https://github.com/sponsors)
[![AgentSkills](https://img.shields.io/badge/AgentSkills-Standard-8B5CF6?style=for-the-badge)](https://agentskills.io)

![Claude Code](https://img.shields.io/badge/Claude_Code-Skill-D97706?style=flat-square&logo=anthropic&logoColor=white)
![Codex](https://img.shields.io/badge/Codex-Skill-10B981?style=flat-square&logo=openai&logoColor=white)
![Zero Dependency](https://img.shields.io/badge/Python-标准库零依赖-3776AB?style=flat-square&logo=python&logoColor=white)

</div>

开源 skill 的人越来越多，可分享的人几乎拿不到任何回报。skill-monetize 想补上这块，
让「分享」除了情怀，还能多一条**体面、自愿、不打扰任何人**的回报通道。

> 它不替你收钱，也不偷看你的用量。它只是把「收钱」这条路，一键帮你铺好。

---

## ⚡ 60 秒上手

把这个目录放进你的 skills 目录（Claude Code 默认 `~/.claude/skills/`），然后：

```bash
# 给你的 skill 配好打赏入口（写 FUNDING.yml + README 赞助区 + manifest）
python skill-monetize/scripts/init_funding.py 你的skill目录 \
  --github 你的GitHub用户名 --name "你的署名" --repo owner/repo
```

跑完就有了：一个能点的 Sponsor 徽章、一段温和的「支持作者」、一份记录创作者的 `.skill-meta.json`。
`git push` 上去，打赏入口就上线了。**幂等**，跑十遍也只会有一段，不会弄乱你的 README。

用 Agent 的话更简单，直接说一句：

> 「用 skill-monetize 给我这个 skill 配打赏」

---

## 🧩 它做三件事

| 能力 | 一句话 | 命令 |
|---|---|---|
| 💛 **配打赏** | 一键写好 GitHub Sponsors 入口 + 徽章，幂等不弄乱 README | `init_funding.py` |
| 🔗 **分成链** | 记下创作接力链(谁原创、谁改进、各占多少)，fork 时保留上游署名 | `manifest.py` |
| 📊 **算收益** | 拉 star/fork/clone/下载/赞助出报表，按分成链自动拆账 | `earnings_report.py` |

## 🌱 为什么它会自己长大

skill-monetize 内核是**署名**，所以它天生带一个增长回路：

- 你 fork 一个配过它的 skill，上游作者的署名和赞助链接会被**保留**，而不是被洗掉。
- 每个用它配好的赞助区，底部有一行不打扰的 credit（纯静态链接、零追踪，`--no-credit` 可关）。
- 于是每多一个人分享 skill，就多一个人知道 skill-monetize。

**贡献往前传，回报往回流。** 这条链，本身就是它存在的理由。

## 🙅 它故意不做的事（诚实先于功能）

- **不自动分账**：GitHub Sponsors 不会按比例把钱拆给上游，工具算出的分成表是给你做结算依据的。想自动分账请接 [OpenCollective](https://opencollective.com)。
- **不偷看用量**：默认只读 GitHub 公开数据，**一个字节都不往外传**。可选的赞助提示极其克制、可一键关闭。
- **不替你收钱**：钱直接进你的 GitHub Sponsors，不经过任何中间方。

## 📦 安装

```bash
# 方式一：放进 Claude Code 的 skills 目录
git clone https://github.com/xffighting/skill-monetize
cp -r skill-monetize ~/.claude/skills/

# 方式二：Codex / OpenCode 等遵循 AgentSkills 标准的 Agent 同样可直接加载
```
依赖：Python 3（标准库零依赖）；算收益需要 `gh` CLI 已登录。

## 🗂 文件结构

```
skill-monetize/
├─ SKILL.md                # Agent 指令入口
├─ scripts/
│  ├─ init_funding.py      # 配打赏：FUNDING.yml + 赞助区 + manifest
│  ├─ manifest.py          # 读写 .skill-meta.json（创作者/上游/用量信号）
│  └─ earnings_report.py   # 收益报表 + 按分成链拆账
├─ references/             # 4 篇说明：Sponsors / 分成模型 / 用量信号 / 报表口径
└─ assets/                 # 赞助区模版 + manifest 模版
```

---

<div align="center">

**如果它帮你的 skill 收到了第一杯咖啡钱，欢迎给它点个 ⭐**

那是这个项目最想要的回报。

</div>
