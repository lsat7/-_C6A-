# lsa_C6A_screenshots 运行截图

由 Chrome 无头模式对本地 `lsa_C6A_dashboard/index.html` 实拍生成，窗口 1440×1000，非示意图。

| 文件 | 对应路由 | 展示内容 |
|---|---|---|
| `lsa_C6A_overview.png` | `#/overview` | KPI 卡、状态构成环形图、关键洞察、学生×挑战热力矩阵、明细筛选区 |
| `lsa_C6A_student_detail.png` | `#/student/S01` | 学生 lsa（S01）的六个挑战卡片、状态、到位率、文件清单与缺失项 |
| `lsa_C6A_challenge_detail.png` | `#/challenge/C4C` | C4C 挑战全部 20 名学生的完成情况、缺失标签与文件链接 |

复现命令（在交付目录执行）：

```bash
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
"$CHROME" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --window-size=1440,1000 --virtual-time-budget=4000 \
  --screenshot="lsa_C6A_screenshots/lsa_C6A_overview.png" \
  "file:///<绝对路径>/lsa_C6A_dashboard/index.html"
```

替换 hash 为 `#/student/S01` 或 `#/challenge/C4C` 即可复现另外两张。
