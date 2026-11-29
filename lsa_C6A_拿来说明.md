# lsa_C6A 拿来说明

> 用了哪些库、工具、Agent，以及为什么拿它们。姓名统一为 `lsa`。

## 1. 核心 Agent

| 工具 | 用途 | 为什么拿它 |
|---|---|---|
| WorkBuddy Coding Agent（Claude Opus 系列） | 读题、建模、写数据管线、写网站、写文档、多轮修正 | 一个 Agent 贯穿数据工程+前端+文档，符合 C6A“1 人 = 10 人的 AI 杠杆” |
| WorkBuddy `workbuddy-pdf` | 提取 `materials/C6A.pdf` 文字并与 CHALLENGE.md 比对 | 官方 PDF 读取链路，避免自己拼解析脚本；确认 PDF 与 md 内容一致 |
| WorkBuddy `workbuddy-sheetagent` / `workbuddy-sheet-generation` | 决定 Excel 从零生成路径，提供建表准则、重算脚本、AIGC 标识脚本 | 保证公式可重算、格式合规，不是随便写个 xlsx |
| WorkBuddy 任务管理 | 拆解 6 个阶段任务并跟踪状态 | 复杂多步交付，避免漏项 |

## 2. Python 标准库（无额外依赖）

| 模块 | 用在 |
|---|---|
| `json` | 读写 `submissions.json`、`config.json`、`challenges.json`、生成 `data.js` |
| `csv` | 生成 `submissions.csv`（`utf-8-sig`，Excel 直接打开不乱码） |
| `re` / `fnmatch` | 文件名正则校验、必填项 glob 匹配 |
| `pathlib` | 跨平台路径处理 |
| `argparse` | `seed` / `scan` / `validate` / `summary` / `all` 命令入口 |
| `collections.Counter/defaultdict` | 状态统计、扫描分桶 |
| `datetime` | 确定性提交时间生成与排序 |

**没有用 pandas**：本项目字段固定、只有 120 行，标准库足够，少一个依赖就多一分可独立运行性。

## 3. 第三方库

| 库 | 版本要求 | 用途 | 备注 |
|---|---|---|---|
| `openpyxl` | >=3.1.0 | 生成 5 Sheet Excel、COUNTIFS 公式、条件格式、条形图 | 建表脚本做了幂等兜底：缺失才 `pip install`，不每次重装 |

## 4. 前端

| 技术 | 用途 | 为什么拿它 |
|---|---|---|
| HTML5 | 三视图骨架 | 零构建 |
| CSS3（原生变量、grid、flex、conic-gradient） | 浅色主题、响应式、环形图 | 不引 Tailwind CDN，断网也能看；效果与推荐技术栈等价 |
| 原生 JavaScript（ES6+） | hash 路由、筛选排序、分页、弹窗、Blob 下载 | 不引框架，双击 `file://` 即可运行 |
| `window.DASHBOARD_DATA`（内嵌 data.js） | 数据注入 | 规避 `file://` 下 fetch 本地 JSON 的同源限制 |

## 5. 系统工具

| 工具 | 用途 | 命令要点 |
|---|---|---|
| Google Chrome（系统已安装） | 无头实拍三张截图 | `--headless=new --disable-gpu --no-sandbox --window-size=1440,1000 --virtual-time-budget=4000 --screenshot=...` |
| 表格引擎（editor_sdk，经 WorkBuddy 脚本调用） | 重算 Excel 公式并注入缓存值 | `recalc.py <xlsx> 60`，结果 `status=success, total_errors=0` |
| AIGC 标识脚本 | 写入 GB 45438-2025 隐式标识 | `aigc_label.py <xlsx> --platform WORKBUDDY` |

## 6. 明确没有用的东西

- **没有用 React / Vue / Streamlit**：评审者不需要装 Node 或 Python 服务。
- **没有用外部 CDN**：所有样式脚本本地化。
- **没有用真实学生姓名或隐私数据**：全部姓名为 `lsa`，学生用 S01–S20 标识。
- **没有把演示数据冒充真实提交**：在四处文档中显式标注。
- **没有用截图工具伪造图片**：三张 PNG 均为真实浏览器渲染。

## 7. 复用建议

下一期课程只需：

1. 改 `lsa_C6A_data/config.json` 的 `challenges` / `students`；
2. 跑 `python lsa_C6A_automation.py scan --source-dir <真实目录>`；
3. 跑 `python lsa_C6A_generate_report.py`；
4. 刷新网站、重拍截图。

所有工具链保持不变。若要把 Agent 换成 OpenClaw / Claude Code / Cursor，只需把“读题→建模→生成→验证”的 prompt 链迁移过去，交付结构不用改。
