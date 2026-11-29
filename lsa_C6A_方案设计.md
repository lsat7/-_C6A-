# lsa_C6A 方案设计

## 0. 姓名与命名约束

- 全部交付物文件名前缀为 `lsa_C6A_`，唯一例外是用户额外要求的独立 `AAR.md`（无姓名字段）。
- 所有数据结构中的 `student.name` / `name_pinyin` 统一为汉语拼音 **`lsa`**；用 `student_id`（S01–S20）做技术区分，**未使用任何汉字姓名**。
- 全文中不出现示例汉字姓名；示例一律写作 `lsa` 或 `lsa_S01`。

## 1. 目标拆解与权威口径

C6A 的本质是把散落提交变成“可浏览、可筛选、可追踪”的系统。资料包里存在两套口径，必须同时满足：

| 来源 | 要求 |
|---|---|
| `CHALLENGE.md` | 9 类必交文件、四级任务、五个权重维度（数据完整性25/展示25/自动化20/完成级别15/可复用15） |
| `rubric.json` / `challenge.json` | 五项评分维度（数据洞察25/可视化20/产物完整性15/AI使用20/复盘20）+ `required_deliverables` 含 *仪表盘*,*demo*,*数据*,*AI日志* |

设计决策：**以 CHALLENGE.md 的 9 类文件清单为交付骨架，以 rubric.json 的五项维度为质量验收清单**，另补 `lsa_C6A_demo.md` 覆盖 `demo`、补 `lsa_C6A_技术文档.md` 覆盖 Level 4 技术文档与 GitHub 交付形式。

数据源优先级（写进 `config.json`，全系统一致）：

1. 真实提交文件夹扫描（最高权威）
2. 群文件清单（交叉核对）
3. 聊天记录（补充，不单独定状态）

资料包未附真实提交物，因此用确定性 `seed` 生成 20×6=120 条演示数据打通全链路；`scan` 可在拿到真实目录后一键替换。这一取舍在 AAR 与数据收集说明中明确披露，避免把演示数据伪装成真实数据。

## 2. 总体架构

```text
[提交文件夹] --scan--> lsa_C6A_automation.py --seed/scan/validate/summary--+
                                                                          |
                        +---------------------+---------------------------+
                        |                     |                           |
                 submissions.json      submissions.csv              dashboard/data.js
                        |                     |                           |
              lsa_C6A_generate_report.py   (离线查看)              index.html + app.js + styles.css
                        |                                                  |
                 lsa_C6A_report.xlsx（5 Sheet）                  lsa_C6A_screenshots/（实拍）
                        +--------------------+------------------------------+
                                             |
                        文档层：方案设计 / 教学说明 / AAR / AI日志 / 拿来说明 / demo / 技术文档
```

技术选型理由：

- **纯静态 HTML+CSS+JS**：零依赖、零构建，`file://` 双击即开，评审者无需装环境；比 React/Streamlit 更符合“可独立使用”。
- **Python 标准库做数据管线**：`json/csv/re/fnmatch/pathlib/argparse` 足够完成扫描、校验、摘要，避免额外安装负担。
- **openpyxl 生成 Excel**：可写公式、条件格式、图表，且能被本机表格引擎重算校验，比手写 XML 可靠。
- **Chrome headless 截图**：真实浏览器渲染，非示意图；可与 hash 路由组合复现任意视图。

## 3. 数据模型

### 提交记录（submissions.json 单条）

```json
{"student":{"name":"lsa","name_pinyin":"lsa","student_id":"S01","cohort":"Elite20"},"challenge":"C4C","submitted_at":"2026-05-11T09:00:00+08:00","files":[{"filename":"lsa_S01_C4C_homework-solver.skill","category":"技能包","required":true,"present":true}],"status":"complete","completeness":1.0,"missing":[],"level_achieved":4,"notes":"必填项齐全，命名规范校验通过。"}
```

