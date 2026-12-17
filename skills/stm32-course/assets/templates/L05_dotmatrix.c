/* 教师参考实现 L5：8x8 点阵姓名首字母 + 滚动/暂停/复位（CubeIDE HAL） */
#include "main.h"
/* 字模示例：字母 A（8字节，每字节一列） */
static const uint8_t font_A[8]={0x00,0x7E,0x11,0x11,0x11,0x7E,0x00,0x00};
static uint8_t frame[8];
static int offset=0, scrolling=0;
static void hc595_send(uint8_t dat){
  for(int i=0;i<8;i++){
    HAL_GPIO_WritePin(GPIOA,GPIO_PIN_2,(dat&0x80)?GPIO_PIN_SET:GPIO_PIN_RESET);
    dat<<=1;
    HAL_GPIO_WritePin(GPIOA,GPIO_PIN_5,GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOA,GPIO_PIN_5,GPIO_PIN_RESET);
  }
  HAL_GPIO_WritePin(GPIOA,GPIO_PIN_4,GPIO_PIN_SET);
  HAL_GPIO_WritePin(GPIOA,GPIO_PIN_4,GPIO_PIN_RESET);
}
static void show(void){
  for(int row=0;row<8;row++){
    hc595_send(frame[row]);
    HAL_GPIO_WritePin(GPIOB,1U<<row,GPIO_PIN_SET);
    HAL_Delay(1);
    HAL_GPIO_WritePin(GPIOB,1U<<row,GPIO_PIN_RESET);
  }
}
int main(void){
  HAL_Init(); SystemClock_Config();
  /* 初始化 PA2/PA4/PA5 输出、PB0..PB7 输出、PA8/PA11/PA12 输入 */
  for(int i=0;i<8;i++) frame[i]=font_A[i];
  while(1){
    if(HAL_GPIO_ReadPin(GPIOA,GPIO_PIN_8)==GPIO_PIN_RESET){HAL_Delay(20); scrolling=!scrolling;}
    if(HAL_GPIO_ReadPin(GPIOA,GPIO_PIN_11)==GPIO_PIN_RESET){HAL_Delay(20); offset=0; scrolling=0; for(int i=0;i<8;i++)frame[i]=font_A[i];}
    if(scrolling){ offset=(offset+1)%8; for(int i=0;i<8;i++) frame[i]=font_A[(i+offset)%8]; }
    show();
  }
}
