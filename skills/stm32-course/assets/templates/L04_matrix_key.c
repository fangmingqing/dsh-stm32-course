/* 教师参考实现 L4：4x4 矩阵按键显示 0-F（CubeIDE HAL） */
#include "main.h"
static const char map[16]={'0','1','2','3','4','5','6','7','8','9','A','B','C','D','E','F'};
static const uint8_t seg[16]={0x3F,0x06,0x5B,0x4F,0x66,0x6D,0x7D,0x07,0x7F,0x6F,0x77,0x7C,0x39,0x5E,0x79,0x71};
static int scan(void){
  const uint16_t rows[4]={GPIO_PIN_12,GPIO_PIN_13,GPIO_PIN_14,GPIO_PIN_15};
  const uint16_t cols[4]={GPIO_PIN_8,GPIO_PIN_9,GPIO_PIN_10,GPIO_PIN_11};
  for(int r=0;r<4;r++){
    HAL_GPIO_WritePin(GPIOB,rows[r],GPIO_PIN_RESET);
    for(int c=0;c<4;c++){
      if(HAL_GPIO_ReadPin(GPIOB,cols[c])==GPIO_PIN_RESET){
        HAL_Delay(20);
        if(HAL_GPIO_ReadPin(GPIOB,cols[c])==GPIO_PIN_RESET){
          while(HAL_GPIO_ReadPin(GPIOB,cols[c])==GPIO_PIN_RESET){}
          HAL_GPIO_WritePin(GPIOB,rows[r],GPIO_PIN_SET);
          return r*4+c;
        }
      }
    }
    HAL_GPIO_WritePin(GPIOB,rows[r],GPIO_PIN_SET);
  }
  return -1;
}
int main(void){
  HAL_Init(); SystemClock_Config(); __HAL_RCC_GPIOB_CLK_ENABLE();
  /* 行推挽输出、列上拉输入（在 CubeIDE 中配置或在此初始化） */
  while(1){
    int k=scan();
    if(k>=0){ HAL_GPIO_WritePin(GPIOB,0x00FF,seg[k]); }
  }
}
