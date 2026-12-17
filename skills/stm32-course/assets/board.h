/* board.h -- 普中精灵1开发板引脚映射（STM32F103C8T6 / CubeIDE HAL）
 * 依据：精灵1核心板.pdf + 精灵1底板.pdf
 * 学生只改 *_ACTIVE 即可适配极性；其余宏不要改。
 */
#ifndef __BOARD_H
#define __BOARD_H

#include "stm32f1xx_hal.h"

/* ===== LED：PA0..PA7，经 ULN2003 反向，高电平点亮 ===== */
#define LED_PORT              GPIOA
#define LED1_PIN              GPIO_PIN_0
#define LED2_PIN              GPIO_PIN_1
#define LED3_PIN              GPIO_PIN_2
#define LED4_PIN              GPIO_PIN_3
#define LED5_PIN              GPIO_PIN_4
#define LED6_PIN              GPIO_PIN_5
#define LED7_PIN              GPIO_PIN_6
#define LED8_PIN              GPIO_PIN_7
#define LED_ALL_PIN           (GPIO_PIN_0|GPIO_PIN_1|GPIO_PIN_2|GPIO_PIN_3|\
                               GPIO_PIN_4|GPIO_PIN_5|GPIO_PIN_6|GPIO_PIN_7)
#define LED_ON                1
#define LED_OFF               0
#define LED_ACTIVE            GPIO_PIN_SET   /* 高电平点亮；若相反改 GPIO_PIN_RESET */
#define LED_INACTIVE          GPIO_PIN_RESET

/* ===== 数码管段码：PB0..PB7，经 74HC245，共阴，高电平点亮 ===== */
#define SEG_PORT              GPIOB
#define SEG_ALL_PIN           (GPIO_PIN_0|GPIO_PIN_1|GPIO_PIN_2|GPIO_PIN_3|\
                               GPIO_PIN_4|GPIO_PIN_5|GPIO_PIN_6|GPIO_PIN_7)
#define SEG_ACTIVE            GPIO_PIN_SET

/* ===== 数码管位选：74HC138 输入 LSA=PA6, LSB=PA7, LSC=PB1，低有效 Y0..Y7 ===== */
#define LSA_PORT              GPIOA
#define LSA_PIN               GPIO_PIN_6
#define LSB_PORT              GPIOA
#define LSB_PIN               GPIO_PIN_7
#define LSC_PORT              GPIOB
#define LSC_PIN               GPIO_PIN_1

/* ===== 独立按键：按下低电平 ===== */
#define KEY1_PORT             GPIOA
#define KEY1_PIN              GPIO_PIN_8
#define KEY2_PORT             GPIOA
#define KEY2_PIN              GPIO_PIN_11
#define KEY3_PORT             GPIOA
#define KEY3_PIN              GPIO_PIN_12
#define KEY4_PORT             GPIOA
#define KEY4_PIN              GPIO_PIN_15
#define KEY_PRESSED           GPIO_PIN_RESET

/* ===== 4x4 矩阵按键：行 PB12..PB15，列 PB8..PB11 ===== */
#define KEY_H_PORT            GPIOB
#define KEY_H1_PIN            GPIO_PIN_12
#define KEY_H2_PIN            GPIO_PIN_13
#define KEY_H3_PIN            GPIO_PIN_14
#define KEY_H4_PIN            GPIO_PIN_15
#define KEY_L_PORT            GPIOB
#define KEY_L1_PIN            GPIO_PIN_8
#define KEY_L2_PIN            GPIO_PIN_9
#define KEY_L3_PIN            GPIO_PIN_10
#define KEY_L4_PIN            GPIO_PIN_11

/* ===== 8x8 点阵：74HC595 串行，行 PB0..PB7 ===== */
#define MATRIX_SER_PORT       GPIOA
#define MATRIX_SER_PIN        GPIO_PIN_2    /* 595_SER */
#define MATRIX_RCLK_PORT      GPIOA
#define MATRIX_RCLK_PIN       GPIO_PIN_4    /* 595_RCLK */
#define MATRIX_SRCLK_PORT     GPIOA
#define MATRIX_SRCLK_PIN      GPIO_PIN_5    /* 595_SRCLK */
#define MATRIX_ROW_PORT       GPIOB         /* ROW1..ROW8 = PB0..PB7 */
#define MATRIX_ROW_ACTIVE     GPIO_PIN_SET  /* 行经 ULN2003，高电平选中 */

/* ===== ADC / I2C / 电机 / 红外 ===== */
#define ADC_PORT              GPIOA
#define ADC_PIN               GPIO_PIN_1    /* ADC1_IN1 */
#define I2C_SCL_PORT          GPIOB
#define I2C_SCL_PIN           GPIO_PIN_6
#define I2C_SDA_PORT          GPIOB
#define I2C_SDA_PIN           GPIO_PIN_7
#define IR_PORT               GPIOA
#define IR_PIN                GPIO_PIN_3    /* EXTI3 */
#define MOTOR_IN1_PORT        GPIOB
#define MOTOR_IN1_PIN         GPIO_PIN_3
#define MOTOR_IN2_PORT        GPIOB
#define MOTOR_IN2_PIN         GPIO_PIN_4
#define MOTOR_IN3_PORT        GPIOA
#define MOTOR_IN3_PIN         GPIO_PIN_10
#define MOTOR_IN4_PORT        GPIOB
#define MOTOR_IN4_PIN         GPIO_PIN_5

/* ===== 蜂鸣器（与矩阵行4 复用） ===== */
#define BEEP_PORT             GPIOB
#define BEEP_PIN              GPIO_PIN_15

/* 工具：写一个 8 位模式到 LED（bit0→PA0/LED1 ... bit7→PA7/LED8） */
static inline void board_led_write(uint8_t pattern) {
    HAL_GPIO_WritePin(LED_PORT, LED_ALL_PIN, LED_INACTIVE);
    for (int _i = 0; _i < 8; _i++) {
        if (pattern & (1U << _i))
            HAL_GPIO_WritePin(LED_PORT, (uint16_t)(1U << _i), LED_ACTIVE);
    }
}

#endif /* __BOARD_H */
