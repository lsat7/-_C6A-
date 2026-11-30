# lsa_C6A 提交数据仪表盘 · 使用说明与入口

> 交付主体：可浏览、可筛选、可追踪的提交数据仪表盘。
> 打开方式：双击 `lsa_C6A_dashboard/index.html` 即可（纯静态、零依赖、无需服务器）。
> 姓名口径全文统一为 `lsa`，学生用 `S01`–`S20` 技术 ID 区分。

## 1. 入口

| 产物 | 路径 | 用途 |
|---|---|---|
| 仪表盘网站 | `lsa_C6A_dashboard/index.html` | 三视图浏览：总览 / 挑战详情 / 学生详情 |
| 数据（网站用） | `lsa_C6A_dashboard/data.js` | `window.DASHBOARD_DATA`，双击即开 |
| 数据（原始） | `lsa_C6A_data/submissions.json`、`submissions.csv` | 120 条提交记录，UTF-8-SIG 便于 Excel 打开 |
| 数据字典 | `lsa_C6A_data/config.json`、`challenges.json` | 6 个挑战必填项定义与字段口径 |
| Excel 报表 | `lsa_C6A_report.xlsx` | 5 个 Sheet，152 个公式经表格引擎重算，0 错误 |
| 截图 | `lsa_C6A_screenshots/` | 三视图 Chrome 实拍，供快速核对 |
| 自动化 | `lsa_C6A_automation.py`、`lsa_C6A_generate_report.py` | seed / scan / validate / summary / all + 重建 Excel |

## 2. 三个视图能看什么

1. **总览**：整体完成率、平均到位率、缺件 Top、6 个挑战完成率对比、提交状态分布。
2. **挑战详情**：单个挑战的必填项到位矩阵、缺失明细、待跟进学生清单。
3. **学生详情**：单个学生 6 个挑战的提交状态、缺件项、时间线。

交互：hash 路由（可直接分享 `#/challenge/xxx`）、状态筛选、按到位率排序、分页、文件链接弹窗、CSV 导出。

## 3. 数据口径与透明性

- 当前为**确定性演示数据**（无随机数，`seed` 可复现）。资料包未附带真实提交文件夹，因此不声称其为真实提交记录。
- 权威来源顺序写在 `lsa_C6A_data/config.json`：提交文件夹 > 群文件 > 聊天记录。
- 演示数据在四处披露：`config.json` 数据说明、`lsa_C6A_data/数据收集说明.md`、网站总览洞察卡、`AAR.md`。
- 换成真实数据只需跑 `python lsa_C6A_automation.py scan`，网站与 Excel 代码不用改。

## 4. 复现

```bash
python lsa_C6A_automation.py seed      # 重建演示数据
python lsa_C6A_automation.py all       # 校验 + 周摘要
python lsa_C6A_generate_report.py      # 重建 Excel
```

详见 `lsa_C6A_技术文档.md`、`lsa_C6A_方案设计.md`、`lsa_C6A_demo.md`。
