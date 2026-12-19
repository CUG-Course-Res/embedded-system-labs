# Overview

本仓库用于保存 2026 Fall 嵌入式系统课程的三次作业和一次大作业 .

## Project Structure

- [./common/](./common/) : 共享的 STM32F103ZET6 启动代码、寄存器定义和板级驱动
- [./homework-01-intro/](./homework-01-intro/) : 作业 1 : LED 闪烁逻辑
- [./homework-02-GPIO/](./homework-02-GPIO/) : 作业 2 : GPIO 按键输入与 LED 控制
- [./homework-03-Interrupt/](./homework-03-Interrupt/) : 作业 3 : 基于中断的按键与 LED 控制
- [./daq_system/](./daq_system/) : 课程大作业 : 数据采集系统

## Documentation Conventions

- 根 README 只维护课程内容的入口导航 .
- 每个作业或项目的具体要求、验收标准和实现记录维护在对应目录中 .
- 后续新增的代码、实验记录和报告应放在所属作业或项目目录中 , 不把具体实现细节堆回根 README .

## Environment

本项目面向 `STM32F103ZET6` 开发板 , 板上带有 CH340 USB 转串口芯片 . 作业 1 至作业 3 只使用开发板自带的 LED 和按键 , 不需要连接 DHT11 或其他外部器件 .

Mac 端需要安装 ARM GNU Toolchain 和 STM32 串口烧录工具 :

```sh
brew install arm-none-eabi-gcc stm32flash
```

检查工具是否可用 :

```sh
arm-none-eabi-gcc --version
arm-none-eabi-objcopy --version
arm-none-eabi-size --version
stm32flash -h
```

开发板使用右上角标有 `ISP烧录` 的 USB 接口 . 串口设备通常类似 `/dev/cu.wchusbserial1140` , 具体名称可以用下面的命令查看 :

```sh
ls /dev/cu.wchusbserial*
```

## Quick Start

### 启动脚的含义

开发板右上角有两组启动排针 , 分别标有 `3V3 / BOOT0 / GND` 和 `3V3 / BOOT1 / GND` .

- `3V3` 是 3.3 V 电源电平 .
- `GND` 是电路的地 , 作为电平判断的参考 .
- `BOOT0` 和 `BOOT1` 是 STM32 复位时读取的启动模式选择脚 .
- `RS` 是开发板左下角的复位按键 . 按下并松开它会让 MCU 重新启动 , 同时重新读取 `BOOT0` 和 `BOOT1` .

烧录 STM32 内置串口 Bootloader 时 , 使用下面的电平组合 :

- `BOOT0 -> 3V3` : 让芯片进入系统 Bootloader .
- `BOOT1 -> GND` : 选择串口 ISP 烧录模式 .

这两根线只是烧录时的启动设置 , 不是作业电路的一部分 . 移动跳线前必须先拔掉 USB 断电 , 不能把 `3V3` 和 `GND` 直接短接 .

### 烧录一个作业

下面以作业 1 为例 :

1. 关闭可能占用串口的串口监视器 .
2. 拔掉 USB , 将 `BOOT0` 接到 `3V3` , 将 `BOOT1` 接到 `GND` .
3. 插回 `ISP烧录` USB 线 , 按一下 `RS` .
4. 在作业目录中编译并烧录 :

```sh
cd /Users/zelong/Desktop/class/Embedded-system/Embedded-system-labs/homework-01-intro
make
stm32flash -b 115200 -w build/homework_01.hex -v /dev/cu.wchusbserial1140
```

看到 `Wrote and verified ... (100.00%) Done.` 表示写入和校验都成功 .

### 从 Flash 运行程序

烧录完成后 , 芯片仍然保持在 Bootloader 启动模式 . 需要先拔掉 USB 断电 , 再将 `BOOT0` 改接到 `GND` ; `BOOT1` 可以继续接 `GND` . 重新插入 USB 后按一下 `RS` , STM32 就会从内部 Flash 运行刚才烧录的作业 .

作业 1 的预期现象是 LED0 和 LED1 交替闪烁约 10 个周期 , 然后同时亮灭约 10 个周期 , 并持续重复 . 作业 2 和作业 3 只需要替换对应目录和固件文件 , 烧录流程相同 .
