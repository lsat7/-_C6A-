# lsa_C6A 教学说明

> 面向评审者与下一期课程使用者。所有姓名统一为 `lsa`；学生以 S01–S20 区分。

## 1. 你需要什么

- 任意现代浏览器（Chrome / Edge 推荐）
- Python 3.9+（仅在重新生成数据/报表时需要）
- **不需要** npm、不需要联网、不需要数据库

## 2. 直接看结果（零安装）

1. 进入 `lsa_C6A_dashboard/`
2. 双击 `index.html`
3. 页面即打开总览；点击学生 ID 或矩阵单元格进入学生详情；点击挑战编号进入挑战详情

地址栏 hash 可直接跳转：

| 路由 | 页面 |
|---|---|
| `#/overview` | 总览仪表盘 |
| `#/student/S01` | 学生 lsa（S01）详情 |
| `#/student/S01/C4C` | 学生详情并高亮 C4C |
| `#/challenge/C4C` | C4C 挑战详情 |

## 3. 目录总览

```text
lsa_C6A_submission/
├── lsa_C6A_方案设计.md          架构、选型、数据模型
├── lsa_C6A_data/                结构化数据与口径
│   ├── config.json              全局配置（姓名、挑战、扫描正则）
│   ├── challenges.json          挑战必填项机器定义
│   ├── submissions.json         120 条结构化提交记录（权威数据）
│   ├── submissions.csv          同数据 CSV，离线 Excel 可直接打开
│   └── 数据收集说明.md           数据源、字段、洞察、局限
├── lsa_C6A_dashboard/           本地网站源码
│   ├── index.html / styles.css / app.js / data.js / README.md
├── lsa_C6A_report.xlsx          5 Sheet Excel 报表
├── lsa_C6A_generate_report.py   报表生成脚本（可重跑）
├── lsa_C6A_screenshots/         3 张实拍截图 + README
├── lsa_C6A_automation.py        数据管线：seed / scan / validate / summary / all
├── lsa_C6A_validation.md        命名与必填项校验结果
├── lsa_C6A_weekly_summary.md    自动生成的周摘要
├── lsa_C6A_demo.md              5 步演示脚本
├── lsa_C6A_教学说明.md           本文件
├── lsa_C6A_AAR.md               复盘
├── AAR.md                       独立复盘副本（用户额外要求）
├── lsa_C6A_AI日志.md             AI 使用全过程
├── lsa_C6A_拿来说明.md           库/工具/Agent 清单
└── lsa_C6A_技术文档.md           Level 4 自动化与 GitHub 说明
```

## 4. 更新数据（真实提交接入）

资料包未附真实提交物，当前 `submissions.json` 是确定性演示数据。拿到真实提交文件夹后：

```bash
# 1) 确认目录结构：文件名形如 lsa_S01_C4C_ai-log.md
# 2) 覆盖生成数据（同时刷新 dashboard/data.js）
python lsa_C6A_automation.py scan --source-dir "C:/path/to/真实提交文件夹"

# 3) 跑校验与摘要
python lsa_C6A_automation.py all

# 4) 重生成 Excel
python lsa_C6A_generate_report.py
```

刷新浏览器即可看到新数据。若想恢复演示数据，运行 `python lsa_C6A_automation.py seed`。

### 新增挑战或学生

编辑 `lsa_C6A_data/config.json`：

- 在 `challenges` 增加挑战对象（含 `title`、`required_files`、`levels`）
- 在 `students` 增加学生对象（`name` 与 `name_pinyin` 都必须为 `lsa`，`student_id` 递增）

然后重跑 `seed` 或 `scan`。网站、Excel、摘要会自动扩展，无需改前端或报表脚本。

## 5. 网站使用说明

- **总览**：顶部 KPI 给出记录数、三态计数、完整率、平均到位率、AI日志缺口；环形图与矩阵同步；“关键洞察”直接给出结论而非只堆图。
- **筛选排序**：明细区支持全文搜索、挑战筛选、状态筛选、时间/到位率排序，20 条一页。
- **学生详情**：六个挑战卡片，每张列出状态、时间、到位率、缺失项与逐文件清单。
- **挑战详情**：全部学生一行一卡，可跳回学生详情。
- **文件链接**：到位文件点击弹出元数据并下载清单；缺失文件红色删除线不可点，这就是“缺失提醒”。
- **导出**：`导出 JSON` 下载当前数据；`导出 Excel` 下载 `lsa_C6A_report.xlsx`。

## 6. Excel 使用说明

| Sheet | 看什么 |
|---|---|
| 总览 | KPI、学生×挑战矩阵、个人/挑战完整率、学生完整率条形图 |
| 按学生 | 按 S01→S20、挑战排序的 120 行详情 |
| 按挑战 | 按 C2A→C6A、学生排序的 120 行详情 |
| 时间线 | 按提交时间升序（未提交排末尾） |
| 缺失项 | 37 条有缺口记录；缺 AI日志 的单元格红底红字 |

公式引用“时间线”为唯一明细源，改明细后 KPI 与矩阵自动更新。

## 7. 重生成截图

```bash
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
BASE="<交付目录绝对路径>"
"$CHROME" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --window-size=1440,1000 --virtual-time-budget=4000 \
  --screenshot="$BASE/lsa_C6A_screenshots/lsa_C6A_overview.png" \
  "file:///$BASE/lsa_C6A_dashboard/index.html"
# 将 hash 换成 #/student/S01、#/challenge/C4C 即得另外两张
```

## 8. 常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| 页面无数据 | `data.js` 缺失或未刷新 | 重跑 `seed`/`scan`，硬刷新浏览器 |
| 点文件只下载清单 | 演示模式没有真实附件 | 接入真实目录后链接指向真实文件 |
| Excel 公式显示空白 | 未重算缓存值 | 用表格引擎打开一次并保存，或重跑生成脚本后重算 |
| 校验报告提示前缀异常 | 真实文件名不符合 `lsa_S\d\d_C\d[A-D]_` | 按命名规范重命名后重新 `scan` |
| 新增挑战后网站没显示 | 浏览器缓存了旧 `data.js` | 硬刷新（Ctrl+F5） |

## 9. 验收自查清单

- [ ] 双击 `index.html` 能看到 120 条记录、69.2% 完整率
- [ ] 三张截图与页面一致
- [ ] Excel 五个 Sheet 齐全、缺失项标红
- [ ] 所有文件名以 `lsa_C6A_` 开头（除独立 `AAR.md`）
- [ ] 全文检索无汉字姓名，`student.name` 均为 `lsa`