字段口径：`status∈{complete,partial,missing}`；`completeness=到位必填数/必填总数`；`missing` 为缺失类别列表；`level_achieved` 按 4/2/0 映射。`submitted_at` 缺失时为空字符串，前端显示 `—`。

### 挑战要求（challenges.json）

每个挑战含 `title`、`required_files[{key,label,pattern,ext,required}]`、`levels`。新增挑战只需在 `config.json` 的 `challenges` 增加一项，扫描、Excel、网站、摘要全部自动扩展，无需改代码——满足 Level 4“多课程扩展”。

## 4. 四级任务落地对照

| 级别 | 要求 | 本方案落地 |
|---|---|---|
| L1 数据收集与结构化 | 结构化条目+JSON/CSV+收集说明 | `submissions.json`、`submissions.csv`、`challenges.json`、`config.json`、`数据收集说明.md` |
| L2 Excel 报表 | 5 Sheet+条件格式+生成脚本 | `lsa_C6A_report.xlsx`（总览/按学生/按挑战/时间线/缺失项）+ `lsa_C6A_generate_report.py` |
| L3 本地网站 | 总览/学生详情/挑战详情/筛选排序/文件链接/缺失提醒 | `lsa_C6A_dashboard/` + 三张实拍截图 + `README.md` |
| L4 自动化实时更新 | 自动扫描/校验引擎/评审集成/通知系统/多课程扩展 | `lsa_C6A_automation.py` 四命令 + `lsa_C6A_validation.md` + `lsa_C6A_weekly_summary.md` + `lsa_C6A_技术文档.md` |

## 5. Excel 设计要点

- **总览**：KPI 区（记录数/完整/部分/缺失/完整率/平均到位率）+ 学生×挑战矩阵（✅/⚠️/❌，COUNTIFS 跨表引用“时间线”）+ 个人完整率 + 挑战完整率 + 学生完整率条形图。
- **按学生 / 按挑战 / 时间线**：三种排序的 120 行明细，冻结表头、自动筛选、状态色阶。
- **缺失项**：仅 37 条有缺口记录；整行按状态着色，`AI日志` 缺失单元格强制红底红字。
- 公式共 152 个，已由表格引擎重算，**0 错误**；写入 AIGC 标识。

## 6. 网站设计要点

- 三个视图由 hash 路由驱动，无后端、无 CDN。
- 总览：KPI 卡 + conic-gradient 环形图 + 热力矩阵（点击进学生详情）+ 数据洞察卡 + 可筛选排序分页明细。
- 学生详情：按挑战卡片展开全部文件，缺失文件红色删除线不可点；到位文件点击弹出元数据并可下载清单。
- 挑战详情：20 名学生一行一卡，状态、到位率、缺失标签、文件链接一应俱全。
- 导出：JSON 按钮下载当前数据；Excel 按钮直链报表。

## 7. 质量保障

- 数据层：`validate` 检查姓名口径、文件名前缀、AI日志缺失；输出 `lsa_C6A_validation.md`。
- 报表层：重算门禁 + 公式错误扫描 + AIGC 标识。
- 前端层：Chrome 无头实拍三视图，人工核对 KPI 与矩阵数值与 JSON 一致（120/83/20/17/69.2%）。
- 命名层：交付前脚本化核对全部文件名前缀。

## 8. 已知限制与改进方向

1. 演示数据非真实提交；真实目录接入后须重跑并复核。
2. 提交时间用文件 mtime 近似，权威时间戳需平台导出补充。
3. C4A 评审集成为规则化初评（必填项+命名），未做文本质量语义打分；下一版可接入 LLM 对 AI日志/AAR 做维度评分。
4. 通知系统目前生成 Markdown 周摘要，未自动发送；可接 Agent Mail 或群机器人。
5. 站点用内嵌 `data.js` 而非 fetch，规避 `file://` 跨域限制；若改用本地服务器可切换为 fetch 实时读取。
