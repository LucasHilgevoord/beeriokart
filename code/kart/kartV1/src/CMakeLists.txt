# This file was automatically generated for projects
# without default 'CMakeLists.txt' file.

FILE(GLOB_RECURSE app_sources ${CMAKE_SOURCE_DIR}/src/*.*)

idf_component_register(
    SRCS 
        "main.c"
        "communication.c"
        "led.c"
        "steering.c"
        "throttle.c"
    INCLUDE_DIRS 
        "../include"
    REQUIRES 
        driver
        esp_wifi
        nvs_flash
        esp_hw_support
        vfs
)
