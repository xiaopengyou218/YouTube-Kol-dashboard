# YouTube KOL Dashboard 产品升级方案

## 1. 项目目标

把当前的本地工具升级为一个接近专业营销分析平台的在线产品，具备以下能力：

- 支持品牌/关键词级别的 KOL 数据采集
- 自动生成在线报告，而不仅是本地 Excel
- 提供 KOL List、Video List、AI Report、Media Plan 等页面
- 支持分享、协作、导出和历史归档
- 逐步沉淀成可复用的数据资产和分析系统

---

## 2. 当前项目现状

当前已经具备的能力：

- YouTube 数据采集
- 多关键词搜索与过滤关键词筛选
- 字幕关键词过滤
- Excel 数据底表生成
- Excel Dashboard 自动生成
- 本地 Web GUI
- macOS 本地 App 打包

当前主要局限：

- 结果主要落在本地 Excel 文件
- 没有后端数据库，无法保存历史报告
- 没有在线分享链接
- 没有多用户权限和账号体系
- 分析维度较少，仍偏“数据采集工具”
- 无法支撑更复杂的媒体投放规划

---

## 3. 对标产品的核心能力

参考目标网站，可以抽象出以下产品能力：

### 3.1 报告层

- AI Report 在线展示
- 报告 ID/分享链接
- 数据概览和完整洞察
- 原始数据导出
- 多语言支持

### 3.2 数据层

- KOL List
- Video List
- 品牌/竞品数据对比
- 长期历史数据积累

### 3.3 分析层

- KOL 等级分布
- 视频类型分析
- 功能点分析
- 使用场景分析
- 目标人群分析
- 发布时间节奏分析
- 观看量 / 点赞 / 互动率等表现分析

### 3.4 规划层

- Media Plan
- 预算估算
- 受众定向
- 频次与周期设置
- 结果预测

---

## 4. 产品定位建议

建议把这个项目定位为：

**一个面向品牌营销、KOL 运营和内容团队的 YouTube KOL Insight & Planning Platform。**

面向用户：

- KOL 运营
- 海外营销团队
- 品牌市场团队
- 代理商策略团队

核心价值：

- 更快找到值得合作的 KOL
- 更快看懂品牌与竞品的内容表现
- 更快形成投放建议和报告交付

---

## 5. MVP 范围建议

第一阶段不要一口气做完整对标站，建议先做 MVP：

### 5.1 MVP 目标

从“本地 Excel 工具”升级到“在线可查看、可分享的报告产品”。

### 5.2 MVP 必做模块

#### 模块 A：在线任务创建

- 输入关键词
- 输入过滤关键词
- 设置数量
- 开启/关闭字幕过滤
- 提交采集任务

#### 模块 B：报告中心

- 报告列表页
- 报告详情页
- 报告状态：待处理 / 处理中 / 已完成 / 失败
- 报告创建时间、关键词、数据量

#### 模块 C：在线 Dashboard

- Summary 指标
- Top 10 KOLs
- Top 10 Videos
- Like Rate 排行
- Monthly Publish Trend
- Keyword Coverage
- KOL Tier 分层

#### 模块 D：明细列表

- KOL List
- Video List
- 支持搜索、排序、筛选

#### 模块 E：导出与分享

- 导出 Excel
- 生成分享链接
- 支持只读访问

### 5.3 MVP 暂缓模块

- TikTok / Instagram 正式接入
- 复杂 AI 文案生成
- 完整 Media Plan 预测引擎
- 团队协作审批流
- 付费订阅系统

---

## 6. 功能需求清单（PRD）

### 6.1 用户角色

- Admin：系统管理
- Analyst：创建报告、查看全部结果
- Viewer：查看分享报告

### 6.2 页面结构

#### 页面 1：首页 / 报告列表

- 查看历史报告
- 查看关键词、状态、创建时间
- 新建报告按钮

#### 页面 2：创建报告

- Query
- Filter
- Count
- Caption Filter
- 平台选择（先只做 YouTube）
- 提交任务

#### 页面 3：报告详情

- 概览卡片
- Dashboard 图表区
- KOL List Tab
- Video List Tab
- 导出按钮
- 分享按钮

#### 页面 4：KOL List

- KOL 名称
- 频道链接
- 订阅数
- 总播放
- 总点赞
- Like Rate
- 最近发布时间

