# DAgent

把 **Cursor AI 助手** 和 **ESP32 + SG90 360° 连续旋转舵机** 连在一起：每次 Agent 回复结束后，舵机会顺时针转动约 270°，给对话加上物理反馈。

也可通过串口终端手动控制，不依赖 Cursor。

日常怎么开、什么情况下会自动转，见 **[日常使用](#日常使用)**。

## 功能

- 串口键盘控制（115200 波特率）
  - `d` 或右方向键 `→`：顺时针约 270°
  - `h`：显示帮助
- Cursor Hook：Agent 每轮回复后自动向串口发送 `d`，触发同样动作

## 硬件

| 部件 | 说明 |
|------|------|
| 开发板 | NodeMCU-32S（推荐，`esp32dev` 环境）或 NodeMCU v2（`nodemcuv2`，无舵机库配置） |
| 舵机 | SG90 **360° 连续旋转**版（非 180° 定位舵机） |
| 接线 | 舵机信号线 → **D15（GPIO15）**；VCC / GND 接 5V 与 GND（大电流时建议外接电源并与板子共地） |

> 360° 舵机无法设定绝对角度，固件通过 **PWM 方向 + 转动时间** 近似转角，需按实际舵机微调 `SERVO_CW_US` 与 `MS_PER_DEGREE`。

## 项目结构

```
DAgent/
├── src/main.cpp              # PlatformIO 主固件（ESP32）
├── servo_button/
│   └── servo_button.ino      # Arduino IDE 同款固件
├── platformio.ini            # 构建与串口配置
├── .cursor/
│   ├── hooks.json            # afterAgentResponse 钩子
│   └── hooks/servo_rotate.py # 向串口发送旋转命令
└── README.md
```

## 快速开始

### 1. 安装依赖

- [PlatformIO](https://platformio.org/)（VS Code 扩展或 CLI）
- Python 3（仅 Cursor Hook 需要）
- Hook 脚本依赖：`pip install pyserial`

### 2. 修改串口

编辑 `platformio.ini`，将 `upload_port` / `monitor_port` 改为你电脑上的端口（Windows 多为 `COMx`，Linux/macOS 多为 `/dev/ttyUSB0` 等）。

Hook 脚本默认也使用 **COM8**，可通过环境变量覆盖（见下文）。

### 3. 编译与烧录

在项目根目录执行：

```bash
pio run -e esp32dev -t upload
```

打开串口监视器：

```bash
pio device monitor -e esp32dev
```

在监视器中按 `d` 或 `h` 测试。

### 4. Arduino IDE（可选）

打开 `servo_button/servo_button.ino`，选择对应 ESP32 开发板，安装 **ESP32Servo** 库后上传。引脚与串口命令与 PlatformIO 版本一致。

## 日常使用

**不是**「插上单片机、随便打开 Cursor」就会自动转舵机。需完成[快速开始](#快速开始)中的烧录与依赖安装，并满足下表条件后，在本项目里与 **Agent** 对话才会在**每轮 Agent 回复结束**时自动转动。

### 使用前检查

| 条件 | 说明 |
|------|------|
| 固件已烧录 | 首次或改代码后需 `pio run -e esp32dev -t upload`，平时不用重复烧录 |
| 板子 USB 已连接 | 设备管理器中能看到串口，舵机供电正常 |
| Cursor 打开的是 **本项目文件夹** | Hook 在 `.cursor/hooks.json`，仅对 `DAgent` 工作区生效 |
| 已安装 `pyserial` | `pip install pyserial` |
| 串口端口号正确 | Hook 默认 `COM8`，与实际一致（见[环境变量](#环境变量)） |
| 串口未被占用 | 勿与 PlatformIO / Arduino 串口监视器同时使用同一端口 |

### 自动模式（推荐）

适合平时边写代码边要物理反馈的场景。

1. USB 连接 ESP32，确认 COM 口（Windows：设备管理器；与 `SERVO_PORT` 或 `platformio.ini` 一致）。
2. 打开 Cursor → **文件 → 打开文件夹** → 选择本仓库 `DAgent`。
3. 关闭串口监视器（若正在调试固件，调完再关监视器）。
4. 在本项目中与 **Agent** 对话（Composer / Agent 聊天均可）。

**触发时机**：仅当 **Agent 完成一轮回复** 时，Hook 向串口发送 `d`，舵机顺时针约 270°。  
**不会触发**：只发用户消息、Agent 尚未回复、在其它文件夹打开的 Cursor、普通编辑无 Agent 对话。

**不会打断 Cursor**：串口失败、未装 `pyserial`、端口被占用时，脚本会跳过并在 stderr 提示，对话照常进行。

### 手动模式（不依赖 Cursor）

用串口终端直接发命令，适合单独测舵机或暂时不用 Agent。

```bash
pio device monitor -e esp32dev
```

在监视器中按 `d`（或右方向键 `→`）转动，按 `h` 查看帮助。  
**注意**：串口监视器打开期间，Cursor Hook **无法** 使用同一端口，二者二选一。

### 建议的日常流程

```
开机 → 插 USB → 确认 COM 口
     → Cursor 打开 DAgent 项目
     → 与 Agent 对话（自动转舵机）
```

需要改固件或调参时：打开串口监视器 → 修改并上传 → **关闭监视器** → 再继续用 Agent。

### 固定 COM 口（可选，Windows）

若每次插拔 COM 号变化，可在设备管理器中为该 USB 串口设备指定固定端口号，或在系统/用户环境变量中设置 `SERVO_PORT`（如 `COM5`），避免每次改代码。

### 常见误解

| 误解 | 实际情况 |
|------|----------|
| 只要 Cursor 开着就会转 | 必须打开 **DAgent** 工作区，且本轮是 **Agent 回复结束** |
| 插上板子就行 | 还需已烧录固件、`pyserial`、端口配置正确 |
| 可以和串口监视器一起用 | 同一 COM 口只能被一个程序占用 |

在其它项目里也想自动转舵机，需把 `.cursor/hooks.json` 与 `servo_rotate.py` 复制到对应仓库，或配置用户级 Hook（视 Cursor 版本而定）。

## 串口命令

| 按键 | 动作 |
|------|------|
| `d` / `D` | 顺时针约 270° |
| `→`（右方向键） | 同上 |
| `h` / `H` | 显示帮助 |

波特率：**115200**。

## 固件参数（调参）

在 `src/main.cpp` 或 `servo_button.ino` 中可修改：

| 宏 | 默认值 | 含义 |
|----|--------|------|
| `SERVO_PIN` | 15 | 舵机信号 GPIO |
| `SERVO_STOP_US` | 1500 | 停止 PWM（µs） |
| `SERVO_CW_US` | 2000 | 顺时针 PWM（µs） |
| `ROTATE_DEG` | 270 | 目标转角（度，仅用于时间计算） |
| `MS_PER_DEGREE` | 3.3 | 每度转动毫秒数 |

改完后重新编译上传；若转角偏大或偏小，优先调整 `MS_PER_DEGREE`。

## Cursor Hook

`.cursor/hooks.json` 在每次 **Agent 回复结束** 后执行：

```bash
python .cursor/hooks/servo_rotate.py
```

脚本向串口写入 `d`，与手动按键效果相同。串口被占用或设备未连接时会在 stderr 提示并**跳过**，不影响 Cursor 正常使用。

### 环境变量

| 变量 | 默认 | 说明 |
|------|------|------|
| `SERVO_PORT` | `COM8` | 串口设备 |
| `SERVO_BAUD` | `115200` | 波特率 |
| `SERVO_COMMAND` | `d` | 发送的单字符命令 |

示例（PowerShell）：

```powershell
$env:SERVO_PORT = "COM5"
```

### 注意事项

- 与[日常使用](#日常使用)中的检查项相同：勿同时占用串口；须在本项目工作区内使用 Agent。
- 未安装 `pyserial` 时 Hook 会提示并退出，舵机不会动作。

## PlatformIO 环境

| 环境 | 平台 | 说明 |
|------|------|------|
| `esp32dev` | ESP32 | **推荐**，含 `ESP32Servo` 依赖 |
| `nodemcuv2` | ESP8266 | 备用；当前固件使用 ESP32Servo，仅 ESP32 环境已完整配置 |

## 故障排查

| 现象 | 可能原因 |
|------|----------|
| 舵机不动 | 接线错误、供电不足、未烧录固件 |
| 转角不准 | 调整 `MS_PER_DEGREE` / `SERVO_CW_US` |
| Hook 不转 | 串口被监视器占用、端口错误、未装 pyserial |
| 上传失败 | `platformio.ini` 中端口与设备管理器不一致 |

## 许可证

未指定许可证；按需自行补充。
