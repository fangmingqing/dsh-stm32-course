/* 教师参考实现 L8：直流电机方向 + PWM 调速（CubeIDE HAL） */
#include "main.h"
extern TIM_HandleTypeDef htim3;
static void set_dir(int forward){
  if(forward){
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_3,GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_4,GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOA,GPIO_PIN_10,GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_5,GPIO_PIN_RESET);
  } else {
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_3,GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_4,GPIO_PIN_SET);
    HAL_GPIO_WritePin(GPIOA,GPIO_PIN_10,GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_5,GPIO_PIN_SET);
  }
}
int main(void){
  HAL_Init(); SystemClock_Config(); set_dir(1);
  HAL_TIM_PWM_Start(&htim3,TIM_CHANNEL_1);
  uint16_t duty[4]={250,500,750,1000}; int i=0;
  while(1){
    __HAL_TIM_SET_COMPARE(&htim3,TIM_CHANNEL_1,duty[i]);
    HAL_Delay(2000);
    i=(i+1)%4;
    if(i==0) set_dir(!HAL_GPIO_ReadPin(GPIOB,GPIO_PIN_3));
  }
}
