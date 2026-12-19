# Homework 03 : GPIO Interrupts

## 任务目标

使用外部中断机制改进 GPIO 输入输出控制 , 避免仅依赖循环轮询按键状态 .

## 功能要求

1. 为开发板上的 KEY0 添加中断事件 .
2. 为开发板上的 KEY1 添加中断事件 .
3. 根据 KEY0 和 KEY1 的中断事件 , 分别控制 LED0 和 LED1 .
4. 为 LED0 和 LED1 设计不同的亮灭或闪烁方式 , 使中断触发后的效果可观察、可区分 .

## 验收标准

- KEY0 和 KEY1 均能正确触发对应的中断事件 .
- 中断事件能够改变 LED0 和 LED1 的显示状态 .
- LED0 和 LED1 的控制结果不同 , 且能够重复验证 .

## 实现注意事项

- 根据开发板原理图确认按键的有效电平和中断触发沿 .
- 中断服务函数应尽量短 , 只更新事件或状态 ; 具体的延时和持续闪烁逻辑建议放在主循环或定时任务中 .
- 如存在机械抖动 , 应结合实验现象设计消抖方案 , 避免一次按键产生多次误触发 .

## 当前实现

- KEY0 通过 EXTI4 中断切换 LED0 的闪烁状态 , 闪烁周期为 400 ms .
- KEY1 通过 EXTI3 中断切换 LED1 的闪烁状态 , 闪烁周期为 1000 ms .
- 中断服务函数只记录事件 , 具体闪烁由主循环根据 SysTick 节拍执行 , 并使用 50 ms 软件消抖 .

## 构建

需要安装 ARM GNU Toolchain , 并确保 `arm-none-eabi-gcc`、`arm-none-eabi-objcopy` 和 `arm-none-eabi-size` 在 PATH 中 .

在当前目录执行 :

```sh
make
```

构建结果位于 `./build/` , 其中 `./build/homework_03.hex` 可用于串口 ISP 下载 .

## 板上验证

首次使用时安装工具 :

```sh
brew install arm-none-eabi-gcc stm32flash
```

下载前把 `BOOT0` 接到 `3.3V`、`BOOT1` 接到 `GND` , 然后按一次 `RESET` . 关闭可能占用串口的串口监视器 , 在任意目录执行下面这一行 :

```sh
cd /Users/zelong/Desktop/class/Embedded-system/Embedded-system-labs/homework-03-Interrupt && make && stm32flash -b 115200 -w build/homework_03.hex -v /dev/cu.wchusbserial1140
```

命令成功后 , 把 `BOOT0` 改回 `GND` , 再按一次 `RESET` . 按下并释放 KEY0 一次 , LED0 应开始闪烁 ; 再按一次 KEY0 , LED0 应停止闪烁 . KEY1 对 LED1 也有相同的开始和停止作用 , 但 LED0 的闪烁周期约为 400 ms , LED1 的闪烁周期约为 1000 ms . 这三个基础作业都不需要连接 DHT11 .

如果只想先检查能否编译 , 在本目录执行 :

```sh
make
```

成功后应生成 `./build/homework_03.elf`、`./build/homework_03.hex` 和 `./build/homework_03.bin` .
