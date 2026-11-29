# lsa_C6A 技术文档（Level 4 自动化与扩展）

> 姓名统一为 `lsa`。本文说明自动化、校验引擎、评审集成、通知、多课程扩展与 GitHub 交付。

## 1. 系统分层

```text
配置层  config.json / challenges.json
   ↓
数据层  lsa_C6A_automation.py  ── seed / scan ──> submissions.json / csv / data.js
   ↓
校验层  validate ──> lsa_C6A_validation.md
   ↓
通知层  summary  ──> lsa_C6A_weekly_summary.md
   ↓
展示层  lsa_C6A_dashboard/  +  lsa_C6A_report.xlsx  +  screenshots/
```

每一层只依赖上一层的产物，替换任一层不影响其他层。

## 2. 自动扫描（scan）

```bash
python lsa_C6A_automation.py scan --source-dir "C:/path/to/提交文件夹"
```

实现要点：
- 递归遍历目录，用 `config.json` 的 `scan.filename_regex` 匹配 `^lsa_S\d{2}_C\d[A-D]_(.+)$`。
- 学生 ID 与挑战 ID 必须在配置中存在，否则忽略（可改为记入异常报告）。
- 每个 `(student_id, challenge)` 分桶，对每个 `required_files` 用 glob 模式匹配；找不到时按 `key.ext` 兜底匹配。
- 提交时间取该桶最早文件的 mtime；无文件则 `submitted_at=None`。
- 输出覆盖 `submissions.json` / `submissions.csv` / `dashboard/data.js`，前端刷新即更新。

## 3. 校验引擎（validate）

检查三类问题：

1. **姓名口径**：`student.name` / `name_pinyin` 必须为 `lsa`；全文无汉字姓名。
2. **命名规范**：到位文件名前缀匹配 `lsa` 或 `lsa_S\d\d`。
3. **必填完整**：特别标注“缺 AI日志”的记录，因为这是 rubric 里明确的关键产出。

输出 `lsa_C6A_validation.md`，含总数、三态计数、前缀异常数、AI日志缺失数与明细列表。

## 4. C4A 评审集成（规则化初评）

当前实现的是**结构初评**，不是文本语义评分：

- `completeness = 到位必填数 / 必填总数`
- `level_achieved`：完整→4、部分→2、缺失→0
- `missing[]`：缺失类别列表，供网站与 Excel 高亮

与 rubric 五维度的映射：

| rubric 维度 | 系统字段/产物 |
|---|---|
| dataInsight 数据洞察 | 网站“关键洞察”卡、数据收集说明、周摘要结论 |
| visualization 可视化 | 环形图、热力矩阵、条形图、Excel 条件格式 |
| artifactCompleteness 产物完整性 | 9 类必交文件 + demo + 技术文档，命名核对 |
| aiUsage AI使用质量 | `lsa_C6A_AI日志.md` 六轮记录 |
| reflectionQuality 复盘质量 | `lsa_C6A_AAR.md` / `AAR.md` 含失败经验与改进措施 |

**扩展为 AI 初评**：在 `submissions.json` 增加 `quality_score` 字段，用 LLM 按五维度对 AI日志/AAR 文本打分；网站再加一列“质量分”即可，数据结构向后兼容。

## 5. 通知系统（summary）

```bash
python lsa_C6A_automation.py summary
```

生成 `lsa_C6A_weekly_summary.md`：按挑战统计完整/部分/缺失与完成率，列出缺 AI日志 的学生 ID 清单，可直接复制发群。

**接自动推送**：在 `all` 命令后调用 Agent Mail 或群机器人，把摘要作为 Markdown 发送；需在宿主侧授权，本交付物未包含外发动作。

## 6. 多课程扩展

只改 `config.json`，不改代码：

- 新增挑战：在 `challenges` 加对象，含 `title`、`required_files[]`、`levels[]`。
- 新增学生：在 `students` 加对象，`name` 与 `name_pinyin` 必须仍为 `lsa`，`student_id` 递增。
- 换课程：复制 `config.json` 改 `challenge_id` 与目录名，重跑 `seed/scan`。

网站从 `records` 动态推导挑战与学生列表（见 `app.js` 的 `CHALLENGES` / `STUDENTS`），无需硬编码；Excel 脚本从 `config.json` 读挑战列表生成矩阵列。

## 7. 本地仓库与 GitHub

交付物已按单目录组织，可直接初始化并推送：

```bash
cd lsa_C6A_submission
git init
git config user.name "lsa"
git config user.email "lsa@example.com"
git add .
git commit -m "C6A submission dashboard by lsa"
git remote add origin https://github.com/<你的账号>/c6a-submission-dashboard.git
git push -u origin main
```

建议 `.gitignore`：

```text
.lsa_C6A_report.ref/
__pycache__/
*.pyc
```

说明：本环境未配置 GitHub 凭据，因此**未创建远程仓库**；本地仓库已初始化并完成首次提交（`8b69035 C6A submission dashboard by lsa`），以上命令即为“GitHub repo”交付形式的落地方式。

## 8. 重算与合规

Excel 生成后必须：

```bash
python <skill>/scripts/recalc.py lsa_C6A_report.xlsx 60
python <skill>/scripts/aigc_label.py lsa_C6A_report.xlsx --platform WORKBUDDY
```

否则 openpyxl 写入的公式没有缓存值，多数预览器显示空白；AIGC 标识属于合规要求，不可省略。本次结果：`status=success, total_errors=0` 与 `status=labeled`。

## 9. 性能与边界

- 120 条记录、5 个 Sheet、152 个公式，生成与重算均在秒级完成。
- 若扩展到 20 人 × 30 挑战 = 600 条，Excel 明细行与矩阵列自动扩展，网站分页保持 20 条/页。
- 文件名正则目前只接受 `lsa_S\d\d_` 前缀；其他命名会在扫描时被忽略并在校验中体现。这是刻意的严格口径，避免脏数据混入。
