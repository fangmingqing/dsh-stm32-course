/* 教师参考实现 L7：EXTI 切换呼吸快慢 + PWM 呼吸灯 + 红外 NEC 解码（CubeIDE HAL） */
#include "main.h"
extern TIM_HandleTypeDef htim2;
static volatile int fast=0;
void HAL_GPIO_EXTI_Callback(uint16_t GPIO_Pin){
  if(GPIO_Pin==GPIO_PIN_3){ HAL_Delay(20); fast=!fast; }
}
static void ir_decode(void){
  /* 简化：在 PA3 EXTI 中记录下降沿间隔，识别 9ms 引导码后读 32 位；
     教学中要求学生用逻辑分析仪观察并补全 NEC 解码表。 */
}
int main(void){
  HAL_Init(); SystemClock_Config();
  HAL_TIM_PWM_Start(&htim2,TIM_CHANNEL_1);
  uint16_t duty=0; int dir=1;
  while(1){
    __HAL_TIM_SET_COMPARE(&htim2,TIM_CHANNEL_1,duty);
    duty += dir*10;
    if(duty>=1000){duty=1000;dir=-1;}
    if(duty<=0){duty=0;dir=1;}
    HAL_Delay(fast?2:6);
    ir_decode();
  }
}
