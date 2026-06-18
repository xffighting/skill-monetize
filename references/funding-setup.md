# GitHub Sponsors 与 FUNDING.yml

## 前置：开通 Sponsors
1. 个人/组织需先在 https://github.com/sponsors 申请并通过审核（需绑定银行账户/Stripe）。
2. 开通后会有页面 `https://github.com/sponsors/<用户名>`，这是赞助落地页。
3. 未开通也能先配 FUNDING.yml，但 Sponsor 按钮点进去会 404，建议先开通再宣传。

## FUNDING.yml 位置与格式
放在仓库 `.github/FUNDING.yml`，GitHub 会在仓库页右侧显示「Sponsor」按钮。
```yaml
github: [your-username]        # 可多个：[a, b]
# 其它可选渠道（本工具默认只配 github）：
# ko_fi: your_handle
# buy_me_a_coffee: your_handle
# custom: ["https://your.link"]
```
`init_funding.py` 默认只写 `github:`；如需额外渠道用 `--extra ko_fi=xxx custom=https://...`。

## 两个层面的"打赏入口"
1. **仓库级**：FUNDING.yml → 仓库页 Sponsor 按钮（被动，靠人逛仓库才看到）。
2. **README 级**：赞助区 + 徽章（主动，clone/浏览即可见）。本工具两者都配。

## 徽章
赞助区用 shields.io 动态徽章：
`https://img.shields.io/badge/Sponsor-<user>-ea4aaa?logo=githubsponsors`
点击跳转 sponsors 页。无需第三方服务、无追踪。

## 常见坑
- FUNDING.yml 必须在默认分支才生效。
- 组织账号的 Sponsors 与个人账号分开开通。
- 中国大陆开发者开通 Sponsors 需要支持的收款方式（Stripe 支持的地区/账户），这一步在 GitHub 侧完成，本工具不处理资金。
