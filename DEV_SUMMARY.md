# YouTube KOL Collector 开发总结

> 适用对象：同事/朋友分享与项目交接

## 目标
- 自动化获取 YouTube KOL 视频数据（播放量、点赞量、发布时间、订阅数等）。
- 生成带格式的 Excel（含 Dashboard 仪表盘）。
- 提供非 CLI 的友好 GUI（浏览器界面 + macOS App）。
- 支持多关键词、字幕过滤、去重等业务需求。

---

## 主要功能

### 1) 数据采集
- 通过 **YouTube Data API v3** 抓取公开视频数据。
- 支持多关键词搜索（逗号分隔）。
- 支持“过滤关键词”逻辑：
  - 不勾选字幕过滤：匹配标题/简介/频道名。
  - 勾选字幕过滤：匹配字幕内容（可覆盖“标题不包含但视频里提到”的场景）。

### 2) Excel 输出
- 自动生成两份文件：
  - `dashboard_关键词_日期时间.xlsx`（含 Dashboard）
  - `database_关键词_日期时间.xlsx`（仅数据清单）
- 表格统一样式：边框、行距/列距、表头彩色、锁定第一列。
- Dashboard 内 KOL / Video Title 均带 **可点击超链接**。
- 鼠标悬停可显示 URL 提示（tooltip）。

### 3) Dashboard 仪表盘
- Summary（总视频数、总 KOL 数、总播放/点赞、平均点赞率）
- Top 10 KOLs by Views
- Top 10 KOLs by Like Rate
- Top 10 Videos by Views
- Top 10 Videos by Like Rate
- 月度发布趋势折线图
- KOL 订阅量分层柱状图
- Keyword Coverage（动态关键词覆盖）

### 4) GUI 界面
- 浏览器 GUI（Notion 风格布局）
- 显示当前端口、输出文件、数据库文件、最新生成文件
- 一键停止服务
- 帮助说明内嵌
- 自动切换端口（若 5177 被占用）

### 5) macOS App
- 双击 `.app` 即可启动 GUI
- 自动检测并安装依赖
- 缺少 API Key 会弹窗提示
- 首次运行自动打开 Help 文档
- 网络检测 + API 配额提示

---

## 文件结构
```
skillwithSpreadSheet/
  ├─ scripts/
  │   ├─ fetch_youtube_hypershell.py
  │   ├─ youtube_gui.py
  │   └─ bootstrap.py
  ├─ dist/
  │   └─ YouTubeKOLCollector.app
  ├─ requirements.txt
  ├─ Install_Dependencies.command
  ├─ Start_YouTube_KOL_Collector.command
  ├─ Create_Desktop_Shortcut.command
  ├─ HELP.md
  ├─ .yt_api_key.example
  └─ (输出文件)
```

---

## 使用方式（简版）
1. 在项目根目录放 `.yt_api_key`（内容仅一行 API Key）。
2. 双击 `dist/YouTubeKOLCollector.app`。
3. 在 GUI 中输入关键词、过滤关键词、数量即可运行。

---

## 解决过的问题
- YouTube 页面对非浏览器抓取限制 → 使用官方 API。
- CLI 与 .app 环境不一致 → 固定使用 `/usr/bin/python3`。
- 端口冲突 → 自动选择空闲端口。
- Dashboard 超链接、Tooltip 和样式统一。
- 输出文件名统一加日期时间，且自动生成 database / dashboard 文件对。

---

## 交付给朋友的方法
- 打包：`YouTubeKOLCollector_Package.zip`
- 朋友解压后：放 `.yt_api_key` → 双击 `.app` 即可。

---

## 后续可扩展方向
- 支持 Instagram / TikTok（需官方 API 权限）
- 增加更多分析指标（比如评论数/互动率）
- 增加数据对比（多次运行趋势对比）
- 增加自动化定时任务

---

**负责人**：Charles
**项目日期**：2026-02-05
