# Homework 01 : Introductory LED Control

## 任务目标

在完成实验板开发环境搭建后 , 通过修改程序逻辑实现两种 LED 闪烁模式 , 并让模式自动循环切换 .

## 功能要求

1. LED0 和 LED1 先交错闪烁 10 次 .
2. 交错闪烁完成后 , LED0 和 LED1 同步亮灭 10 次 .
3. 同步亮灭完成后 , 切换回交错闪烁 .
4. 按上述顺序持续循环 .

## 验收标准

- 可以清楚观察到交错闪烁和同步亮灭两种模式 .
- 每种模式均执行 10 次后再切换 .
- 两种模式能够按照规定顺序持续循环 .

## 实验记录建议

建议记录 LED 有效电平、闪烁周期、模式切换条件 , 以及最终验证结果 , 便于后续排查实验板配置与时序问题 .

## 当前实现

- 交错闪烁阶段 : LED0 和 LED1 以 150 ms 的半周期交替点亮 , 共执行 10 个周期 .
- 同步亮灭阶段 : LED0 和 LED1 同时点亮、同时熄灭 , 共执行 10 个周期 .
- 程序使用共享板级驱动 , 默认使用复位后的 8 MHz HSI 时钟 .

## 构建

需要安装 ARM GNU Toolchain , 并确保 `arm-none-eabi-gcc`、`arm-none-eabi-objcopy` 和 `arm-none-eabi-size` 在 PATH 中 .

在当前目录执行 :

```sh
make
```

构建结果位于 `./build/` , 其中 `./build/homework_01.hex` 可用于串口 ISP 下载 .

## 板上验证

这里不是在终端输入数字 `1` 运行 , 而是先把本作业编译成固件 , 再通过开发板上的 CH340 串口下载到 STM32F103ZET6 .

首次使用时安装工具 :

```sh
brew install arm-none-eabi-gcc stm32flash
```

下载前把 `BOOT0` 接到 `3.3V`、`BOOT1` 接到 `GND` , 然后按一次 `RESET` . 关闭可能占用串口的串口监视器 , 在任意目录执行下面这一行 :

```sh
cd /Users/zelong/Desktop/class/Embedded-system/Embedded-system-labs/homework-01-intro && make && stm32flash -b 115200 -w build/homework_01.hex -v /dev/cu.wchusbserial1140
```

命令成功后 , 把 `BOOT0` 改回 `GND` , 再按一次 `RESET` . 正常现象是 LED0 和 LED1 交替闪烁 10 个周期 , 随后同时亮灭 10 个周期 , 然后重复这个过程 . 这三个基础作业都不需要连接 DHT11 .

如果只想先检查能否编译 , 在本目录执行 :

```sh
make
```

成功后应生成 `./build/homework_01.elf`、`./build/homework_01.hex` 和 `./build/homework_01.bin` .
