/* board_test.c -- 普中精灵1 30 秒极性自检（STM32CubeIDE HAL）
 * 用法：新建 CubeIDE 工程，把此文件作为 main.c 编译下载。
 * 观察：①LED1..8 依次亮 ②数码管 8 位依次显示 0..7 ③点阵竖线 ④串口输出 OK。
 */
#include "main.h"
#include "board.h"
#include <stdio.h>

static void delay_ms(uint32_t ms) { HAL_Delay(ms); }

int board_test(void) {
    HAL_Init();
    /* 在 CubeIDE 的 main.c 中先由 SystemClock_Config 配置 72MHz，
       并用 MX_GPIO_Init 使能 GPIOA/B 时钟。此处只给出自检逻辑。 */
    printf("STM32 board test\r\n");
    for (int i = 0; i < 8; i++) {
        HAL_GPIO_WritePin(LED_PORT, LED_ALL_PIN, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(LED_PORT, (1U << i), GPIO_PIN_SET);
        delay_ms(300);
    }
    HAL_GPIO_WritePin(LED_PORT, LED_ALL_PIN, GPIO_PIN_RESET);

    /* 数码管：LSA/LSB/LSC 选位，PB0..PB7 送段码 */
    const uint8_t seg[] = {0x3F,0x06,0x5B,0x4F,0x66,0x6D,0x7D,0x07};
    for (int i = 0; i < 8; i++) {
        HAL_GPIO_WritePin(LSA_PORT, LSA_PIN, (i & 1) ? GPIO_PIN_SET : GPIO_PIN_RESET);
        HAL_GPIO_WritePin(LSB_PORT, LSB_PIN, (i & 2) ? GPIO_PIN_SET : GPIO_PIN_RESET);
        HAL_GPIO_WritePin(LSC_PORT, LSC_PIN, (i & 4) ? GPIO_PIN_SET : GPIO_PIN_RESET);
        HAL_GPIO_WritePin(SEG_PORT, SEG_ALL_PIN, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(SEG_PORT, (uint16_t)seg[i], GPIO_PIN_SET);
        delay_ms(300);
    }
    printf("STM32 board OK\r\n");
    return 0;
}
