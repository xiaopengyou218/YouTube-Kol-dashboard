# YouTube KOL Dashboard 信息架构与页面草图

## 1. 目标

这份文档用于定义产品的：

- 页面层级
- 导航结构
- 用户访问路径
- 每个页面的核心模块
- MVP 阶段推荐实现范围

目标是把当前本地工具升级为可在线访问、可分享、可持续沉淀数据的报告产品。

---

## 2. 产品结构总览

建议采用左侧主导航 + 顶部操作区的产品结构。

### 主导航

1. Dashboard
2. Reports
3. KOL List
4. Video List
5. Media Plan
6. Exports
7. Settings

### 顶部通用区域

- 全局搜索
- 当前品牌 / 项目切换
- 日期范围筛选
- 用户头像 / 账户菜单
- 导出按钮
- 分享按钮

---

## 3. 站点地图

```mermaid
flowchart TD
    A["Login / Landing"] --> B["Dashboard"]
    A --> C["Reports"]
    C --> C1["Create Report"]
    C --> C2["Report Detail"]
    C2 --> C21["Overview Tab"]
    C2 --> C22["KOL List Tab"]
    C2 --> C23["Video List Tab"]
    C2 --> C24["AI Insight Tab"]
    B --> D["KOL List"]
    B --> E["Video List"]
    B --> F["Media Plan"]
    B --> G["Exports"]
    B --> H["Settings"]
    C2 --> I["Share Report Page"]
```

---

## 4. 用户路径

### 路径 A：创建一份新报告

1. 进入 `Reports`
2. 点击 `Create Report`
3. 输入关键词、过滤词、数量、字幕筛选
4. 提交任务
5. 系统进入处理中状态
6. 处理完成后跳转到 `Report Detail`
7. 用户查看 Dashboard、KOL、视频明细
8. 用户导出 Excel 或分享报告

### 路径 B：查看历史报告

1. 进入 `Reports`
2. 查看已有报告列表
3. 通过关键词 / 品牌 / 时间 / 状态筛选
4. 进入某份报告详情
5. 查看图表、榜单和洞察

### 路径 C：寻找可合作 KOL

1. 进入 `KOL List`
2. 按播放量、订阅量、点赞率筛选
3. 查看频道主页链接
4. 加入候选列表或导出

### 路径 D：内容策略分析

1. 进入 `Video List`
2. 按关键词、发布时间、表现排序
3. 查看高热视频
4. 总结内容方向

### 路径 E：投放规划

1. 进入 `Media Plan`
2. 输入预算、人群和投放条件
3. 系统输出预计表现和建议

---

## 5. 页面信息架构

## 5.1 Dashboard

### 页面目标

给管理者或运营者一个全局概览。

### 页面模块

1. 顶部筛选条
- 品牌 / 项目
- 日期范围
- 平台
- 关键词

2. Summary 指标卡
- Total Videos
- Total KOLs
- Total Views
- Total Likes
- Avg Like Rate

3. 趋势区
- Monthly Publish Trend
- Views Trend
- Engagement Trend

4. 榜单区
- Top 10 KOLs by Views
- Top 10 KOLs by Like Rate
- Top 10 Videos by Views
- Top 10 Videos by Like Rate

5. 结构分析区
- KOL Tier
- Keyword Coverage
- 发布频次分布

6. 快捷操作区
- Create Report
- Export
- Share

### 页面草图

```text
+--------------------------------------------------------------+
| Filters: Brand | Date | Platform | Query              Share |
+--------------------------------------------------------------+
| Card | Card | Card | Card | Card                              |
+--------------------------------------------------------------+
| Monthly Trend                 | Views / Likes Trend           |
+--------------------------------------------------------------+
| Top KOLs by Views             | Top Videos by Views           |
+--------------------------------------------------------------+
| Top KOLs by Like Rate         | Top Videos by Like Rate       |
+--------------------------------------------------------------+
| KOL Tier Distribution         | Keyword Coverage              |
+--------------------------------------------------------------+
```

---

## 5.2 Reports

### 页面目标

展示所有历史报告，并支持新建与管理。

### 页面模块

1. 列表筛选
- Query
- Brand
- Status
- Date

2. 报告表格
- Title
- Query
- Status
- Created At
- Updated At
- Owner
- Actions

3. 操作
- Create Report
- Duplicate
- Delete
- Open

### 页面草图

```text
+--------------------------------------------------------------+
| Reports                                              + Create |
+--------------------------------------------------------------+
| Filter bar: Query | Status | Date | Owner                   |
+--------------------------------------------------------------+
| Title | Query | Status | Created At | Owner | Actions       |
|--------------------------------------------------------------|
| Exoskeleton Q1 Report  | ...                                |
| Hypershell Search      | ...                                |
+--------------------------------------------------------------+
```

---

## 5.3 Create Report

### 页面目标

把当前 GUI 表单升级成正式产品页面。

