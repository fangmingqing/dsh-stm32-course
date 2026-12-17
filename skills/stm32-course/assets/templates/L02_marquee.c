/* 教师参考实现 L2：三种跑马灯花样（CubeIDE HAL） */
#include "main.h"
static const uint16_t pat[3][8] = {
  {0x0001,0x0002,0x0004,0x0008,0x0010,0x0020,0x0040,0x0080},
  {0x0080,0x0040,0x0020,0x0010,0x0008,0x0004,0x0002,0x0001},
  {0x0001,0x0002,0x0004,0x0008,0x0080,0x0040,0x0020,0x0010}
};
int main(void) {
  HAL_Init(); SystemClock_Config(); __HAL_RCC_GPIOA_CLK_ENABLE();
  GPIO_InitTypeDef g = {0}; g.Pin=0x00FF; g.Mode=GPIO_MODE_OUTPUT_PP; HAL_GPIO_Init(GPIOA,&g);
  int mode=0, idx=0;
  while(1){
    HAL_GPIO_WritePin(GPIOA, 0x00FF, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOA, pat[mode][idx], GPIO_PIN_SET);
    HAL_Delay(200);
    if(++idx>=8){idx=0; if(++mode>=3) mode=0;}
  }
}
