/* 教师参考实现 L3：8位数码管动态扫描显示递增计数（CubeIDE HAL） */
#include "main.h"
static const uint8_t seg[10]={0x3F,0x06,0x5B,0x4F,0x66,0x6D,0x7D,0x07,0x7F,0x6F};
static void set_digit(int i){
  HAL_GPIO_WritePin(GPIOA,GPIO_PIN_6,(i&1)?GPIO_PIN_SET:GPIO_PIN_RESET);
  HAL_GPIO_WritePin(GPIOA,GPIO_PIN_7,(i&2)?GPIO_PIN_SET:GPIO_PIN_RESET);
  HAL_GPIO_WritePin(GPIOB,GPIO_PIN_1,(i&4)?GPIO_PIN_SET:GPIO_PIN_RESET);
}
int main(void){
  HAL_Init(); SystemClock_Config();
  __HAL_RCC_GPIOA_CLK_ENABLE(); __HAL_RCC_GPIOB_CLK_ENABLE();
  GPIO_InitTypeDef g={0}; g.Mode=GPIO_MODE_OUTPUT_PP;
  g.Pin=0x00FF; HAL_GPIO_Init(GPIOB,&g);
  g.Pin=GPIO_PIN_6|GPIO_PIN_7; HAL_GPIO_Init(GPIOA,&g);
  g.Pin=GPIO_PIN_1; HAL_GPIO_Init(GPIOB,&g);
  uint32_t num=0;
  while(1){
    for(int i=0;i<8;i++){
      HAL_GPIO_WritePin(GPIOB,0x00FF,GPIO_PIN_RESET);
      set_digit(i);
      uint32_t d=1; for(int k=0;k<(7-i);k++) d*=10;
      HAL_GPIO_WritePin(GPIOB,seg[(num/d)%10],GPIO_PIN_SET);
      HAL_Delay(2);
    }
    if(++num>99999999UL) num=0;
  }
}
