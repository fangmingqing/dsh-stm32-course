#!/usr/bin/env python3
"""grade.py -- STM32 实训机器初筛（编译 + 静态规则，满分 60）

工具链只用 STM32CubeIDE 自带的 arm-none-eabi-gcc。它给 60 分：
  编译 20 + 静态结构 30 + 规范 10
剩余 40 分（证据 30 + 追问 10）由教练人工给。

用法:
  python grade.py --level 1 --src L01_blink/Core/Src --json
  python grade.py --level 5 --src L05_dotmatrix/Core/Src/main.c
  python grade.py --level 9 --src L09_adc_eeprom/Core/Src --gcc <arm-none-eabi-gcc路径>
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field, asdict

PASS = 80
MACHINE_MAX = 60


@dataclass
class Check:
    id: str
    weight: int
    ok: bool
    detail: str = ""


@dataclass
class Result:
    level: int
    compile_ok: bool = False
    compile_log: str = ""
    checks: list[Check] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    score: int = 0

    @property
    def pass_(self) -> bool:
        return self.score >= PASS and self.compile_ok


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


def load_sources(path: str) -> tuple[list[str], str]:
    cs: list[str] = []
    if os.path.isdir(path):
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in ("build", "Debug", "Release")]
            for f in files:
                if f.lower().endswith((".c", ".h")):
                    cs.append(os.path.join(root, f))
    elif path.lower().endswith((".c", ".h")):
        cs = [path]
    if not cs:
        raise SystemExit(f"没有找到 .c/.h 文件: {path}")
    raw = "\n".join(open(p, encoding="utf-8", errors="replace").read() for p in cs)
    return sorted(cs), raw


def find_gcc(explicit: str) -> str:
    if explicit and os.path.exists(explicit):
        return explicit
    p = shutil.which("arm-none-eabi-gcc")
    if p:
        return p
    # STM32CubeIDE 常见安装路径
    candidates = [
        os.path.expandvars(r"%PROGRAMFILES%\STMicroelectronics\STM32Cube\STM32CubeIDE\plugins"),
    ]
    for base in candidates:
        if not os.path.isdir(base):
            continue
        for root, _dirs, files in os.walk(base):
            for f in files:
                if f == "arm-none-eabi-gcc.exe" or f == "arm-none-eabi-gcc":
                    return os.path.join(root, f)
    return ""


def compile_check(sources: list[str], gcc: str, mcu_flags: list[str]) -> tuple[bool, str]:
    if not gcc:
        return False, "找不到 arm-none-eabi-gcc：请安装 STM32CubeIDE 或用 --gcc 指定其自带编译器路径。"
    tmp = tempfile.mkdtemp(prefix="stm32grade-")
    try:
        objs = []
        for src in sources:
            if not src.lower().endswith(".c"):
                continue
            obj = os.path.join(tmp, os.path.basename(src) + ".o")
            cmd = ([gcc, "-std=c99", "-ffunction-sections", "-fdata-sections",
                    "-mcpu=cortex-m3", "-mthumb", "-DSTM32F103xB", "-DUSE_HAL_DRIVER"]
                   + mcu_flags + ["-c", src, "-o", obj])
            p = subprocess.run(cmd, capture_output=True, text=True, cwd=os.path.dirname(src) or ".")
            log = (p.stdout + p.stderr).strip()
            if p.returncode != 0 or not os.path.exists(obj):
                return False, log[:4000] or f"编译失败，退出码 {p.returncode}"
            objs.append(obj)
        if not objs:
            return False, "没有可编译的 .c 文件"
        return True, "编译通过"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


RULES: dict[int, list[Check]] = {
    # 每条: (id, weight, 正则/关键字列表, 说明)  —— 全部基于 clean 文本
    1: [
        ("gpio_clock", 8, [r"__HAL_RCC_GPIOA_CLK_ENABLE|RCC->AHB1ENR|HAL_GPIO_Init"], "开启 GPIOA 时钟/初始化 GPIO"),
        ("led_write", 10, [r"HAL_GPIO_WritePin|HAL_GPIO_TogglePin|GPIOA->ODR|GPIOA->BSRR"], "使用 HAL 或寄存器控制 PA0"),
        ("delay", 8, [r"HAL_Delay|uwTick|SysTick"], "使用延时函数"),
        ("pa0", 4, [r"GPIO_PIN_0|GPIO_PIN_All|PA0|LL_GPIO_PIN_0"], "针对 PA0/LED1"),
    ],
    2: [
        ("loop", 8, [r"\bfor\s*\(|\bwhile\s*\("], "使用循环实现流水"),
        ("bitop", 10, [r"<<|>>|0x01|0x80|pattern|led_buf"], "使用位运算或模式数组"),
        ("delay", 8, [r"HAL_Delay|uwTick"], "有节拍/延时控制"),
        ("multi_pattern", 4, [r"left|right|both|mode|pattern|花样|shift", r"\d"], "至少体现多种花样"),
    ],
    3: [
        ("seg_table", 8, [r"seg_code|seg_table|0x3F|0x06|0x5B|code\["], "有段码表"),
        ("gpiob", 8, [r"GPIOB|PB0|GPIO_PIN", r"HAL_GPIO_WritePin"], "段码写 PB 口"),
        ("digit_select", 10, [r"PA6|PA7|PB1|LS[A-C]|LSA|LSB|LSC|74HC138|HAL_GPIO_WritePin"], "位选 LSA/LSB/LSC"),
        ("scan", 4, [r"scan|display|刷新|动态"], "实现动态扫描"),
    ],
    4: [
        ("matrix_scan", 10, [r"KEY_H|KEY_L|GPIOB|HAL_GPIO_ReadPin|HAL_GPIO_WritePin"], "矩阵行扫描列读取"),
        ("debounce", 10, [r"HAL_Delay\s*\(\s*20|debounce|消抖|key_up|release|松手"], "有消抖与松手检测"),
        ("map16", 6, [r"0x0F|0xF|key_map|keyval|key_value|'F'|\"F\""], "16 键映射 0-F"),
        ("display", 4, [r"seg_display|display|show|数码管|SMG"], "送数码管显示"),
    ],
    5: [
        ("hc595", 10, [r"595_SER|595_RCLK|595_SRCLK|shift|shift_out|HC595|PA2|PA4|PA5"], "74HC595 串行驱动"),
        ("row_scan", 8, [r"ROW|row|行|GPIOB|PB0"], "逐行扫描"),
        ("font", 8, [r"font|字模|\{0x[0-9A-Fa-f]{2},|姓名|surname|name"], "有字模/姓名数据"),
        ("key_ctrl", 4, [r"KEY1|KEY2|KEY3|PA8|PA11|PA12|HAL_GPIO_ReadPin"], "独立键控制滚动/暂停/复位"),
    ],
    6: [
        ("tim2", 8, [r"TIM2|htim2"], "使用 TIM2"),
        ("tim3", 8, [r"TIM3|htim3"], "使用 TIM3"),
        ("callback", 10, [r"HAL_TIM_PeriodElapsedCallback|PeriodElapsed"], "定时器更新中断回调"),
        ("periods", 4, [r"1000|3000|1.*s|3.*s|1s|3s|ARR|PSC|Prescaler|Period"], "1s/3s 时基参数"),
    ],
    7: [
        ("exti", 10, [r"EXTI|HAL_GPIO_EXTI_Callback|GPIO_MODE_IT|PA3| falling|rising"], "外部中断配置/回调"),
        ("pwm", 10, [r"PWM|TIM_OC|HAL_TIM_PWM|__HAL_TIM_SET_COMPARE|CCR|TIM_CHANNEL"], "PWM 输出"),
        ("ir", 6, [r"IR|NEC|ird|remote|红外|PA3"], "红外接收/解码"),
        ("speed", 4, [r"speed|period|快慢|breath|duty|CCR"], "呼吸快慢切换"),
    ],
    8: [
        ("motor_gpio", 10, [r"MOTO|PB3|PB4|PB5|PA10|motor|IN1|IN2"], "电机控制引脚"),
        ("pwm_speed", 10, [r"PWM|HAL_TIM_PWM|__HAL_TIM_SET_COMPARE|CCR|duty|占空比"], "PWM 调速"),
        ("direction", 6, [r"forward|reverse|dir|正转|反转|IN1|IN2|GPIO_PIN_SET"], "方向控制"),
        ("levels", 4, [r"25|50|75|100|duty|speed|档"], "多档速度"),
    ],
    9: [
        ("adc", 10, [r"ADC|hadc|HAL_ADC|ADC1|PA1|IN1"], "ADC1 采集 PA1"),
        ("voltage", 6, [r"3\.3|4095|4096|voltage|电压|/ *4095"], "电压换算"),
        ("i2c", 10, [r"I2C|hi2c|HAL_I2C|24C02|0xA0|EEPROM|PB6|PB7"], "I2C1 读写 24C02"),
        ("store", 4, [r"Write|Read|save|load|存储|保存"], "写入/读出数据"),
    ],
    10: [
        ("modules", 10, [r"ADC|TIM|EXTI|GPIO|I2C|PWM|KEY|SMG|LED"], "综合多个模块"),
        ("structure", 10, [r"void\s+\w+\s*\(|static\s|typedef|\.h\"|\.h>"], "函数/模块分层"),
        ("state", 6, [r"state|switch|case|状态|enum"], "状态机或清晰分支"),
        ("README", 4, [r"需求|状态机|演示|答辩|说明"], "配套文档/说明"),
    ],
}


def static_checks(level: int, clean: str) -> list[Check]:
    out: list[Check] = []
    for cid, weight, patterns, detail in RULES.get(level, []):
        # 每个规则：patterns 中任一项命中即算，若有两个 pattern 则要求都命中
        oks = [bool(re.search(p, clean, re.I)) for p in patterns]
        ok = all(oks) if len(patterns) > 1 else any(oks)
        out.append(Check(cid, weight, ok, detail if not ok else ""))
    return out


def style_checks(clean: str) -> list[Check]:
    return [
        Check("has_main", 4, bool(re.search(r"\bint\s+main\s*\(", clean)), "包含 main 函数"),
        Check("no_keil_c51", 3, not bool(re.search(r"\breg52\.h\b|\bsbit\b|\binterrupt\s+\d|\bcode\s+unsigned", clean)),
              "不含 Keil C51/SDCC 语法（本系统只用 STM32CubeIDE/GCC ARM）"),
        Check("comments", 3, len(re.findall(r"//|/\*", clean)) >= 3, "有必要的注释"),
    ]


def main() -> int:
    p = argparse.ArgumentParser(description="STM32 实训机器初筛")
    p.add_argument("--level", type=int, choices=range(1, 11), required=True)
    p.add_argument("--src", required=True)
    p.add_argument("--gcc", default="")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()

    sources, raw = load_sources(args.src)
    clean = strip_comments(raw)
    gcc = find_gcc(args.gcc)
    # CubeIDE 工程中可能需要头文件路径；用源码目录作为包含路径的兜底
    inc = []
    for s in sources:
        d = os.path.dirname(os.path.abspath(s))
        for cand in (os.path.join(d, "..", "Inc"), os.path.join(d, "Inc")):
            if os.path.isdir(cand):
                inc.append("-I" + os.path.abspath(cand))
    ok, log = compile_check(sources, gcc, inc)
    result = Result(level=args.level, compile_ok=ok, compile_log=log)
    if ok:
        # 编译 20
        result.checks.append(Check("compile", 20, True, "编译通过"))
    else:
        result.checks.append(Check("compile", 20, False, log[:300]))
        result.flags.append("compile")
    result.checks.extend(static_checks(args.level, clean))
    result.checks.extend(style_checks(clean))
    result.score = sum(c.weight for c in result.checks if c.ok)
    if not result.compile_ok:
        result.score = min(result.score, 40)
    if result.score >= 80 and not result.compile_ok:
        result.flags.append("score-capped-no-compile")
    if args.json:
        data = asdict(result)
        data["pass"] = result.pass_
        data["machine_max"] = MACHINE_MAX
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(f"L{args.level} 机器初筛: {result.score}/60  编译 {'通过' if ok else '失败'}")
        for c in result.checks:
            print(f"  [{'OK' if c.ok else 'NO'}] {c.weight:>2} {c.id} {c.detail}")
        if not ok:
            print("编译日志摘要:\n" + log[:1200])
        print("提示: 机器初筛通过不代表实训过关，仍需证据与追问。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
