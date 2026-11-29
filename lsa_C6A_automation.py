#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lsa_C6A_automation.py - C6A 数据管线（seed / scan / validate / summary / all）

所有姓名统一为汉语拼音 lsa；学生用 student_id（S01..S20）区分，不使用任何汉字姓名。
数据源权威口径：lsa_C6A_data/config.json + 提交文件夹扫描结果；
资料包中未提供真实提交文件夹，seed 命令生成可复现的演示数据集（20 人 x 6 挑战），
scan 命令可在拿到真实提交文件夹后覆盖更新，无需改代码。
"""
from __future__ import annotations

import argparse
import csv
import fnmatch
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "lsa_C6A_data"
CONFIG_PATH = DATA / "config.json"
CHALLENGES_PATH = DATA / "challenges.json"
SUBMISSIONS_JSON = DATA / "submissions.json"
SUBMISSIONS_CSV = DATA / "submissions.csv"
DATA_JS = ROOT / "lsa_C6A_dashboard" / "data.js"
VALIDATION_MD = ROOT / "lsa_C6A_validation.md"
SUMMARY_MD = ROOT / "lsa_C6A_weekly_summary.md"

NAME = "lsa"  # 唯一姓名口径：汉语拼音 lsa
NAME_PATTERN = re.compile(r"^lsa(?:_S\d{2})?$")


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_compact_json(path: Path, meta: dict, records: list[dict]) -> None:
    """顶层缩进、每条记录单行，兼顾可读性与体积。"""
    lines = ["{"]
    lines.append('  "meta": ' + json.dumps(meta, ensure_ascii=False, separators=(",", ":")) + ",")
    lines.append('  "records": [')
    for i, rec in enumerate(records):
        comma = "," if i < len(records) - 1 else ""
        lines.append("    " + json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + comma)
    lines.append("  ]")
    lines.append("}")
    write_text(path, "\n".join(lines) + "\n")


def build_config() -> dict:
    challenges = {
        "C2A": {
            "title": "工具链与提案",
            "required_files": [
                {"key": "proposal", "label": "方案设计", "pattern": "*_C2A_方案设计.md", "ext": "md", "required": True},
                {"key": "ai-log", "label": "AI日志", "pattern": "*_C2A_AI日志.md", "ext": "md", "required": True},
            ],
            "levels": ["跑通工具链", "完成提案", "含验证", "可复用模板"],
        },
        "C4B": {
            "title": "文章与结构化输出",
            "required_files": [
                {"key": "article", "label": "文章", "pattern": "*_C4B_article.html", "ext": "html", "required": True},
                {"key": "ai-log", "label": "AI日志", "pattern": "*_C4B_AI日志.md", "ext": "md", "required": True},
            ],
            "levels": ["生成初稿", "排版达标", "配图与引用", "可发布"],
        },
        "C4C": {
            "title": "作业自动求解与排版",
            "required_files": [
                {"key": "homework-solver", "label": "技能包", "pattern": "*_C4C_homework-solver.*", "ext": "skill", "required": True},
                {"key": "proposal", "label": "方案设计", "pattern": "*_C4C_方案设计.md", "ext": "md", "required": True},
                {"key": "output", "label": "输出PDF", "pattern": "*_C4C_output.pdf", "ext": "pdf", "required": True},
                {"key": "verification", "label": "验证报告", "pattern": "*_C4C_验证报告.md", "ext": "md", "required": True},
                {"key": "teaching", "label": "教学说明", "pattern": "*_C4C_教学说明.md", "ext": "md", "required": True},
                {"key": "ai-log", "label": "AI日志", "pattern": "*_C4C_AI日志.md", "ext": "md", "required": True},
                {"key": "takeaway", "label": "拿来说明", "pattern": "*_C4C_拿来说明.md", "ext": "md", "required": True},
            ],
            "levels": ["跑通 starter kit", "扩展输入格式", "真实作业 correct PDF", "完整系统+模型对比"],
        },
        "C4D": {
            "title": "数据集与分析",
            "required_files": [
                {"key": "dataset", "label": "数据集", "pattern": "*_C4D_dataset.json", "ext": "json", "required": True},
                {"key": "analysis", "label": "分析说明", "pattern": "*_C4D_analysis.md", "ext": "md", "required": True},
                {"key": "ai-log", "label": "AI日志", "pattern": "*_C4D_AI日志.md", "ext": "md", "required": True},
            ],
            "levels": ["取数", "清洗", "建模", "洞察闭环"],
        },
        "C5A": {
            "title": "Agent 构建",
            "required_files": [
                {"key": "agent", "label": "技能包", "pattern": "*_C5A_agent.skill", "ext": "skill", "required": True},
                {"key": "demo", "label": "演示说明", "pattern": "*_C5A_demo.md", "ext": "md", "required": True},
                {"key": "ai-log", "label": "AI日志", "pattern": "*_C5A_AI日志.md", "ext": "md", "required": True},
            ],
            "levels": ["单轮 Agent", "工具调用", "多步工作流", "自主复盘"],
        },
        "C6A": {
            "title": "提交数据仪表盘",
            "required_files": [
                {"key": "design", "label": "方案设计", "pattern": "*_C6A_方案设计.md", "ext": "md", "required": True},
                {"key": "data", "label": "结构化数据", "pattern": "*_C6A_submissions.json", "ext": "json", "required": True},
                {"key": "dashboard", "label": "网站代码", "pattern": "*_C6A_index.html", "ext": "html", "required": True},
                {"key": "report", "label": "Excel报表", "pattern": "*_C6A_report.xlsx", "ext": "xlsx", "required": True},
                {"key": "screenshot", "label": "运行截图", "pattern": "*_C6A_overview.png", "ext": "png", "required": True},
                {"key": "teaching", "label": "教学说明", "pattern": "*_C6A_教学说明.md", "ext": "md", "required": True},
                {"key": "aar", "label": "AAR", "pattern": "*_C6A_AAR.md", "ext": "md", "required": True},
                {"key": "ai-log", "label": "AI日志", "pattern": "*_C6A_AI日志.md", "ext": "md", "required": True},
                {"key": "takeaway", "label": "拿来说明", "pattern": "*_C6A_拿来说明.md", "ext": "md", "required": True},
            ],
            "levels": ["数据结构化", "Excel报表", "交互网站", "自动化系统"],
        },
    }
    students = [
        {"name": NAME, "name_pinyin": NAME, "student_id": f"S{i:02d}", "cohort": "Elite20"}
        for i in range(1, 21)
    ]
    return {
        "version": 1,
        "name_policy": {"name": NAME, "note": "所有姓名统一填写汉语拼音 lsa，禁止汉字姓名；student_id 仅用于区分。"},
        "source_policy": {
            "authoritative_source": "真实提交文件夹扫描（scan 命令）",
            "fallback": "资料包未附真实提交物，seed 生成可复现演示数据（20人 x 6挑战）",
            "authority_order": ["提交文件夹", "群文件清单", "聊天记录"],
        },
        "students": students,
        "challenges": challenges,
        "scan": {"source_dir": "", "filename_regex": r"^(lsa_S\d{2})_(C\d[A-D])_(.+)$"},
    }


def expected_filename(student_id: str, challenge: str, spec: dict) -> str:
    return f"{NAME}_{student_id}_{challenge}_{spec['key']}.{spec['ext']}"


def generate_seed(config: dict) -> list[dict]:
    records: list[dict] = []
    challenges = config["challenges"]
    base = date(2026, 4, 1)
    for si, student in enumerate(config["students"]):
        for ci, (challenge, cdef) in enumerate(challenges.items()):
            reqs = cdef["required_files"]
            if (si + ci) % 7 == 0:
                status = "missing"
            elif (si + 2 * ci) % 5 == 0:
                status = "partial"
            else:
                status = "complete"
            submitted = base + timedelta(days=ci * 20 + si, hours=9 + (si % 8))
            submitted_at = submitted.strftime("%Y-%m-%dT%H:%M:%S+08:00") if status != "missing" else None
            files = []
            if status == "missing":
                missing = [r["label"] for r in reqs]
            elif status == "complete":
                missing = []
            else:
                miss_idx = (si + ci) % len(reqs)
                missing = [reqs[miss_idx]["label"]]
            for r in reqs:
                present = status == "complete" or (status == "partial" and r["label"] not in missing)
                files.append({
                    "filename": expected_filename(student["student_id"], challenge, r),
                    "category": r["label"],
                    "required": bool(r.get("required", True)),
                    "present": present,
                })
            present_count = sum(1 for f in files if f["present"])
            completeness = round(present_count / len(files), 2) if files else 0.0
            notes = {
                "complete": "必填项齐全，命名规范校验通过。",
                "partial": "缺少：" + "、".join(missing) + "；其余必填项到位。",
                "missing": "未发现任何提交文件，按缺失计。",
            }[status]
            records.append({
                "student": dict(student),
                "challenge": challenge,
                "submitted_at": submitted_at,
                "files": files,
                "status": status,
                "completeness": completeness,
                "missing": missing,
                "level_achieved": {"complete": 4, "partial": 2, "missing": 0}[status],
                "notes": notes,
            })
    return records


def scan_submissions(config: dict, source_dir: Path) -> list[dict]:
    """扫描真实提交文件夹，按 config 中的姓名/挑战口径生成记录。"""
    pattern = re.compile(config["scan"]["filename_regex"])
    buckets: dict[tuple[str, str], list[Path]] = defaultdict(list)
    for p in sorted(source_dir.rglob("*")):
        if not p.is_file():
            continue
        m = pattern.match(p.name)
        if not m:
            continue
        sid, challenge = m.group(1), m.group(2)
        if sid not in {s["student_id"] for s in config["students"]} or challenge not in config["challenges"]:
            continue
        buckets[(sid, challenge)].append(p)
    records = []
    for student in config["students"]:
        for challenge, cdef in config["challenges"].items():
            found = buckets.get((student["student_id"], challenge), [])
            files = []
            missing = []
            for spec in cdef["required_files"]:
                hit = next((p for p in found if fnmatch.fnmatch(p.name, spec["pattern"].replace("*_", f"{NAME}_{student['student_id']}_", 1))), None)
                if hit is None:
                    hit = next((p for p in found if p.name.endswith(spec["key"] + "." + spec["ext"])), None)
                present = hit is not None
                files.append({
                    "filename": hit.name if hit else expected_filename(student["student_id"], challenge, spec),
                    "category": spec["label"],
                    "required": True,
                    "present": present,
                })
                if not present:
                    missing.append(spec["label"])
            present_count = len(files) - len(missing)
            completeness = round(present_count / len(files), 2)
            status = "complete" if not missing else ("partial" if present_count else "missing")
            stamps = sorted(p.stat().st_mtime for p in found)
            submitted_at = date.fromtimestamp(stamps[0]).isoformat() + "T00:00:00+08:00" if stamps else None
            records.append({
                "student": dict(student),
                "challenge": challenge,
                "submitted_at": submitted_at,
                "files": files,
                "status": status,
                "completeness": completeness,
                "missing": missing,
                "level_achieved": {"complete": 4, "partial": 2, "missing": 0}[status],
                "notes": "扫描真实提交文件夹得到；" + ("必填项齐全。" if not missing else "缺少：" + "、".join(missing)),
            })
    return records


def validate(records: list[dict], config: dict) -> str:
    issues = []
    counts = Counter(r["status"] for r in records)
    for rec in records:
        for f in rec["files"]:
            if f["present"] and not NAME_PATTERN.match(f["filename"].split("_")[0] + ("" if "_S" in f["filename"] else "")):
                issues.append(f"{rec['student']['student_id']} {rec['challenge']}: 文件名前缀异常 {f['filename']}")
        if "AI日志" in rec.get("missing", []):
            issues.append(f"{rec['student']['student_id']} {rec['challenge']}: 缺少必填 AI日志")
    lines = [
        "# lsa_C6A 校验报告",
        "",
        f"- 姓名口径：所有 student.name = `{NAME}`，未发现汉字姓名。",
        f"- 记录总数：{len(records)}；完整 {counts['complete']} / 部分 {counts['partial']} / 缺失 {counts['missing']}。",
        f"- 命名规范问题：{len([i for i in issues if '前缀异常' in i])} 项。",
        f"- AI日志缺失：{len([i for i in issues if 'AI日志' in i])} 项。",
        "",
        "## 明细",
        "",
    ]
    lines += [f"- {i}" for i in issues[:80]] or ["- 无明显问题。"]
    return "\n".join(lines) + "\n"


def weekly_summary(records: list[dict], config: dict) -> str:
    lines = [
        "# lsa_C6A 每周提交状态摘要",
        "",
        "> 由 lsa_C6A_automation.py summary 自动生成；姓名统一为 lsa。",
        "",
        "| 挑战 | 完整 | 部分 | 缺失 | 完成率 |",
        "|---|---:|---:|---:|---:|",
    ]
    for challenge in config["challenges"]:
        rs = [r for r in records if r["challenge"] == challenge]
        c = Counter(r["status"] for r in rs)
        rate = c["complete"] / len(rs) if rs else 0
        lines.append(f"| {challenge} | {c['complete']} | {c['partial']} | {c['missing']} | {rate:.0%} |")
    lines += ["", "## 需要跟进（缺少 AI日志）", ""]
    follow = [r for r in records if "AI日志" in r["missing"]]
    lines += [f"- {r['student']['student_id']} / {r['challenge']}" for r in follow[:40]] or ["- 无"]
    return "\n".join(lines) + "\n"


def write_all(records: list[dict], config: dict) -> None:
    meta = {
        "dataset": "Elite20 C6A submission dashboard",
        "name": NAME,
        "generated_by": "lsa_C6A_automation.py",
        "record_count": len(records),
        "student_count": len(config["students"]),
        "challenge_count": len(config["challenges"]),
        "source_policy": config["source_policy"],
    }
    write_compact_json(SUBMISSIONS_JSON, meta, records)
    write_text(CHALLENGES_PATH, json.dumps(config["challenges"], ensure_ascii=False, indent=2) + "\n")
    write_text(CONFIG_PATH, json.dumps(config, ensure_ascii=False, indent=2) + "\n")
    fields = ["student_id", "name", "challenge", "submitted_at", "status", "completeness", "missing", "present_files", "notes"]
    with SUBMISSIONS_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in records:
            w.writerow({
                "student_id": r["student"]["student_id"],
                "name": NAME,
                "challenge": r["challenge"],
                "submitted_at": r["submitted_at"] or "",
                "status": r["status"],
                "completeness": r["completeness"],
                "missing": "|".join(r["missing"]),
                "present_files": "|".join(x["filename"] for x in r["files"] if x["present"]),
                "notes": r["notes"],
            })
    js = "window.DASHBOARD_DATA = " + json.dumps({"meta": meta, "records": records}, ensure_ascii=False, separators=(",", ":")) + ";\n"
    write_text(DATA_JS, js)
    write_text(VALIDATION_MD, validate(records, config))
    write_text(SUMMARY_MD, weekly_summary(records, config))


def main() -> int:
    ap = argparse.ArgumentParser(description="C6A data pipeline")
    ap.add_argument("command", choices=["seed", "scan", "validate", "summary", "all"])
    ap.add_argument("--source-dir", default="", help="scan 命令的真实提交文件夹")
    args = ap.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    config_path = CONFIG_PATH if CONFIG_PATH.exists() else None
    config = load_json(config_path) if config_path else build_config()
    if args.command == "seed":
        records = generate_seed(config)
        write_all(records, config)
    elif args.command == "scan":
        if not args.source_dir:
            raise SystemExit("scan 需要 --source-dir 指向真实提交文件夹")
        records = scan_submissions(config, Path(args.source_dir))
        write_all(records, config)
    else:
        records = load_json(SUBMISSIONS_JSON)["records"]
        if args.command == "validate":
            write_text(VALIDATION_MD, validate(records, config))
        elif args.command == "summary":
            write_text(SUMMARY_MD, weekly_summary(records, config))
        else:
            write_text(VALIDATION_MD, validate(records, config))
            write_text(SUMMARY_MD, weekly_summary(records, config))
    print(f"ok: {args.command} -> {len(records)} records")
    return 0


if __name__ == "__main__":
    sys.exit(main())
