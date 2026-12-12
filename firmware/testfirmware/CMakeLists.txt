# Test-Firmware HZA-12 (Inbetriebnahme ohne KNX). Bauen: siehe README.md
cmake_minimum_required(VERSION 3.13)
set(PICO_BOARD pico)
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)
project(hza12_test C CXX ASM)
set(CMAKE_C_STANDARD 11)
pico_sdk_init()
add_executable(hza12_test main.c)
pico_generate_pio_header(hza12_test ${CMAKE_CURRENT_LIST_DIR}/ws2812.pio)
target_compile_definitions(hza12_test PRIVATE
    PICO_XOSC_STARTUP_DELAY_MULTIPLIER=64      # Quarz der Front braucht länger zum Anschwingen
    PICO_FLASH_SIZE_BYTES=16777216)
target_link_libraries(hza12_test pico_stdlib hardware_spi hardware_i2c hardware_adc hardware_pio)
pico_enable_stdio_usb(hza12_test 1)
pico_enable_stdio_uart(hza12_test 0)
pico_add_extra_outputs(hza12_test)
