# MYNOVA SmartPower Home Assistant 组件

此组件允许您将MYNOVA SmartPower设备集成到Home Assistant中。它提供对电源状态的控制，并显示各种传感器数据，如电压、电流、功率和温度。

## 功能

- 控制电源开关
- 监控输入电压、电流和功率
- 监控输出电压、电流和功率
- 监控温度（3个传感器）
- 监控风扇速度
- 监控运行时间
- 监控能量使用量（本月和上月）

## 安装

1. 将 `mynova_smartpower` 目录复制到您的Home Assistant `custom_components` 目录中。

2. 重启Home Assistant以加载组件。

## 配置

### 通过Home Assistant界面配置

1. 进入 **配置** > **集成**。
2. 点击 **+ 添加集成** 按钮。
3. 搜索 "MYNOVA SmartPower" 并选择它。
4. 输入您的MYNOVA SmartPower设备的IP地址。
5. 输入设备名称（可选）。
6. 点击 **提交**。

### 通过configuration.yaml配置

```yaml
mynova_smartpower:
  host: 192.168.1.100  # 您的MYNOVA SmartPower设备的IP地址
  name: MYNOVA SmartPower  # 可选名称
```

## 使用

配置完成后，组件将在Home Assistant中添加以下实体：

### 开关
- `switch.mynova_smartpower_power` - 控制电源状态

### 传感器
- `sensor.mynova_smartpower_input_voltage` - 输入电压
- `sensor.mynova_smartpower_input_current` - 输入电流
- `sensor.mynova_smartpower_input_power` - 输入功率
- `sensor.mynova_smartpower_output_voltage` - 输出电压
- `sensor.mynova_smartpower_output_current` - 输出电流
- `sensor.mynova_smartpower_output_power` - 输出功率
- `sensor.mynova_smartpower_temperature_1` - 温度1
- `sensor.mynova_smartpower_temperature_2` - 温度2
- `sensor.mynova_smartpower_temperature_3` - 温度3
- `sensor.mynova_smartpower_fan_speed` - 风扇速度
- `sensor.mynova_smartpower_run_time` - 运行时间
- `sensor.mynova_smartpower_monthly_energy` - 本月能量使用量
- `sensor.mynova_smartpower_last_month_energy` - 上月能量使用量

## 故障排除

- 确保您的MYNOVA SmartPower设备已开机并与Home Assistant在同一网络中。
- 检查IP地址是否正确。
- 验证设备的Web界面是否可通过 `http://<ip_address>` 访问。
- 检查Home Assistant日志中的错误信息。

## 相关项目

此组件是为 [MYNOVA SmartPower](https://github.com/Tomosawa/MYNOVA-SmartPower) 项目开发的，该项目是一个开源硬件项目，旨在创建一个用于DELL服务器PSU的智能电源提取盒。
