# 署名 / 分成链(lineage)模型

## 为什么需要
skill 的核心价值在"分享 + 被二次创作"。如果 A 写了 skill，B fork 改进后发布，
没有机制保留 A 的署名，A 就拿不到任何回报，生态会枯竭。lineage 就是把"创作来源"
显式记录下来，让赞助/分成能回流到上游。

## 数据结构（.skill-meta.json）
```json
{
  "skill": "my-skill",
  "version": "1.0.0",
  "creators": [
    {"name": "我", "github": "me", "sponsor": "https://github.com/sponsors/me", "share": 0.7}
  ],
  "lineage": [
    {"name": "原作者", "github": "alice", "sponsor": "https://github.com/sponsors/alice", "share": 0.3}
  ],
  "usage_signal": {"mode": "github-metrics", "phone_home": false}
}
```
- `creators`：本版本的作者（可多人）。
- `lineage`：上游来源，派生时**继承并保留**，不能删除其署名与 sponsor 链接。
- 所有人的 `share` 之和应为 **1.0**（`manifest.py show` 会校验）。

## 分成比例怎么定
工具不替你决定比例——这是创作者之间的约定。常见做法：
- 大改/重写：本人 70–90%，上游 10–30%。
- 小改/汉化/适配：本人 30–50%，上游 50–70%。
- 多层 lineage：逐层稀释，但每层上游都应保留可见署名。

约定应写进 README 或 PR 描述，避免事后争议。本工具只负责**记录与计算**，不强制执行。

## 继承规则（派生时）
1. 复制上游的 `creators` 进新仓库的 `lineage`。
2. 按约定调整各方 `share`，使合计回到 1.0。
3. README 保留上游赞助区（或合并为"贡献者 & 赞助"段）。
4. `git` 历史/`Co-Authored-By` 是技术署名，lineage 是经济署名，两者都建议保留。

## 诚信底线
- 不洗稿：不得删除上游署名再宣称原创。
- 不空挂：lineage 里只放真实有贡献的上游。
- 分成是道德+约定层面的，GitHub Sponsors 本身不会自动按比例打款，需创作者之间自行结算或各自挂自己的 Sponsor 链接让赞助者自选。
