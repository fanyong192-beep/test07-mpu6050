"""
ESP32-C3 MPU6050 驱动使用示例
================================

本示例演示如何使用 MPU6050 驱动库读取传感器数据并通过 ESP32-C3 的 UART1 输出。

硬件连接：
- MPU6050 SCL -> GPIO6
- MPU6050 SDA -> GPIO7  
- UART1 TX -> GPIO4 (用于数据输出)
- UART1 RX -> GPIO5 (可选，用于接收命令)

演示功能：
- I2C 初始化和设备检测
- 读取带重力过滤的加速度数据
- 读取原始加速度数据
- 读取陀螺仪数据
- 读取温度数据
- 静止时快速归零
- UART 数据输出（CSV 格式）

数据含义说明：
- 运动加速度 (Motion Acceleration): 经过软件重力过滤后的加速度，表示纯运动分量，静止时应接近0g
- 原始加速度 (Raw Acceleration): 传感器直接读取的原始数据，包含重力分量
- 陀螺仪数据 (Gyroscope): 角速度测量值，单位度/秒
- 温度 (Temperature): 传感器温度，单位摄氏度
"""

import machine
import time
from mpu6050 import MPU6050

def main():
    # 初始化 I2C 总线 (SCL=GPIO6, SDA=GPIO7)
    i2c = machine.I2C(0, scl=machine.Pin(6), sda=machine.Pin(7), freq=400000)
    
    # 初始化 UART1 (TX=GPIO4, RX=GPIO5) 用于数据输出
    uart1 = machine.UART(1, baudrate=115200, tx=machine.Pin(4), rx=machine.Pin(5))
    
    # 扫描 I2C 设备
    devices = i2c.scan()
    print("检测到的 I2C 设备:", [hex(device) for device in devices])
    
    # 检查 MPU6050 是否存在 (地址 0x68 或 0x69)
    if 0x68 not in devices and 0x69 not in devices:
        print("错误: 未找到 MPU6050 传感器!")
        return
    
    # 创建 MPU6050 实例
    mpu = MPU6050(i2c)
    print("MPU6050 初始化成功!")
    print("软件过滤已启用 - 静止时加速度应接近0g")
    print("开始传感器数据读取和 UART1 输出...")
    print("数据格式: 运动加速度X,运动加速度Y,运动加速度Z,原始加速度X,原始加速度Y,原始加速度Z,陀螺仪X,陀螺仪Y,陀螺仪Z,温度")
    print("-" * 90)
    
    # 等待传感器稳定
    print("等待传感器稳定...")
    time.sleep(2)
    
    try:
        while True:
            # 方法1: 读取所有传感器数据（包含原始加速度）
            motion_accel, raw_accel, gyro, temp = mpu.read_all_with_raw()
            
            # 构建逗号分隔的数据字符串
            data_str = "{:.3f},{:.3f},{:.3f},{:.3f},{:.3f},{:.3f},{:.2f},{:.2f},{:.2f},{:.1f}".format(
                motion_accel[0], motion_accel[1], motion_accel[2],  # 运动加速度 X,Y,Z (g) - 重力过滤后
                raw_accel[0], raw_accel[1], raw_accel[2],          # 原始加速度 X,Y,Z (g)
                gyro[0], gyro[1], gyro[2],                         # 陀螺仪 X,Y,Z (°/s)
                temp                                               # 温度 (°C)
            )
            
            # 通过 UART1 发送数据
            uart1.write(data_str + '\n')
            
            # 可选：打印详细数据到默认串口用于调试
            # 取消注释以下行以查看详细输出
            # print("运动加速度: X:{:.3f}g, Y:{:.3f}g, Z:{:.3f}g".format(motion_accel[0], motion_accel[1], motion_accel[2]))
            # print("原始加速度: X:{:.3f}g, Y:{:.3f}g, Z:{:.3f}g".format(raw_accel[0], raw_accel[1], raw_accel[2]))
            # print("陀螺仪: X:{:.2f}°/s, Y:{:.2f}°/s, Z:{:.2f}°/s".format(gyro[0], gyro[1], gyro[2]))
            # print("温度: {:.1f}°C".format(temp))
            # print("UART1 输出: " + data_str)
            # print("-" * 50)
            
            # 短延迟以获得稳定读数
            time.sleep(0.01)
            
    except KeyboardInterrupt:
        print("\n程序结束")

# 如果此文件直接执行则运行示例
if __name__ == "__main__":
    main()
