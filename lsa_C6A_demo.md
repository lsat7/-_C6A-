# lsa_C6A Demo 演示脚本

> 覆盖 `challenge.json` 的 `required_deliverables` 中的 *demo*。全程 5 步，约 3 分钟，姓名统一为 `lsa`。

## 演示前准备

- 打开 `lsa_C6A_dashboard/index.html`（双击即可）
- 备好 `lsa_C6A_report.xlsx` 与 `lsa_C6A_screenshots/` 三张截图

## Step 1 · 总览一眼看清（30 秒）

**操作**：打开页面默认 `#/overview`。

**应看到**：
- 提交记录 **120**、完整 **83**、部分 **20**、缺失 **17**、完整率 **69.2%**、平均到位率 **80.8%**、缺 AI日志 **23**
- 环形图与 KPI 同色对应
- “关键洞察”给出四条结论，其中明确“缺 AI日志 23 条是最集中缺口”
- 学生×挑战热力矩阵 20 行 × 6 列，✅/⚠️/❌ 三色

**对应截图**：`lsa_C6A_screenshots/lsa_C6A_overview.png`

## Step 2 · 学生详情（40 秒）

**操作**：点击矩阵中 S01 的学生 ID，或地址栏输入 `#/student/S01`。

**应看到**：标题“学生详情 · lsa（S01）”，6 张挑战卡片；C2A 为 ❌ 缺失（方案设计、AI日志均缺），C4B/C4C/C4D/C5A 完整，C6A ⚠️ 部分（缺教学说明）；缺失文件红色删除线不可点。

**对应截图**：`lsa_C6A_screenshots/lsa_C6A_student_detail.png`

## Step 3 · 挑战详情（30 秒）

**操作**：回到总览，点击明细表挑战列的 C4C，或输入 `#/challenge/C4C`。

**应看到**：20 名学生一行一卡，完整 13 / 部分 4 / 缺失 3，完整率 65.0%；S02 标出“验证报告”缺失红色标签。

**对应截图**：`lsa_C6A_screenshots/lsa_C6A_challenge_detail.png`

## Step 4 · 筛选排序与导出（40 秒）

**操作**：
1. 在总览明细区搜索框输入 `ai-log`
2. 状态下拉选 `partial`
3. 排序切到 `到位率 ↓`
4. 点 `导出 JSON`，再点 `导出 Excel`

**应看到**：列表只剩部分提交且文件名含 ai-log 的记录；下载分别得到 `lsa_C6A_submissions.json` 与 `lsa_C6A_report.xlsx`。

## Step 5 · 数据更新闭环（40 秒）

**操作**（命令行）：

```bash
python lsa_C6A_automation.py validate
python lsa_C6A_automation.py summary
```

**应看到**：`lsa_C6A_validation.md` 报告姓名口径与命名问题数；`lsa_C6A_weekly_summary.md` 按挑战给出完整/部分/缺失与完整率表，并列出需跟进的 AI日志缺失名单。

**讲解点**：把 `--source-dir` 指向真实提交文件夹后，`scan` 会覆盖数据；网站、Excel、摘要同步更新，无需改代码——这就是 Level 4 的可持续更新。

## 演示验收清单

- [ ] 三个视图都能打开且数字与 JSON 一致
- [ ] 三张截图与现场页面一致
- [ ] 筛选/排序/分页可用
- [ ] 文件链接弹窗与下载可用
- [ ] 导出 JSON/Excel 可用
- [ ] 校验与周摘要脚本可重跑
- [ ] 全程未出现汉字姓名，姓名均为 `lsa`
