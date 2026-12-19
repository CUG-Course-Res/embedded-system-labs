# Homework 02 : GPIO Key Input

## 任务目标

通过读取 GPIO 引脚状态 , 判断开发板上 KEY0 和 KEY1 的按下状态 , 并使用按键输入控制 LED 的显示行为 .

## 功能要求

1. 读取并识别 KEY0 的 GPIO 状态 .
2. 读取并识别 KEY1 的 GPIO 状态 .
3. 根据 KEY0 和 KEY1 的按键状态控制 LED 的闪烁方式 .
4. LED 的具体控制方式可以自行设计 , 但应在实验记录中说明按键与 LED 行为之间的对应关系 .

## 验收标准

- 能够正确区分 KEY0 和 KEY1 的按下状态 .
- 按键操作能够触发可观察的 LED 行为变化 .
- KEY0、KEY1 的控制逻辑清晰 , 且与实验记录中的说明一致 .

## 实现注意事项

- 根据开发板原理图确认按键和 LED 的有效电平 , 不要直接假设高电平或低电平代表有效 .
- 如实验板存在机械抖动 , 应根据实际现象增加适当的消抖处理 .

## 当前实现

- KEY0 按下并释放后切换 LED0 状态 .
- KEY1 按下并释放后切换 LED1 状态 .
- 程序使用上拉输入和 20 ms 按键消抖 , 并等待按键释放后再处理下一次输入 .

## 构建

需要安装 ARM GNU Toolchain , 并确保 `arm-none-eabi-gcc`、`arm-none-eabi-objcopy` 和 `arm-none-eabi-size` 在 PATH 中 .

在当前目录执行 :

```sh
make
```

构建结果位于 `./build/` , 其中 `./build/homework_02.hex` 可用于串口 ISP 下载 .

## 板上验证

首次使用时安装工具 :

```sh
brew install arm-none-eabi-gcc stm32flash
```

下载前把 `BOOT0` 接到 `3.3V`、`BOOT1` 接到 `GND` , 然后按一次 `RESET` . 关闭可能占用串口的串口监视器 , 在任意目录执行下面这一行 :

```sh
cd /Users/zelong/Desktop/class/Embedded-system/Embedded-system-labs/homework-02-GPIO && make && stm32flash -b 115200 -w build/homework_02.hex -v /dev/cu.wchusbserial1140
```

命令成功后 , 把 `BOOT0` 改回 `GND` , 再按一次 `RESET` . 上电后先不要按键 : 按下并释放 KEY0 一次 , LED0 应切换一次状态 ; 按下并释放 KEY1 一次 , LED1 应切换一次状态 . 再次按同一个按键 , 对应 LED 应再次切换 . 这三个基础作业都不需要连接 DHT11 .

如果只想先检查能否编译 , 在本目录执行 :

```sh
make
```

成功后应生成 `./build/homework_02.elf`、`./build/homework_02.hex` 和 `./build/homework_02.bin` .
