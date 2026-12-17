# 工作流与状态文件

## 1. 学生工作区

```
<workspace>/
├─ course-progress.stm32-course.json      # 唯一状态源（教练写，学生只读）
├─ board.h                   # 从技能 assets 复制
├─ L01_blink/                # 每级一个目录（CubeIDE 工程放这里）
│  ├─ Core/Src/main.c
│  ├─ Core/Inc/main.h
│  ├─ README.md              # 学生写：现象、接线、问题、结论
│  └─ *.ioc                  # CubeIDE 配置文件
├─ L02_marquee/ ...
├─ evidence/                 # 视频、串口日志、照片、接线图
└─ reports/                  # 学习报告、交接卡
```

代码按级归档，不覆盖旧版本（同一级多版用 `main_v2.c`），便于复盘与反作弊比对。

## 2. 状态文件 `course-progress.stm32-course.json`

`levels` 初始只有 `"1"`，通过后由 `unlock` 创建下一级。
`level.state`：`knowledge` → `knowledge_gate` → `lab` → `lab_gate` → `passed`。

字段规则：
- `knowledge.best / attempts`：历史最高分、考试次数。
- `lab.fail_types`：按 assessment.md 分类，用于个性化补练。
- `lab.evidence`：证据相对路径数组，必须能在工作区找到。
- `history`：只追加不修改，用于生成学习报告。
- 禁止手工把 `passed` 改成 true。

## 3. 学生说什么 → 教练做什么

| 学生说 | 教练动作 |
|---|---|
| 开始学习 / 继续 | `resume`：无档案→init+诊断；有档案→从 current_level 恢复 |
| 我想学第 N 级 | 校验前置；跳级需走 assessment.md 第 5 节 |
| 讲讲第 N 级 | 只讲三级目标与知识点，不出实训答案 |
| 考我 / 知识过关 | 出 5 题，判分，≥80 才 gate knowledge |
| 我要做实训 | 校验知识已过；给任务书+引脚+评分点；不给代码 |
| 提交 / 帮我检查 | 跑 `grade.py`，给机器分与问题清单；核验证据与追问 |
| 我卡住了 | 三级提示：概念→定位→最小示例（不给完整答案） |
| 看进度 | `progress.py status` / `resume` |
| 导出学习报告 | `progress.py export --format docx`，输出 `reports/<姓名>_学习报告.docx` |
| 教师：导出全班 | `progress.py report --all <dir>` / `export --all` |
| 换板子 | 改 `board.h` + 更新 board 字段 + 重跑 L1 自检 |

## 4. 每级固定顺序

1. 读取状态，确认 state。
2. 呈现三级目标（来自 curriculum.md）。
3. 讲解 + 追问（至少 1 个“为什么”）。
4. 知识关 5 题，判分，写回；<80 回第 3 步。
5. 通过后进 lab：发任务书、引脚表、评分点、证据要求。
6. 学生动手；教练只答疑，不代写。
7. 提交：跑 `grade.py --level N --src <Core/Src>`；查证据；追问 2–3 问。
8. 算分 ≥80 且证据合格 → gate lab pass → unlock；否则记 fail_type，留本级。
9. 全部 10 级通过 → 生成课程报告与答辩清单。

## 5. 中断与交接

每个新会话开场 `resume`；会话结束/上下文将满 `checkpoint --summary ... --next ... --minutes N`。
中断 ≥7 天：`resume` + 3 题唤醒小测（不计正式成绩，记 history）。

## 6. 教师侧操作

- 改课程：编辑 `references/curriculum.md`。
- 改判分：编辑 `references/assessment.md` 与 `scripts/grade.py` 规则表。
- 换板：改 `assets/board.h` 与 `references/board.md`，重跑 `board_test.c`。
- 看全班：收 `course-progress.stm32-course.json`，跑 `progress.py report --all <dir>`。
