#!/usr/bin/env python3
"""progress.py -- STM32 课程进度档案（唯一状态源）

用法:
  python progress.py init --name 张三 --class 电子2301
  python progress.py status
  python progress.py diag --score 8 --tags foundation-good --start-level 3
  python progress.py gate --level 3 --gate knowledge --score 80 --pass
  python progress.py gate --level 3 --gate lab --score 88 --pass --evidence evidence/L03.mp4
  python progress.py gate --level 3 --gate lab --score 55 --no-pass --fail-type logic
  python progress.py unlock --level 3
  python progress.py resume
  python progress.py checkpoint --summary "..." --next "..." --minutes 45
  python progress.py export --format docx --comment "..."
  python progress.py report --student / --all <dir>
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import sys
from datetime import datetime

# ---- 命名空间隔离 ----------------------------------------------------
# 多个学习路径技能包共用工作区时，各自使用独立档案文件名，避免互相覆盖。
# 旧版 course-progress.json 首次访问时按 course 关键字判断归属并自动迁移。
SKILL_ID = "stm32-course"
COURSE_KEYWORDS = ("STM32F103C8T6", "STM32嵌入式", "STM32")
PROGRESS = f"course-progress.{SKILL_ID}.json"
LEGACY_PROGRESS = "course-progress.json"
COURSE = "STM32F103C8T6 嵌入式系统技术与应用"
LEVEL_TITLES = {
    1: "LED 点亮与闪烁", 2: "跑马灯", 3: "2组4位共阴数码管", 4: "4x4按键与数码管0-F",
    5: "8x8点阵姓名滚动", 6: "定时器1s/3s", 7: "外部中断+PWM呼吸灯+红外",
    8: "直流电机驱动", 9: "ADC与I2C EEPROM", 10: "综合实训",
}
LAB_DIR = {
    1: "L01_blink", 2: "L02_marquee", 3: "L03_seg8", 4: "L04_matrix_key",
    5: "L05_dotmatrix", 6: "L06_timer", 7: "L07_exti_pwm_ir",
    8: "L08_motor", 9: "L09_adc_eeprom", 10: "L10_final",
}
FAIL_TYPES = {"compile", "logic", "hardware", "structure", "evidence", "understanding"}


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def session_id() -> str:
    """DSH 为每个会话注入的唯一 ID；命令行/建班脚本无此变量时返回空。"""
    return (os.environ.get("DSH_SESSION_ID") or "").strip()


def workdir_of(args) -> str:
    """学生工作区：有会话 ID 时严格落在 sessions/<session-id>/<skill>/ 下。

    这样每个会话产生的档案、代码、证据、报告都在自己的专属子目录，
    不会写到用户工作区根目录与其它会话互相污染。
    建班脚本（无 DSH_SESSION_ID）仍写 args.dir 指定的学生目录。
    """
    base = os.path.abspath(args.dir)
    sid = session_id()
    if not sid:
        return base
    # 防止 session id 含非法字符
    sid = re.sub(r"[^A-Za-z0-9_.-]", "_", sid)
    return os.path.join(base, "sessions", sid, SKILL_ID)


def _inherit_from(base: str, dest: str) -> bool:
    """新会话首次运行时，从最近一次会话继承档案，保证跨会话进度连续。"""
    if os.path.exists(os.path.join(dest, PROGRESS)):
        return False
    candidates = []
    # 先找上级目录（学生工作区根）里的档案
    candidates.append(os.path.join(base, PROGRESS))
    candidates.append(os.path.join(base, LEGACY_PROGRESS))
    # 再找本技能的其它会话目录，取最近修改的
    sessions_root = os.path.join(base, "sessions")
    if os.path.isdir(sessions_root):
        for sid in sorted(os.listdir(sessions_root), reverse=True):
            p = os.path.join(sessions_root, sid, SKILL_ID, PROGRESS)
            if os.path.exists(p):
                candidates.append(p)
    for src in candidates:
        if os.path.exists(src):
            try:
                d = json.load(open(src, encoding="utf-8-sig"))
                if str(d.get("skill_id", "")) == SKILL_ID or any(k in str(d.get("course", "")) for k in COURSE_KEYWORDS):
                    os.makedirs(dest, exist_ok=True)
                    shutil.copyfile(src, os.path.join(dest, PROGRESS))
                    print(f"ℹ️ 已从上次会话继承进度档案: {src}")
                    return True
            except (OSError, ValueError):
                continue
    return False


def progress_path(workdir: str) -> str:
    """返回本技能档案绝对路径；必要时把归属于本技能的旧档案迁移过来。"""
    namespaced = os.path.join(workdir, PROGRESS)
    legacy = os.path.join(workdir, LEGACY_PROGRESS)
    if os.path.exists(namespaced):
        return namespaced
    if os.path.exists(legacy):
        try:
            data = json.load(open(legacy, encoding="utf-8-sig"))
            course = str(data.get("course", ""))
            skill_id = str(data.get("skill_id", ""))
            if skill_id == SKILL_ID or any(k in course for k in COURSE_KEYWORDS):
                os.replace(legacy, namespaced)
                print(f"ℹ️ 已将旧档案迁移为 {PROGRESS}")
                return namespaced
        except (OSError, ValueError):
            pass
    return namespaced


def _progress_filename_in(workdir: str) -> bool:
    """该目录是否存在本技能档案（含可迁移的旧档案）。"""
    return os.path.exists(progress_path(workdir))


def new_level() -> dict:
    return {
        "state": "knowledge",
        "knowledge": {"attempts": 0, "best": 0, "passed": False, "last_errors": []},
        "lab": {"attempts": 0, "best": 0, "passed": False, "fail_types": [], "evidence": []},
        "passed_at": "",
    }


def path_of(args) -> str:
    return progress_path(workdir_of(args))


def load(path: str) -> dict:
    if not os.path.exists(path):
        raise SystemExit(f"没有档案: {path}（先运行 init）")
    return json.load(open(path, encoding="utf-8-sig"))


def save(path: str, data: dict) -> None:
    data["updated_at"] = now()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def cmd_init(args) -> int:
    work = workdir_of(args)
    os.makedirs(work, exist_ok=True)
    _inherit_from(os.path.abspath(args.dir), work)
    path = os.path.join(work, PROGRESS)
    if os.path.exists(path) and not args.force:
        print(f"档案已存在: {path}（--force 覆盖）")
        return 1
    data = {
        "schema": 1, "skill_id": SKILL_ID, "course": COURSE,
        "student": {"name": args.name, "class": args.class_, "student_id": args.sid},
        "board": {"model": args.board, "verified": False, "verified_by": "", "date": ""},
        "toolchain": {"ide": "STM32CubeIDE", "compiler": "arm-none-eabi-gcc", "mcu": "STM32F103C8T6"},
        "diagnostic": {"score": 0, "max": 12, "tags": [], "start_level": 1, "done": False, "at": ""},
        "current_level": 1,
        "levels": {"1": new_level()},
        "history": [], "minutes_spent": 0, "updated_at": now(), "course_complete": False,
    }
    os.makedirs(work, exist_ok=True)
    for sub in ("evidence", "reports"):
        os.makedirs(os.path.join(work, sub), exist_ok=True)
    os.makedirs(os.path.join(work, LAB_DIR[1]), exist_ok=True)
    save(path, data)
    board_src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "board.h")
    board_dst = os.path.join(work, "board.h")
    if os.path.exists(board_src) and not os.path.exists(board_dst):
        shutil.copyfile(board_src, board_dst)
    print(f"档案已建立: {path}")
    print("下一步：做入学诊断（12 题），用 diag 记录起点；或直接开始第 1 级知识关。")
    return 0


def cmd_status(args) -> int:
    data = load(path_of(args))
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    s = data["student"]
    print(f"课程: {data['course']}   学生: {s['name'] or '(未填)'} {s['class']}")
    d = data["diagnostic"]
    print(f"入学诊断: {d['score']}/{d['max']} 标签 {','.join(d['tags']) or '-'} 起点 L{d['start_level']}")
    print(f"当前: L{data['current_level']} {LEVEL_TITLES[data['current_level']]} / 10")
    print("-" * 64)
    for k in sorted(data["levels"], key=int):
        lv = data["levels"][k]
        kn, lab = lv["knowledge"], lv["lab"]
        print(f"L{int(k):>2} {LEVEL_TITLES[int(k)]:<18} "
              f"知识 {'OK' if kn['passed'] else '..'} {kn['best']:>3}  "
              f"实训 {'OK' if lab['passed'] else '..'} {lab['best']:>3}  {lv['state']}")
    print("-" * 64)
    print(f"记录事件 {len(data['history'])} 条，累计 {data['minutes_spent']} 分钟，更新 {data['updated_at']}")
    return 0


def cmd_diag(args) -> int:
    path = path_of(args)
    data = load(path)
    data["diagnostic"].update({
        "score": args.score, "tags": [t for t in args.tags.split(",") if t],
        "start_level": args.start_level, "done": True, "at": now(),
    })
    if args.start_level > 1:
        for n in range(1, args.start_level):
            lv = data["levels"].setdefault(str(n), new_level())
            lv["state"] = "passed"
            lv["knowledge"].update({"best": 90, "passed": True, "attempts": 1})
            lv["lab"].update({"best": 85, "passed": True, "attempts": 1})
            lv["passed_at"] = now()
        data["levels"].setdefault(str(args.start_level), new_level())
        data["current_level"] = args.start_level
        os.makedirs(os.path.join(workdir_of(args), LAB_DIR[args.start_level]), exist_ok=True)
    save(path, data)
    print(f"诊断已记录: {args.score}/12，起点 L{args.start_level}，标签 {args.tags}")
    return 0


def cmd_gate(args) -> int:
    path = path_of(args)
    data = load(path)
    key = str(args.level)
    if key not in data["levels"]:
        print(f"第 {args.level} 级还没有解锁")
        return 1
    lv = data["levels"][key]
    gate = lv["knowledge"] if args.gate == "knowledge" else lv["lab"]
    missing = [e for e in args.evidence if not os.path.exists(os.path.join(workdir_of(args), e))]
    if missing:
        print("证据文件不存在，不能记入档案: " + ", ".join(missing))
        return 1
    gate["attempts"] += 1
    gate["best"] = max(gate["best"], args.score)
    gate["passed"] = bool(args.pass_)
    if not args.pass_:
        if args.gate == "lab":
            if args.fail_type not in FAIL_TYPES:
                print(f"--fail-type 必须是 {sorted(FAIL_TYPES)} 之一")
                return 1
            gate["fail_types"].append(args.fail_type)
        else:
            gate["last_errors"] = args.note.split("|") if args.note else gate["last_errors"]
    for e in args.evidence:
        if e not in gate.get("evidence", []):
            gate.setdefault("evidence", []).append(e)
    if args.gate == "knowledge":
        lv["state"] = "lab" if args.pass_ else "knowledge"
    else:
        lv["state"] = "lab_gate" if args.pass_ else "lab"
    data["history"].append({
        "at": now(), "level": args.level, "event": f"{args.gate}_gate",
        "score": args.score, "passed": bool(args.pass_), "note": args.note,
    })
    save(path, data)
    print(f"L{args.level} {args.gate}: {args.score} 分，{'通过' if args.pass_ else '未通过'}")
    if args.pass_ and args.gate == "lab":
        print(f"可以解锁下一级: python progress.py unlock --level {args.level}")
    return 0


def cmd_unlock(args) -> int:
    path = path_of(args)
    data = load(path)
    key = str(args.level)
    lv = data["levels"].get(key)
    if not lv:
        print(f"第 {args.level} 级不存在")
        return 1
    if not (lv["knowledge"]["passed"] and lv["lab"]["passed"]):
        print("两关都通过才能解锁：知识 "
              f"{'过' if lv['knowledge']['passed'] else '未过'}，实训 "
              f"{'过' if lv['lab']['passed'] else '未过'}")
        return 1
    lv["state"] = "passed"
    lv["passed_at"] = now()
    if args.level >= 10:
        data["course_complete"] = True
        print("十级全部完成！生成结课报告: python progress.py export --format docx")
    else:
        nxt = str(args.level + 1)
        data["levels"].setdefault(nxt, new_level())
        data["levels"][nxt]["state"] = "knowledge"
        data["current_level"] = args.level + 1
        os.makedirs(os.path.join(workdir_of(args), LAB_DIR[args.level + 1]), exist_ok=True)
        print(f"已解锁 L{args.level + 1} {LEVEL_TITLES[args.level + 1]}，目录 {LAB_DIR[args.level + 1]}/")
    save(path, data)
    return 0


def _next_action(data: dict) -> str:
    lv = data["levels"].get(str(data["current_level"]), {})
    k, lab = lv.get("knowledge", {}), lv.get("lab", {})
    if not k.get("passed"):
        if k.get("attempts"):
            return f"知识关未过（最高 {k.get('best', 0)} 分）：补学后换题重考"
        return "知识关未开始：先讲三级目标，再出 5 题"
    if not lab.get("passed"):
        if not lab.get("attempts"):
            return "知识已过：发任务书 + 引脚表，开始实训"
        fails = ",".join(lab.get("fail_types", [])) or "-"
        return f"实训未过（{lab['attempts']} 次，类型 {fails}）：定向补练后重交"
    return "两关已过：运行 unlock 解锁下一级"


def cmd_resume(args) -> int:
    work = workdir_of(args)
    os.makedirs(work, exist_ok=True)
    _inherit_from(os.path.abspath(args.dir), work)
    data = load(path_of(args))
    n = data["current_level"]
    lv = data["levels"].get(str(n), new_level())
    k, lab = lv["knowledge"], lv["lab"]
    s = data["student"]
    print("=== 课程交接卡 ===")
    print(f"学生: {s['name'] or '(未填)'} {s['class']}   更新: {data['updated_at']}")
    if not data.get("board", {}).get("verified"):
        print("提示: 板卡映射未核对，现象不符先看 references/board.md")
    print(f"进度: L{n} {LEVEL_TITLES.get(n, '')} / 10  已通过 "
          f"{sum(1 for v in data['levels'].values() if v['state'] == 'passed')} 级")
    print(f"知识关: {'OK' if k['passed'] else 'NO'} {k['best']} 分（{k['attempts']} 次）")
    print(f"实训关: {'OK' if lab['passed'] else 'NO'} {lab['best']} 分（{lab['attempts']} 次）"
          + (f"  失败类型 {','.join(lab['fail_types'])}" if lab["fail_types"] else ""))
    if lab.get("evidence"):
        print(f"证据: {', '.join(lab['evidence'])}")
    print(f"下一步: {_next_action(data)}")
    last = data.get("last_session")
    if last:
        print(f"上次会话({last['at']}): {last['summary']}")
        print(f"上次留下的下一步: {last.get('next')}")
    print(f"取本级内容: python level.py {n} --brief")
    return 0


def cmd_checkpoint(args) -> int:
    path = path_of(args)
    data = load(path)
    data["last_session"] = {
        "at": now(), "summary": args.summary, "next": args.next, "minutes": args.minutes,
    }
    data["minutes_spent"] += args.minutes
    data["history"].append({
        "at": now(), "level": data["current_level"], "event": "checkpoint",
        "score": 0, "passed": True, "note": args.summary,
    })
    save(path, data)
    rdir = os.path.join(workdir_of(args), "reports")
    os.makedirs(rdir, exist_ok=True)
    with open(os.path.join(rdir, f"上次会话.{SKILL_ID}.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# 上次会话（{now()}）\n\n- 本次: {args.summary}\n- 下次: {args.next}\n- 用时: {args.minutes} 分钟\n")
    print(f"交接卡已写入档案与 reports/上次会话.{SKILL_ID}.md")
    return 0


def _report_lines(data: dict, comment: str) -> list[str]:
    s = data["student"]
    d = data["diagnostic"]
    passed = [n for n, v in data["levels"].items() if v["state"] == "passed"]
    lines = [
        "# 课程学习报告", "",
        f"- 课程: {data['course']}",
        f"- 学生: {s['name'] or '(未填)'}  班级: {s['class']}  学号: {s['student_id'] or '-'}",
        f"- 开发板: 普中精灵1（STM32F103C8T6）  工具链: STM32CubeIDE",
        f"- 入学诊断: {d['score']}/12，起点 L{d['start_level']}，标签 {', '.join(d['tags']) or '-'}",
        f"- 完成级别: {len(passed)}/10 {'（已结课）' if data.get('course_complete') else ''}",
        f"- 累计用时: {data['minutes_spent']} 分钟", "",
        "## 各级成绩", "", "| 级别 | 主题 | 知识 | 实训 | 状态 |", "|---|---|---|---|---|",
    ]
    for k in sorted(data["levels"], key=int):
        lv = data["levels"][k]
        lines.append(f"| L{k} | {LEVEL_TITLES[int(k)]} | {lv['knowledge']['best']} | "
                     f"{lv['lab']['best']} | {lv['state']} |")
    lines += ["", "## 学习轨迹", ""]
    for h in data["history"][-40:]:
        lines.append(f"- {h['at']} L{h['level']} {h['event']} {h['score']}分 "
                     f"{'通过' if h['passed'] else '未过'} {h['note'] or ''}")
    if comment:
        lines += ["", "## 教师评语", "", comment]
    return lines


def cmd_report(args) -> int:
    path = path_of(args)
    data = load(path)
    lines = _report_lines(data, args.comment)
    if args.all:
        rows = []
        for name in sorted(os.listdir(args.all)):
            p = os.path.join(args.all, name, PROGRESS)
            if not os.path.exists(p):
                continue
            d = json.load(open(p, encoding="utf-8-sig"))
            rows.append([d["student"]["name"], d["student"]["class"], d["current_level"],
                         sum(1 for v in d["levels"].values() if v["state"] == "passed"),
                         d["minutes_spent"], ",".join(d["diagnostic"]["tags"])])
        out = os.path.join(workdir_of(args), "reports", "班级学情汇总.csv")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["姓名", "班级", "当前级", "通过级数", "用时(分钟)", "学情标签"])
            w.writerows(rows)
        print(f"班级汇总已生成: {out}（{len(rows)} 人）")
        return 0
    out = os.path.join(workdir_of(args), "reports", "课程学习报告.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(f"学习报告已生成: {out}")
    return 0


def cmd_export(args) -> int:
    path = path_of(args)
    data = load(path)
    lines = _report_lines(data, args.comment)
    name = (data["student"]["name"] or "学生").replace("\\", "_").replace("/", "_")
    rdir = os.path.join(workdir_of(args), "reports")
    os.makedirs(rdir, exist_ok=True)
    md = os.path.join(rdir, f"{name}_学习报告.md")
    with open(md, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    if args.all:
        for entry in sorted(os.listdir(args.all)):
            p = os.path.join(args.all, entry, PROGRESS)
            if os.path.exists(p):
                d = json.load(open(p, encoding="utf-8-sig"))
                nm = (d["student"]["name"] or entry).replace("\\", "_").replace("/", "_")
                with open(os.path.join(args.outdir, f"{nm}_学习报告.md"), "w", encoding="utf-8") as fh:
                    fh.write("\n".join(_report_lines(d, args.comment)))
        print(f"全班报告已生成: {args.outdir}")
        return 0
    if args.format == "md":
        print(f"报告已生成: {md}")
        return 0
    try:
        from docx import Document
        from docx.shared import Pt
    except ImportError:
        print("需要 python-docx。当前仅生成 Markdown: " + md)
        return 0
    doc = Document()
    for line in lines:
        if line.startswith("# "):
            doc.add_heading(line[2:], level=1)
        elif line.startswith("## "):
            doc.add_heading(line[3:], level=2)
        elif line.startswith("| "):
            continue
        elif line.strip():
            p = doc.add_paragraph(line)
            for run in p.runs:
                run.font.name = "Microsoft YaHei"
                run.font.size = Pt(10)
    out = os.path.join(rdir, f"{name}_学习报告.docx")
    doc.save(out)
    print(f"报告已生成: {out}")
    if args.format == "pdf":
        try:
            import subprocess
            subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", rdir, out], check=True)
            print(f"PDF: {os.path.join(rdir, f'{name}_学习报告.pdf')}")
        except Exception as exc:
            print(f"PDF 转换跳过（需 LibreOffice）: {exc}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="STM32 课程进度档案")
    p.add_argument("--dir", default=".", help="学生工作区目录")
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("init")
    q.add_argument("--name", default="")
    q.add_argument("--class", dest="class_", default="")
    q.add_argument("--sid", default="")
    q.add_argument("--board", default="普中精灵1 STM32F103C8T6")
    q.add_argument("--force", action="store_true")
    q.set_defaults(func=cmd_init)
    q = sub.add_parser("status"); q.add_argument("--json", action="store_true"); q.set_defaults(func=cmd_status)
    q = sub.add_parser("diag")
    q.add_argument("--score", type=int, required=True)
    q.add_argument("--tags", default="")
    q.add_argument("--start-level", type=int, default=1)
    q.set_defaults(func=cmd_diag)
    q = sub.add_parser("gate")
    q.add_argument("--level", type=int, required=True)
    q.add_argument("--gate", choices=["knowledge", "lab"], required=True)
    q.add_argument("--score", type=int, required=True)
    q.add_argument("--pass", dest="pass_", action="store_true")
    q.add_argument("--no-pass", dest="pass_", action="store_false")
    q.set_defaults(pass_=True)
    q.add_argument("--fail-type", default="")
    q.add_argument("--evidence", nargs="*", default=[])
    q.add_argument("--note", default="")
    q.set_defaults(func=cmd_gate)
    q = sub.add_parser("unlock"); q.add_argument("--level", type=int, required=True); q.set_defaults(func=cmd_unlock)
    q = sub.add_parser("resume"); q.set_defaults(func=cmd_resume)
    q = sub.add_parser("checkpoint")
    q.add_argument("--summary", required=True)
    q.add_argument("--next", required=True)
    q.add_argument("--minutes", type=int, default=0)
    q.set_defaults(func=cmd_checkpoint)
    q = sub.add_parser("report")
    q.add_argument("--student", action="store_true")
    q.add_argument("--all", default="")
    q.add_argument("--comment", default="")
    q.set_defaults(func=cmd_report)
    q = sub.add_parser("export")
    q.add_argument("--format", choices=["md", "docx", "pdf"], default="docx")
    q.add_argument("--comment", default="")
    q.add_argument("--all", default="")
    q.add_argument("--outdir", default="reports")
    q.set_defaults(func=cmd_export)
    return p


if __name__ == "__main__":
    args = build_parser().parse_args()
    sys.exit(args.func(args))
