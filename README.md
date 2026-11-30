# wp-standard-package

Hestia fork 舰队的**标准 WordPress 插件包发布仓**:10 个标准插件 + Blocksy
父主题 + Blocksy 子主题(最小标准版,源文件在本仓 `blocksy-child/`)。

## 怎么工作

- GitHub Actions(`.github/workflows/update.yml`)每周一 03:00 UTC 自动运行:
  查 wordpress.org 上 11 个组件的最新版,与上一个 Release 的 manifest 对比,
  **有新版才组包并发新 Release**;没变化直接退出。也可在 Actions 页手动触发
  (force 可强制重组)。
- 每个 Release 带三个资产:
  - `standard-package.tar.gz` — 整包(12 个 zip + manifest.json,平铺)
  - `manifest.json` — 组件版本清单
  - `SHA256SUMS` — 整包哈希
- 各服务器的面板「插件管理 → 下载/更新」直接拉本仓 latest Release 的整包
  (公开仓、免令牌),验 sha256 后落盘;GitHub 拉不到时自动回退到服务器本地
  直连 wp.org 现组(旧路径)。

## 组件清单(版本以 Release 的 manifest 为准)

blocksy-companion、secure-custom-fields、contact-form-7、flamingo、
fluent-smtp、wp-seopress、admin-site-enhancements、redis-cache、
complianz-gdpr、insert-headers-and-footers(WPCode)+ 主题 blocksy
+ blocksy-child(本仓源现打)。

本地手动组包:`python3 build_package.py`(产物在 `dist/`)。
