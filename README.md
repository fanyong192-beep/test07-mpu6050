# ESP32-C3 MPU6050 MicroPython 驱动

专为 ESP32-C3 设计的轻量级 MPU6050 6轴运动跟踪设备 MicroPython 驱动，具有先进的软件重力过滤和快速归零功能。

## 特性

- 📡 **I2C 通信**: 简单的 ESP32-C3 I2C 接口
- 🎯 **运动检测**: 软件重力过滤，提供纯运动加速度
- ⚡ **快速归零**: 静止时快速归零，不受方向影响
- 📊 **多传感器支持**: 
  - 3轴加速度计
  - 3轴陀螺仪
  - 温度传感器
- 🔧 **易于集成**: 单文件驱动，完整文档
- 🛡️ **错误处理**: 健壮的设备检测和通信错误处理
- 📈 **原始数据支持**: 提供原始加速度数据和过滤后数据

## 硬件要求

- ESP32-C3 开发板
- MPU6050 6轴运动跟踪传感器
- 面包板和跳线

### 引脚连接

| ESP32-C3 | MPU6050 | 功能 |
|----------|---------|------|
| GPIO6    | SCL     | I2C 时钟 |
| GPIO7    | SDA     | I2C 数据 |
| 3.3V     | VCC     | 电源 |
| GND      | GND     | 地线 |

*可选 UART 输出:*
- GPIO4 (TX) - 用于数据输出
- GPIO5 (RX) - 用于接收命令

## 快速开始

### 1. 安装

将 `mpu6050.py` 文件复制到你的 ESP32-C3 设备。

### 2. 基本用法

```python
import machine
from mpu6050 import MPU6050

# 初始化 I2C
i2c = machine.I2C(0, scl=machine.Pin(6), sda=machine.Pin(7), freq=400000)

# 创建 MPU6050 实例
mpu = MPU6050(i2c)

# 读取传感器数据（包含原始加速度）
motion_accel, raw_accel, gyro, temp = mpu.read_all_with_raw()

print(f"运动加速度: X:{motion_accel[0]:.3f}g, Y:{motion_accel[1]:.3f}g, Z:{motion_accel[2]:.3f}g")
print(f"原始加速度: X:{raw_accel[0]:.3f}g, Y:{raw_accel[1]:.3f}g, Z:{raw_accel[2]:.3f}g")
print(f"陀螺仪: X:{gyro[0]:.2f}°/s, Y:{gyro[1]:.2f}°/s, Z:{gyro[2]:.2f}°/s")
print(f"温度: {temp:.1f}°C")
```

### 3. 运行示例

将 `mpu6050.py` 和 `example.py` 复制到你的设备，然后运行：

```python
import example
```

## API 文档

### MPU6050 类

#### `MPU6050(i2c, addr=0x68)`
初始化 MPU6050 传感器。

- `i2c`: I2C 总线实例
- `addr`: I2C 设备地址 (默认 0x68)

#### 方法

- `read_accel_raw()`: 读取原始加速度数据（包含重力）
- `read_accel()`: 读取经过重力过滤的运动加速度
- `read_gyro()`: 读取陀螺仪数据（度/秒）
- `read_temp()`: 读取温度（摄氏度）
- `read_all()`: 一次性读取所有传感器数据（仅过滤后数据）
- `read_all_with_raw()`: 一次性读取所有传感器数据（包含原始加速度）

### 数据格式和含义说明

#### 加速度计
- **运动加速度 (Motion Acceleration)**: 
  - 单位: g (重力加速度)
  - 范围: ±8g (可配置)
  - 说明: 经过软件重力过滤后的加速度，表示纯运动分量，静止时应接近0g
  - 用途: 检测线性运动、震动、冲击等

- **原始加速度 (Raw Acceleration)**:
  - 单位: g (重力加速度) 
  - 范围: ±8g (可配置)
  - 说明: 传感器直接读取的原始数据，包含重力分量
  - 用途: 姿态检测、倾斜角度计算、原始数据分析

#### 陀螺仪
- 单位: 度/秒 (°/s)
- 范围: ±250°/s (默认)
- 说明: 角速度测量值，表示旋转速度
- 用途: 检测旋转运动、角速度测量

#### 温度
- 单位: 摄氏度 (°C)
- 说明: 传感器内部温度
- 用途: 温度补偿、环境监测

