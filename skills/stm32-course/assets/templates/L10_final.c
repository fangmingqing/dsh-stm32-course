/* 教师参考实现 L10：综合状态机骨架（CubeIDE HAL） */
#include "main.h"
typedef enum {ST_IDLE, ST_DISPLAY, ST_SET, ST_ALARM} State;
static State state=ST_IDLE;
static void task_display(void){} static void task_adc(void){} static void task_key(void){}
int main(void){
  HAL_Init(); SystemClock_Config();
  while(1){
    task_key();
    switch(state){
      case ST_IDLE:    /* 等待按键 */ break;
      case ST_DISPLAY: task_display(); task_adc(); break;
      case ST_SET:     /* 设置阈值并写 EEPROM */ break;
      case ST_ALARM:   /* PWM/蜂鸣器报警 */ break;
    }
  }
}
