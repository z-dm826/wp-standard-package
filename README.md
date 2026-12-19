# wp-standard-package

Hestia fork 舰队的**标准 WordPress 插件包发布仓**:8 个标准插件 + Blocksy
父主题 + Blocksy 子主题(标准版,源文件在本仓 `blocksy-child/`)。

## 怎么工作

- GitHub Actions(`.github/workflows/update.yml`)每周一 03:00 UTC 自动运行:
  查 wordpress.org 上 9 个组件的最新版,与上一个 Release 的 manifest 对比,
  **有新版才组包并发新 Release**;没变化直接退出。也可在 Actions 页手动触发
  (force 可强制重组)。
- 每个 Release 带三个资产:
  - `standard-package.tar.gz` — 整包(10 个 zip + manifest.json,平铺)
  - `manifest.json` — 组件版本清单
  - `SHA256SUMS` — 整包哈希
- 各服务器的面板「插件管理 → 下载/更新」直接拉本仓 latest Release 的整包
  (公开仓、免令牌),验 sha256 后落盘;GitHub 拉不到时自动回退到服务器本地
  直连 wp.org 现组(旧路径)。

## 组件清单(版本以 Release 的 manifest 为准)

blocksy-companion、secure-custom-fields、fluent-smtp、wp-seopress、
admin-site-enhancements、redis-cache、complianz-gdpr、
insert-headers-and-footers(WPCode)+ 主题 blocksy
+ blocksy-child(本仓源现打)。

## 不在包里的第 9 个插件:WP Inquiry Chatbot

chatbot 是自研插件(基线 2026-12-13 定版,替代已退役的 CF7+Flamingo),
不在 wordpress.org,走它自己的 Gitea 更新通道(wpi_update_token),
不进本包、不随公开 Release 发布。建站/同步时面板另外装它,
不要把它算进本包的件数,也不要用本包的 CF7/Flamingo 去补已切站
(面板 sync-site 遇到它俩直接跳过,见 fork 仓说明)。

## 子主题种子包含什么

`blocksy-child/functions.php` 除样式加载外还带三件通用逻辑,
新站装上就有,不用逐站手补(2026-12-19 之前是占位空壳,digitpodium
重建因此漏了 GTM 接线):

- GTM 加载器:读选项 `fork_gtm_container` 的容器 ID,没设就不加载;
  建站后跑 `wp option set fork_gtm_container GTM-XXXXXXX` 即接线。
- GA4 点击桥:事件委托版,WhatsApp / mailto: / tel: 点击推
  dataLayer generate_lead;表单提交本身由 chatbot 推,不重复推。
- chatbot 表单产品页加载:产品页经子主题钩子渲染 `[wpi_form]` 时
  强制加载 form.js 与 nonce,否则表单只剩 HTML、提交无反应。

`style.css` 含 Blocksy 2.1.65 改名后的 8 个调色板别名
(`--paletteColorN` → `--theme-palette-color-N`),防吸顶底色变透明。

本地手动组包:`python3 build_package.py`(产物在 `dist/`)。