### 页面模块

1. 基础参数
- Query
- Filter Keywords
- Count
- Caption Filter

2. 高级设置
- Platform
- Date Range
- Region
- Sort Mode

3. 输出设置
- Report Title
- Save as Template

4. 提交结果
- Start Collection

### 页面草图

```text
+--------------------------------------------------------------+
| Create Report                                                |
+--------------------------------------------------------------+
| Query                                                        |
| Filter Keywords                                              |
| Count         Caption Filter                                 |
| Platform      Date Range                                     |
| Region        Sort Mode                                      |
| Report Title                                                 |
| [ Start Collection ]                                         |
+--------------------------------------------------------------+
```

---

## 5.4 Report Detail

### 页面目标

这是产品的核心页面，替代当前 Excel Dashboard。

### 页面结构

1. 顶部信息栏
- Report Title
- Query
- Status
- Created Time
- Export
- Share

2. Tabs
- Overview
- KOL List
- Video List
- AI Insight
- Raw Data

### Overview Tab 模块

- Summary cards
- Trends
- Top KOLs
- Top Videos
- Keyword Coverage
- KOL Tier

### 页面草图

```text
+--------------------------------------------------------------+
| Report Title                             Export | Share      |
| Query / Status / Time                                       |
+--------------------------------------------------------------+
| Overview | KOL List | Video List | AI Insight | Raw Data    |
+--------------------------------------------------------------+
| Cards                                                        |
| Charts                                                       |
| Rankings                                                     |
+--------------------------------------------------------------+
```

---

## 5.5 KOL List

### 页面目标

提供可操作的 KOL 名单，而不仅是排行。

### 表格字段建议

- KOL Name
- Channel URL
- Subscribers
- Total Views
- Total Likes
- Like Rate
- Latest Publish Time
- Matched Query Count
- Notes

### 页面模块

1. 筛选器
- 订阅量范围
- 播放量范围
- Like Rate
- Keyword

2. 表格

3. 批量操作
- Export Selected
- Copy URLs
- Add to shortlist

---

## 5.6 Video List

### 页面目标

提供可复盘的视频库。

### 表格字段建议

- Video Title
- Video URL
- Channel
- Published At
- Views
- Likes
- Like Rate
- Matched Keyword
- Transcript Match

### 页面模块

1. 筛选器
- Date
- Views
- Likes
- Keyword
- Transcript matched only

2. 表格

3. 排序
- By Views
- By Likes
- By Like Rate
- By Publish Time

---

## 5.7 Media Plan

### 页面目标

从“分析结果”走向“投放决策”。

### MVP 版本建议

先做轻量版，不直接做复杂算法。

### 输入项

- Campaign Goal
- Budget
- Audience Region
- Gender
- Age Range
- Content Type
- Frequency

### 输出项

- Recommended KOL tiers
- Suggested KOL count
- Estimated total views
- Estimated engagement range
- Suggested content mix

### 页面草图

```text
+--------------------------------------------------------------+
| Media Plan                                                   |
+--------------------------------------------------------------+
| Goal                                                         |
| Budget                                                       |
| Region        Gender        Age                              |
| Content Type  Frequency                                      |
| [ Generate Plan ]                                            |
+--------------------------------------------------------------+
| Recommended Strategy                                         |
| Estimated Results                                            |
| Suggested KOL Mix                                            |
+--------------------------------------------------------------+
```

---

## 5.8 Exports

### 页面目标

统一管理导出的 Excel、CSV、PDF。

### 页面模块

- Export history
- File type
- Report source
- Created at
- Download

---

## 5.9 Settings

### 页面目标

管理系统配置。

### 页面模块

- API key settings
- Platform settings
- User preferences
- Language
- Export defaults

---

## 6. MVP 推荐导航结构

MVP 阶段建议只保留：

1. Dashboard
2. Reports
3. KOL List
4. Video List
5. Settings

暂时不放入主导航：

- Media Plan
- Exports

这两个可以先作为二级功能或后续版本上线。

---

## 7. 页面优先级建议

### P0

- Create Report
- Reports
- Report Detail
- Online Dashboard

### P1

- KOL List
- Video List
- Share Report
- Export

### P2

- AI Insight
- Media Plan
- Team collaboration

---

## 8. 设计风格建议

建议延续当前你已经喜欢的方向，但升级成更产品化的版本：

- 整体参考 Notion 的清爽感
- 图表区域更偏 Stripe / Linear 风格
- 左侧导航固定
- 卡片间距充足
- 图表与表格统一圆角和边框
- 颜色克制，以灰、黑、白、蓝为主

---

## 9. 下一步建议

基于这份信息架构，下一步最适合继续产出：

1. 页面字段级 PRD
2. 数据库 Schema 初稿
3. 前后端开发任务拆解

建议优先顺序：

1. 先定数据库 Schema
2. 再定 Report Detail 页的数据接口
3. 再开做前端页面
