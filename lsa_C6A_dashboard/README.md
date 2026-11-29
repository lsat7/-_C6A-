# lsa_C6A_dashboard 部署说明

零依赖静态站点，**双击 `index.html` 即可运行**，不需要 npm、不需要本地服务器、不需要联网。

## 文件

| 文件 | 作用 |
|---|---|
| `index.html` | 页面骨架：总览 / 学生详情 / 挑战详情三个视图 |
| `styles.css` | 全部样式（响应式、浅色主题） |
| `app.js` | 路由、KPI、热力矩阵、筛选排序、分页、文件链接、导出 |
| `data.js` | 由 `lsa_C6A_automation.py` 生成的 `window.DASHBOARD_DATA` |

## 运行

```text
双击 index.html
```

推荐 Chrome / Edge。地址栏 hash 即路由：

- `#/overview` 总览
- `#/student/S01` 学生详情
- `#/student/S01/C4C` 学生详情并高亮某挑战
- `#/challenge/C4C` 挑战详情

## 更新数据

```bash
python lsa_C6A_automation.py scan --source-dir <真实提交文件夹>
```

脚本会重写 `lsa_C6A_data/submissions.json`、`submissions.csv` 与本目录 `data.js`；刷新页面即可看到新数据，无需改前端代码。

## 功能对照

- 总览页：KPI 卡 + 环形图 + 学生×挑战热力矩阵 + 学生完整率条形图
- 学生详情页：点击学生名/矩阵单元格进入，列出该生全部挑战与文件
- 挑战详情页：点击挑战编号进入，列出全部学生完成情况
- 筛选/排序：搜索框 + 挑战 + 状态 + 时间/到位率排序
- 文件链接：点击到位文件名弹出元数据并可下载清单；缺失文件红色删除线不可点
- 缺失提醒：缺失项红色标签，总览矩阵 ⚠️/❌ 高亮，Excel 缺失项 Sheet 标红
- 导出：JSON 按钮导出当前数据；Excel 按钮下载 `lsa_C6A_report.xlsx`
