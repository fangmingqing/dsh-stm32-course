#!/usr/bin/env python3
"""level.py -- 按级抽取课程内容（省上下文）

用法:
  python level.py 5 --brief    # 约 800 字：三级目标 + 核心知识点 + 任务书摘要
  python level.py 5            # 全文：含题库与答案
"""
from __future__ import annotations

import argparse
import os
import re
import sys


def parse(path: str) -> dict[int, dict]:
    text = open(path, encoding="utf-8").read()
    pattern = re.compile(r"^## (L\d+) (.+)$", re.M)
    matches = list(pattern.finditer(text))
    out: dict[int, dict] = {}
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.end():end].strip()
        out[int(m.group(1)[1:])] = {"title": m.group(2).strip(), "body": body}
    return out


def extract(body: str, label: str) -> str:
    m = re.search(rf"\*\*{label}\*\*：(.+?)(?=\n\*\*|\Z)", body, re.S)
    return m.group(1).strip() if m else ""


def brief(level: int, title: str, body: str) -> str:
    goals = "\n".join(f"- {g}：{extract(body, g)}" for g in ("知识目标", "能力目标", "素质目标"))
    points = extract(body, "核心知识点")
    task = extract(body, "任务书")
    return (f"# L{level} {title}\n\n## 三级目标\n{goals}\n\n"
            f"## 核心知识点\n{points}\n\n## 任务书\n{task}\n\n"
            f"（需要题库与答案时运行: python level.py {level}）")


def main() -> int:
    p = argparse.ArgumentParser(description="按级读取 STM32 课程内容")
    p.add_argument("level", type=int, choices=range(1, 11))
    p.add_argument("--brief", action="store_true")
    p.add_argument("--file", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                   "..", "references", "curriculum.md"))
    args = p.parse_args()
    if not os.path.exists(args.file):
        raise SystemExit(f"找不到课程文件: {args.file}")
    data = parse(args.file)
    if args.level not in data:
        raise SystemExit(f"课程中没有 L{args.level}")
    item = data[args.level]
    if args.brief:
        print(brief(args.level, item["title"], item["body"]))
    else:
        print(f"# L{args.level} {item['title']}\n\n{item['body']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
