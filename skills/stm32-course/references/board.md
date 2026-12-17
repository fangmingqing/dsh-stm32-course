# 普中精灵 1 开发板引脚映射（据原理图核对）

来源：`精灵1核心板.pdf`（STM32F103C8T6 引脚）与 `精灵1底板.pdf`（P2/P3 网络标号）。
核心板通过 P2/P3 两个 20Pin 排针与底板相连；下表给出本系统使用的网络标号与 MCU 引脚。

## 资源映射表

| 模块 | 底板网络 | MCU 引脚 | 说明 |
|---|---|---|---|
| LED1–LED8 | `LED1..LED8` | `PA0..PA7` | 经 ULN2003 反向驱动，**高电平点亮** |
| 数码管段 a–dp | `SMG_A..SMG_DP` | `PB0..PB7` | 经 74HC245 驱动，共阴，**段码高电平点亮** |
| 数码管位选 | `LSA/LSB/LSC` | `PA6 / PA7 / PB1` | 74HC138 译码，低有效（Y0–Y7 选中 8 位数码管中的一位） |
| 独立按键 | `KEY1/KEY2/KEY3/KEY4` | `PA8 / PA11 / PA12 / PA15` | 按下为低电平；KEY2/3/4 与矩阵列复用（见下） |
| 4×4 矩阵行 | `KEY_H1..H4` | `PB12 / PB13 / PB14 / PB15` | 输出扫描 |
| 4×4 矩阵列 | `KEY_L1..L4` | `PB8 / PB9 / PB10 / PB11` | 输入；与独立键 KEY2/3/4 复用 |
| 8×8 点阵串行数据 | `595_SER` | `PA2` | 74HC595 |
| 8×8 点阵锁存 | `595_RCLK` | `PA4` | 74HC595 |
| 8×8 点阵时钟 | `595_SRCLK` | `PA5` | 74HC595 |
| 8×8 点阵行 | `ROW1..ROW8` | `PB0..PB7` | 与数码管段线复用；行选通用 ULN2003 反向，**高电平选中行** |
| ADC 电位器 | `ADC` / `ADC1` | `PA1` (ADC1_IN1) | 0–3.3V |
| 红外接收头 | `IRED` | `PA3` | NEC 红外解码 |
| I2C EEPROM (24C02) | `IIC_SCL / IIC_SDA` | `PB6 / PB7` | 软件 I2C 或 I2C1，上拉 4.7k 已焊 |
| 电机驱动 IN1–IN4 | `MOTO_IN1..4` | `PB3 / PB4 / PA10 / PB5` | ULN2003，驱动步进/直流电机 |
| 蜂鸣器 | `BEEP_IO` | `PB15` | 与矩阵行 KEY_H4 复用 |
| USART1 | `TXD / RXD` | `PA9 / PA10` | CH340G USB 串口，下载/日志 |
| WiFi/蓝牙 | `W_TX / W_RX / W_KEY / W_LED` | `PB10 / PB11 / PA15 / PA0` | 扩展 |
| DS18B20 / DHT11 | `DS18B20` | `PA4` | 扩展（与点阵锁存复用） |

## 极性自检（第一次上课必做，30 秒）

烧 `assets/board_test.c` 后观察：
1. `PA0..PA7` 依次输出高 → LED1..LED8 依次亮（若相反，改 `LED_ACTIVE`）；
2. `PB0..PB7` 输出段码、位选依次扫 → 8 位数码管依次显示 0..7；
3. 点阵按行扫描 → 显示一条竖线；
4. 串口输出 `STM32 board OK`。

任何一段相反，只改 `board.h` 里的 `*_ACTIVE`，其余代码不动。

## 硬件安全三条

1. 接线、改线一律断电；上电前确认 VCC/GND 不短路。
2. 数码管/点阵不要长时间全亮大电流。
3. 下载失败先查 BOOT0=0、NRST、串口 TX/RX 与共地。

## 与十级实训的对应

| 级 | 使用引脚 |
|---|---|
| L1 | PA0 |
| L2 | PA0..PA7 |
| L3 | PB0..PB7 + PA6/PA7/PB1 |
| L4 | PB12..PB15 (行) + PB8..PB11 (列) + PB0..PB7 (段) |
| L5 | PA2/PA4/PA5 + PB0..PB7 + PA8/PA11/PA12 (独立键) |
| L6 | TIM2/TIM3 → PA0..PA7 |
| L7 | PA0..PA7 + PA3 (EXTI3) + TIM2 PWM |
| L8 | PB3/PB4/PA10/PB5 + TIM PWM |
| L9 | PA1 (ADC1) + PB6/PB7 (I2C1) |
| L10 | 综合：LED + 数码管 + 按键 + 定时器 |