#### 页面 5：Video List

- 视频标题
- 视频链接
- 频道
- 发布时间
- 播放量
- 点赞量
- Like Rate

### 6.3 核心业务逻辑

- 关键词搜索拉取视频
- 过滤关键词用于标题/描述/字幕筛选
- 同频道去重，仅保留最新视频
- 频道级聚合生成 KOL 指标
- 视频级聚合生成排行榜
- 数据保存到数据库
- 页面读取数据库而非直接读 Excel

### 6.4 AI 能力（第二阶段）

- 自动生成文字洞察
- 自动总结 Top KOL 特征
- 自动总结关键词覆盖情况
- 自动给出合作建议
- 自动生成竞品对比摘要

---

## 7. 技术架构建议

### 7.1 整体架构

- Frontend：Next.js / React
- Backend API：FastAPI
- Database：PostgreSQL
- Task Queue：Celery 或 RQ
- Cache / Queue Broker：Redis
- File Storage：本地存储或 S3
- Charts：ECharts / Recharts
- Auth：Clerk / Auth.js / Supabase Auth

### 7.2 架构分层

#### 前端层

- 报告创建页面
- 报告列表页面
- 报告详情页面
- 分享页

#### 后端层

- Report API
- Task API
- Export API
- Share API
- Auth API

#### 任务层

- YouTube 抓取任务
- 字幕抓取任务
- 数据清洗任务
- Dashboard 数据计算任务
- Excel 导出任务

#### 数据层

- reports
- report_jobs
- channels
- videos
- keywords
- report_items
- exports

---

## 8. 数据表建议

### reports

- id
- title
- query
- filter_keywords
- platform
- status
- created_by
- created_at

### channels

- id
- platform_channel_id
- name
- channel_url
- subscribers
- platform
- updated_at

### videos

- id
- platform_video_id
- channel_id
- title
- video_url
- views
- likes
- published_at
- transcript_matched
- created_at

### report_videos

- report_id
- video_id

### exports

- id
- report_id
- file_type
- file_path
- created_at

---

## 9. 开发排期建议

### Phase 1：在线 MVP（4-6 周）

目标：把本地工具升级为在线报告系统

#### 第 1 周

- 搭建前后端项目骨架
- 设计数据库
- 接入登录

#### 第 2 周

- 把 YouTube 抓取脚本迁移到后端服务
- 支持创建任务和查询任务状态

#### 第 3 周

- 报告列表页
- 报告详情页
- Dashboard 在线图表

#### 第 4 周

- KOL List / Video List
- Excel 导出
- 分享链接

#### 第 5-6 周

- 体验优化
- 错误处理
- 任务重试
- 部署上线

### Phase 2：分析升级（4-8 周）

- 品牌/竞品对比
- 标签系统
- 视频分类
- 功能点/场景/目标人群分析
- AI 洞察文案

### Phase 3：Media Plan（4-8 周）

- 预算输入
- KOL 推荐逻辑
- 投放估算模型
- 结果预测页面

---

## 10. 团队配置建议

最小可行团队：

- 1 名前端
- 1 名后端
- 1 名产品/运营兼测试

更稳妥配置：

- 1 名前端
- 1 名后端
- 1 名数据/算法工程师
- 1 名产品经理
- 1 名设计师（兼职也可）

---

## 11. 主要风险

### 数据源风险

- YouTube API 配额有限
- 字幕并非所有视频都有
- TikTok / Instagram 官方 API 接入限制较高

### 产品风险

- 如果没有数据沉淀，报告价值会偏弱
- 如果没有标签体系，只能停留在基础 dashboard

### 工程风险

- 当前脚本式架构需要逐步服务化
- 前后端和任务队列需要重新拆分

---

## 12. 推荐执行策略

建议按下面顺序推进：

1. 先把现有脚本封装为后端服务
2. 再把 Excel Dashboard 迁移为网页 Dashboard
3. 再补 KOL List / Video List / 分享链接
4. 再做 AI 洞察
5. 最后再做 Media Plan

---

## 13. 下一步落地建议

如果继续推进，建议下一步直接产出这 3 个交付物：

1. 页面信息架构图
2. 数据库 Schema 初稿
3. Phase 1 的详细开发任务拆解

这 3 份出来后，项目就可以正式进入开发阶段。
