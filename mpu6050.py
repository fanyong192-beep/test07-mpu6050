"""
MPU6050 MicroPython 驱动库 for ESP32-C3
========================================

专为 ESP32-C3 设计的 MPU6050 六轴运动跟踪设备 MicroPython 驱动库。
包含软件重力过滤算法，实现快速归零功能。

特性：
- 读取加速度计数据（X, Y, Z 轴） - 包括原始数据和过滤后数据
- 读取陀螺仪数据（X, Y, Z 轴）
- 读取温度数据
- 软件重力过滤，用于运动检测
- 静止时快速归零
- I2C 通信支持

数据含义说明：
- 加速度原始数据：包含重力影响的原始加速度值（单位：g）
- 运动加速度：过滤重力后的纯运动加速度（单位：g）
- 陀螺仪数据：角速度（单位：度/秒）
- 温度数据：摄氏度（单位：°C）

作者：您的姓名
许可证：MIT
版本：1.0.1
"""

import machine
import time

class MPU6050:
    """MPU6050 六轴运动跟踪传感器驱动"""
    
    def __init__(self, i2c, addr=0x68):
        """
        初始化 MPU6050 传感器
        
        参数：
            i2c: I2C 总线实例
            addr: I2C 设备地址（默认 0x68）
        """
        self.i2c = i2c
        self.addr = addr
        self.wake_up()
        self.setup_hpf()
        
        # 软件滤波参数 - 用于估计和减去重力分量
        self.gravity_x = 0.0
        self.gravity_y = 0.0
        self.gravity_z = 0.0
        self.alpha = 0.8  # 低通滤波器系数，用于快速归零
        
    def wake_up(self):
        """唤醒 MPU6050 从睡眠模式"""
        # 唤醒 MPU6050，设置电源管理寄存器(0x6B)为0
        self.i2c.writeto_mem(self.addr, 0x6B, b'\x00')
        time.sleep(0.1)
        
    def setup_hpf(self):
        """
        配置 MPU6050 内置高通滤波器
        
        加速度计配置寄存器(0x1C):
        - 位3-4: 高通滤波器配置 (ACCEL_HPF)
        - 位0-2: 加速度计量程 (AFS_SEL)
        
        高通滤波器设置选项:
        0: 关闭 (复位值)
        1: 5Hz
        2: 2.5Hz  
        3: 1.25Hz
        4: 0.63Hz
        7: 保持当前加速度计值作为参考 (用于运动检测)
        """
        # 设置加速度计量程为±8g (AFS_SEL=2, 灵敏度4096 LSB/g)
        # 同时设置高通滤波器为5Hz (ACCEL_HPF=1)
        # 寄存器值: 00010010 = 0x12
        self.i2c.writeto_mem(self.addr, 0x1C, b'\x12')
        time.sleep(0.1)
        
        # 配置寄存器(0x1A): 设置数字低通滤波器
        # 位0-2: 数字低通滤波器配置
        # 设置为5Hz低通滤波 (值6)
        self.i2c.writeto_mem(self.addr, 0x1A, b'\x06')
        time.sleep(0.1)
        
    def read_accel_raw(self):
        """读取原始加速度计数据（包含重力）"""
        # 读取加速度计数据 (寄存器0x3B-0x40)
        data = self.i2c.readfrom_mem(self.addr, 0x3B, 6)
        
        # 将原始数据转换为有符号整数
        accel_x = self.bytes_to_int(data[0], data[1])
        accel_y = self.bytes_to_int(data[2], data[3]) 
        accel_z = self.bytes_to_int(data[4], data[5])
        
        # 转换为g值 (已设置量程为±8g, 灵敏度4096 LSB/g)
        accel_x_g = accel_x / 4096.0
        accel_y_g = accel_y / 4096.0
        accel_z_g = accel_z / 4096.0
        
        return accel_x_g, accel_y_g, accel_z_g
        
    def read_accel(self):
        """读取加速度计数据（使用软件算法过滤重力分量）"""
        # 读取原始数据
        accel_x, accel_y, accel_z = self.read_accel_raw()
        
        # 使用互补滤波器估计重力分量
        # 低通滤波器：更新重力估计（缓慢变化）
        self.gravity_x = self.alpha * self.gravity_x + (1 - self.alpha) * accel_x
        self.gravity_y = self.alpha * self.gravity_y + (1 - self.alpha) * accel_y
        self.gravity_z = self.alpha * self.gravity_z + (1 - self.alpha) * accel_z
        
        # 高通滤波器：从原始数据中减去重力分量，得到运动加速度
        motion_x = accel_x - self.gravity_x
        motion_y = accel_y - self.gravity_y
        motion_z = accel_z - self.gravity_z
        
        return motion_x, motion_y, motion_z
        
    def read_gyro(self):
        """读取陀螺仪数据"""
        # 读取陀螺仪数据 (寄存器0x43-0x48)
        data = self.i2c.readfrom_mem(self.addr, 0x43, 6)
        
        # 将原始数据转换为有符号整数
        gyro_x = self.bytes_to_int(data[0], data[1])
        gyro_y = self.bytes_to_int(data[2], data[3])
        gyro_z = self.bytes_to_int(data[4], data[5])
        
        # 转换为度/秒 (MPU6050默认量程为±250°/s, 灵敏度131 LSB/°/s)
        gyro_x_dps = gyro_x / 131.0
        gyro_y_dps = gyro_y / 131.0
        gyro_z_dps = gyro_z / 131.0
        
        return gyro_x_dps, gyro_y_dps, gyro_z_dps
        
    def read_temp(self):
        """读取温度数据"""
        # 读取温度数据 (寄存器0x41-0x42)
        data = self.i2c.readfrom_mem(self.addr, 0x41, 2)
        temp_raw = self.bytes_to_int(data[0], data[1])
        
        # 转换为摄氏度
        temp_c = (temp_raw / 340.0) + 36.53
        return temp_c
        
    def bytes_to_int(self, high, low):
        """将两个字节转换为有符号整数"""
        value = (high << 8) | low
        if value > 32767:  # 检查是否为负数 (2的补码)
            value = value - 65536
        return value
        
    def read_all(self):
        """读取所有传感器数据"""
        accel = self.read_accel()
        gyro = self.read_gyro()
        temp = self.read_temp()
        return accel, gyro, temp
        
    def read_all_with_raw(self):
        """读取所有传感器数据，包括原始加速度数据"""
        accel_raw = self.read_accel_raw()
        accel = self.read_accel()
        gyro = self.read_gyro()
        temp = self.read_temp()
        return accel_raw, accel, gyro, temp
