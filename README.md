# STM32 嵌入式课程教练

把《STM32F103C8T6 嵌入式系统技术与应用》的十级学习路径装进 DSH：
学情诊断、知识关卡、实训判分、学习档案。学生说“开始学习 STM32”即可。

- 开发者：珠海城市职业技术学院 方明清
- npm：`@mingqing_fang/dsh-stm32-course`
- 最新版本：`1.0.0`
- Discover 索引：`https://fangmingqing.github.io/dsh-stm32-course/dsh-index.json`
- 社区市场来源：`https://fangmingqing.github.io/dsh-stm32-course/catalog/catalog-source.json`

## 安装

在 DSH Desktop 二选一：

- **插件 → 发现 → 索引源**：添加 `https://fangmingqing.github.io/dsh-stm32-course/dsh-index.json`
- **设置 → 插件 → 插件市场 → 来源**：添加 `https://fangmingqing.github.io/dsh-stm32-course/catalog/catalog-source.json`

然后搜索“STM32”安装；装完**新开一个会话**说“开始学习 STM32”。

## 它做什么

| 能力 | 说明 |
|---|---|
| 十级路径 | LED → 跑马灯 → 数码管 → 矩阵按键 → 点阵 → 定时器 → 外部中断/PWM/红外 → 电机 → ADC/EEPROM → 综合 |
| 双关卡 | 每级先过知识关，再做实训；机器判分 60 + 证据 30 + 追问 10 |
| 学情分析 | 12 题入学诊断决定起点 |
| 学习档案 | `course-progress.stm32-course.json`，与 STC51 课程互不冲突 |
| 报告 | 一条命令导出一页纸 docx/pdf |

## 多课程共存

与 STC51 课程技能共用工作区时，两门课的进度文件、交接文件各自带技能 ID 命名空间：

- `course-progress.stc51-course.json` / `course-progress.stm32-course.json`
- `reports/上次会话.stc51-course.md` / `reports/上次会话.stm32-course.md`

互不覆盖。

## 要求

- DSH ≥ 0.2.2（预发布兼容）
- 工具链 STM32CubeIDE（HAL + arm-none-eabi-gcc）；开发板普中精灵 1

## 许可

MIT
