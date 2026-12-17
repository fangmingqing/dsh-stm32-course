/* 教师参考实现 L6：TIM2=1s 控制 LED1-4，TIM3=3s 控制 LED5-8（CubeIDE HAL） */
#include "main.h"
extern TIM_HandleTypeDef htim2, htim3;
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim){
  if(htim->Instance==TIM2) HAL_GPIO_TogglePin(GPIOA,0x000F);
  if(htim->Instance==TIM3) HAL_GPIO_TogglePin(GPIOA,0x00F0);
}
int main(void){
  HAL_Init(); SystemClock_Config();
  /* CubeIDE 中配置 TIM2 ARR/PSC 得 1s，TIM3 得 3s，并开启 NVIC 中断 */
  HAL_TIM_Base_Start_IT(&htim2);
  HAL_TIM_Base_Start_IT(&htim3);
  while(1){}
}
