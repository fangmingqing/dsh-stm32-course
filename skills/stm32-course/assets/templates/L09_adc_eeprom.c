/* 教师参考实现 L9：ADC 电位器 + 24C02 掉电保存（CubeIDE HAL，软件 I2C） */
#include "main.h"
extern ADC_HandleTypeDef hadc1;
static void iic_start(void){/* PB6=SCL PB7=SDA，按 I2C 时序实现 */}
static void iic_write_byte(uint8_t b){/* 省略：教学时学生补全 */}
static void eeprom_write(uint8_t addr,uint8_t dat){
  iic_start(); iic_write_byte(0xA0); iic_write_byte(addr); iic_write_byte(dat); /* iic_stop */
}
int main(void){
  HAL_Init(); SystemClock_Config();
  uint32_t adc=0; float volts=0;
  while(1){
    HAL_ADC_Start(&hadc1);
    HAL_ADC_PollForConversion(&hadc1,100);
    adc=HAL_ADC_GetValue(&hadc1);
    volts=adc*3.3f/4095.0f;
    printf("ADC=%lu V=%.3f\r\n",adc,volts);
    if(HAL_GPIO_ReadPin(GPIOA,GPIO_PIN_8)==GPIO_PIN_RESET){
      HAL_Delay(20); eeprom_write(0x00,(uint8_t)adc>>4);
    }
    HAL_Delay(1000);
  }
}
