PROJECT := daq_dht11_test
COMMON := ../../common
BUILD := build

TOOLCHAIN_ROOT ?=
EXE_SUFFIX ?=
ifneq ($(strip $(TOOLCHAIN_ROOT)),)
CC := $(TOOLCHAIN_ROOT)/bin/arm-none-eabi-gcc$(EXE_SUFFIX)
OBJCOPY := $(TOOLCHAIN_ROOT)/bin/arm-none-eabi-objcopy$(EXE_SUFFIX)
SIZE := $(TOOLCHAIN_ROOT)/bin/arm-none-eabi-size$(EXE_SUFFIX)
else
CC := arm-none-eabi-gcc
OBJCOPY := arm-none-eabi-objcopy
SIZE := arm-none-eabi-size
endif

CPU_FLAGS := -mcpu=cortex-m3 -mthumb
CFLAGS := $(CPU_FLAGS) -std=gnu11 -Os -ffreestanding -ffunction-sections -fdata-sections -Wall -Wextra -Werror -I$(COMMON)/include
LDFLAGS := $(CPU_FLAGS) -nostdlib -T$(COMMON)/linker.ld -Wl,--gc-sections -Wl,-Map=$(BUILD)/$(PROJECT).map
OBJECTS := $(BUILD)/main.o $(BUILD)/board.o $(BUILD)/startup.o

.PHONY: all clean

all: $(BUILD)/$(PROJECT).elf $(BUILD)/$(PROJECT).hex $(BUILD)/$(PROJECT).bin
	$(SIZE) $(BUILD)/$(PROJECT).elf

$(BUILD):
	mkdir -p $(BUILD)

$(BUILD)/main.o: main.c | $(BUILD)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/board.o: $(COMMON)/src/board.c | $(BUILD)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD)/startup.o: $(COMMON)/src/startup.c | $(BUILD)
	$(CC) $(CFLAGS) -Wno-override-init -c $< -o $@

$(BUILD)/$(PROJECT).elf: $(OBJECTS) $(COMMON)/linker.ld
	$(CC) $(OBJECTS) $(LDFLAGS) -o $@

$(BUILD)/$(PROJECT).hex: $(BUILD)/$(PROJECT).elf
	$(OBJCOPY) -O ihex $< $@

$(BUILD)/$(PROJECT).bin: $(BUILD)/$(PROJECT).elf
	$(OBJCOPY) -O binary $< $@

clean:
	rm -rf $(BUILD)
