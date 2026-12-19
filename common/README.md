# Shared Board Support

这个目录提供三个基础作业共用的 STM32F103ZET6 板级支持代码 .

## Hardware Mapping

- LED0 : PB5 , 低电平点亮 .
- LED1 : PE5 , 低电平点亮 .
- KEY0 : PE4 , 上拉输入 , 按下为低电平 .
- KEY1 : PE3 , 上拉输入 , 按下为低电平 .
- 系统时钟 : 复位后的 8 MHz HSI .

## Contents

- `./include/stm32f103.h` : 最小寄存器地址和板级引脚定义 .
- `./include/board.h` : 时间、LED、按键和中断接口 .
- `./src/board.c` : SysTick、GPIO 和 EXTI 初始化 .
- `./src/startup.c` : 启动代码和中断向量表 .
- `./linker.ld` : STM32F103ZET6 的 512 KB Flash、64 KB RAM 链接布局 .

三个作业只依赖这里的最小支持层 , 不复制完整的 Windows/Keil 标准库工程 .