## 高级功能

### 重力过滤算法

驱动使用互补滤波器算法分离运动加速度和重力：

```python
# 低通滤波器用于重力估计
gravity = alpha * previous_gravity + (1 - alpha) * current_acceleration

# 高通滤波器用于运动检测
motion_acceleration = current_acceleration - gravity
```

### 快速归零

滤波器系数 (`alpha = 0.8`) 针对快速响应进行了优化：
- **快速适应**: 快速调整到新的方向
- **稳定归零**: 静止时保持零输出
- **运动灵敏度**: 保持实际运动检测能力

## 示例应用

### 运动检测
```python
motion_accel, _, _, _ = mpu.read_all_with_raw()
motion_magnitude = (motion_accel[0]**2 + motion_accel[1]**2 + motion_accel[2]**2)**0.5

if motion_magnitude > 0.1:  # 阈值 (g)
    print("检测到运动!")
```

### 姿态监测
```python
motion_accel, raw_accel, gyro, temp = mpu.read_all_with_raw()
# 使用陀螺仪监测方向变化
# 使用过滤后的加速度计监测线性运动
# 使用原始加速度计算倾斜角度
```

### 倾斜角度计算（使用原始加速度）
```python
import math

_, raw_accel, _, _ = mpu.read_all_with_raw()

# 计算相对于Z轴的倾斜角度
tilt_angle_x = math.atan2(raw_accel[0], math.sqrt(raw_accel[1]**2 + raw_accel[2]**2)) * 180 / math.pi
tilt_angle_y = math.atan2(raw_accel[1], math.sqrt(raw_accel[0]**2 + raw_accel[2]**2)) * 180 / math.pi

print(f"X轴倾斜角度: {tilt_angle_x:.1f}°")
print(f"Y轴倾斜角度: {tilt_angle_y:.1f}°")
```

### 数据记录
```python
import time

with open('motion_data.csv', 'w') as f:
    f.write("时间,运动加速度X,运动加速度Y,运动加速度Z,原始加速度X,原始加速度Y,原始加速度Z,陀螺仪X,陀螺仪Y,陀螺仪Z,温度\n")
    
    for i in range(1000):
        motion_accel, raw_accel, gyro, temp = mpu.read_all_with_raw()
        timestamp = time.time()
        f.write(f"{timestamp},{motion_accel[0]},{motion_accel[1]},{motion_accel[2]},{raw_accel[0]},{raw_accel[1]},{raw_accel[2]},{gyro[0]},{gyro[1]},{gyro[2]},{temp}\n")
        time.sleep(0.01)
```

## 故障排除

### 常见问题

1. **传感器未找到**
   - 检查 I2C 连接 (SCL=GPIO6, SDA=GPIO7)
   - 验证电源 (3.3V)
   - 运行 I2C 扫描检测设备

2. **数据噪声大**
   - 确保稳定的电源供应
   - 检查机械振动
   - 考虑添加硬件滤波电容

3. **响应缓慢**
   - 调整 MPU6050 类中的 `alpha` 参数
   - 较低的值 = 更快响应但更多噪声
   - 较高的值 = 更平滑但响应更慢

### 调试模式

取消注释 `example.py` 中的调试打印语句以获取详细输出：

```python
# 在 example.py 中取消注释这些行用于调试：
print("运动加速度: X:{:.3f}g, Y:{:.3f}g, Z:{:.3f}g".format(motion_accel[0], motion_accel[1], motion_accel[2]))
print("原始加速度: X:{:.3f}g, Y:{:.3f}g, Z:{:.3f}g".format(raw_accel[0], raw_accel[1], raw_accel[2]))
print("陀螺仪: X:{:.2f}°/s, Y:{:.2f}°/s, Z:{:.2f}°/s".format(gyro[0], gyro[1], gyro[2]))
```

## 许可证

MIT 许可证 - 可在个人和商业项目中使用。

## 贡献

欢迎贡献！请随时提交拉取请求或为错误和功能请求打开问题。

## 更新日志

### v1.1.0
- 添加原始加速度数据支持
- 添加 `read_all_with_raw()` 方法
- 完整的中文文档和数据含义说明

### v1.0.0
- 初始发布
- 带软件重力过滤的 MPU6050 驱动
- 快速归零功能
- 完整的文档和示例
