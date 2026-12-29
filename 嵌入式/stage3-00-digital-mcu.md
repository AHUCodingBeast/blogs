# 阶段3 · 数字电路与单片机通信（ESP32 视角复习笔记）

> 课程来源：[Ohmwork · 第三阶段](https://ohmwork.linjiejim.com/learn/digital)（学到"单片机与通信接口"为止）
>
> 范围：数字电路（逻辑电平/组合/时序/ADC-DAC/PWM）+ 单片机与通信接口（GPIO/UART/I²C/SPI/总线一览）。**未学不写**：传感器章、电机章。
>
> 目标：读完能独立把 ESP32 接起来——读传感器、调灯/舵机、和 OLED/SD 卡/串口通信。

---

## 一、这一阶段到底在学什么

一句话：**把模拟世界翻译成 0/1（ADC），把 0/1 翻译回模拟（PWM/DAC），再用 GPIO 和三种总线跟外界对话。**

```mermaid
flowchart LR
    S["模拟传感器"] -->|ADC| M["ESP32 (0/1 世界)"]
    M -->|PWM + RC| A["假模拟输出"]
    M -->|GPIO| D["灯 / 按键 / MOSFET"]
    M <-->|UART / I2C / SPI| P["外设: 串口/OLED/SD卡"]
```

---

> 配套深入：[ADC/DAC](stage3-01-adc-dac.md) · [PWM](stage3-02-pwm.md) · [GPIO](stage3-04-gpio.md) · [傅里叶(选读)](stage3-03-fourier-square-wave.md)。

## 二、逻辑电平与逻辑门（够用即可）

### 2.1 逻辑电平：3.3V vs 5V

- 数字世界用"高/低电平"表示 1/0，但**高/低的门槛由供电决定**。
- ESP32 是 **3.3V 逻辑**：高≈3.3V、低≈0V。
- **陷阱**：5V 器件的高电平可能超过 ESP32 引脚耐压；ESP32 的 3.3V 高电平可能不够 5V 器件的"高"门槛。互连要注意电平匹配。

### 2.2 几个门（真值表速记）

| 门 | 输出=1 的条件 |
|---|---|
| AND 与 | 全 1 |
| OR 或 | 有 1 |
| NOT 非 | 取反 |
| NAND 与非 | 不全 1 |
| XOR 异或 | 不同 |

入门记住 AND/OR/NOT 足够读 datasheet 和代码里的位运算。

### 2.3 组合 vs 时序（一句话区别）

- **组合逻辑**：输出只由"当前输入"决定（门电路）。
- **时序逻辑**：输出还跟"过去"有关 → 因为里面有**触发器=1bit 记忆**。
- **ESP32 关联**：寄存器、内存本质就是海量触发器；"时钟"就是给时序逻辑打拍子的信号。知道"触发器能存 1bit、时钟打拍子"即可，不必深究电路。

---

## 三、ADC：把模拟读成数字

![量化](quantization.png)

三步：**采样 → 量化 → 编码**。
- 采样：每隔固定时间看一眼电压。
- 量化：归到最近台阶。ESP32 12 位 → 4096 级 → 0~4095。
- 编码：台阶号→二进制。

$$V = \frac{raw}{4095} \times 3.3$$

### 3.1 混叠与奈奎斯特（最重要的陷阱）

![混叠](aliasing.png)

- 采样率不够高 → 高频伪装成低频（混叠），**软件无法事后修复**。
- 奈奎斯特：$f_s > 2 f_{max}$。
- 对策：ADC 前加 **RC 低通**（抗混叠），$f_c < f_s/2$。

> 详见 [ADC/DAC 深入](stage3-01-adc-dac.md)。ESP32 注意：ADC2 与 WiFi 冲突、非线性需校准，入门先用 ADC1。

---

## 四、PWM 与 DAC：把数字变回"模拟"

### 4.1 PWM：靠占空比调平均

![占空比](pwm_duty.png)

$$D = \frac{t_{on}}{T}, \qquad V_{avg} = V_{high} \times D$$

- LED 调光、电机调速：负载靠"惯性"感受平均，**不需要滤波**。
- 频率选择：LED >500Hz 不闪；电机 >20kHz 超出人耳不啸叫。

### 4.2 PWM + RC = 廉价 DAC

![PWM转DAC](pwm_to_dac.png)

需要"真平滑电压"时（参考电压/音频），加 RC 低通抹平波纹：

$$V_{ripple} \approx V_{high} \, D(1-D) \frac{T}{\tau}, \quad \tau = RC$$

$\tau$ 越大波纹越小但响应越慢（权衡）。

### 4.3 舵机：看脉冲宽度，不是占空比

![舵机](pwm_servo.png)

50Hz（20ms 周期），高电平 1~2ms 对应 0~180°。**改占空比没用，要精确控制 ms 数。**

> 详见 [PWM 深入](stage3-02-pwm.md)。

---

## 五、GPIO：输入 / 输出 / 上下拉

![推挽开漏](gpio_pushpull_opendrain.png)

- **输入=高阻抗**：只"看"电压不"取"电流，不干扰传感器。
- **输出=推挽**（默认）：能主动拉高/拉低。
- **输出=开漏**：只能拉低，高电平靠外部上拉；多设备共线不打架 → **I²C 就用它**。

![上下拉](gpio_pullup_pulldown.png)

- **上拉/下拉**：给悬空引脚默认电平，防乱飘。ESP32 内部自带，代码 `INPUT_PULLUP` 开启。
- **负载能力**：单引脚约几十 mA，大负载必须过 MOSFET（阶段2）。

> 详见 [GPIO 深入](stage3-04-gpio.md)。注意 strapping 引脚（如 GPIO0/2/12/15）上电电平影响启动模式，接外设要避开或小心。

---

## 六、三种通信总线：UART / I²C / SPI

### 6.1 一张表看懂

| | UART | I²C | SPI |
|---|---|---|---|
| 线数 | 2 (TX/RX) | 2 (SDA/SCL) | 4 (MOSI/MISO/SCK/CS) |
| 时钟 | 无（异步，约定波特率） | 有（SCL） | 有（SCK） |
| 拓扑 | 点对点 | 多 slave 共线（地址区分） | 多 slave（每 slave 一根 CS） |
| 速度 | 中 | 中 | **快** |
|  duplex | 全双工 | 半双工 | 全双工 |
| 典型外设 | 串口调试/USB转串口/GPS | OLED/温湿度/EEPROM | SD卡/TFT/Flash |

### 6.2 UART：最简单的点对点

- TX 接对方 RX、RX 接对方 TX（**交叉**），共地。
- 双方约定**波特率**（如 115200），无时钟线。
- ESP32 的 `Serial` 监视器就是 UART；板载 USB 口经 CP2102 等转成 UART。

### 6.3 I²C：两根线挂一堆设备

- SDA（数据）+ SCL（时钟），**都开漏+上拉**（呼应 GPIO 开漏）。
- 每个 slave 有**地址**，master 点名通信 → 共线不打架。
- 时序：起始→地址+ACK→数据+ACK→停止。

```mermaid
sequenceDiagram
    participant M as ESP32 (master)
    participant S as OLED (slave, 地址0x3C)
    M->>S: START + 地址(0x3C)+写
    S-->>M: ACK
    M->>S: 数据字节
    S-->>M: ACK
    M->>S: STOP
```

### 6.4 SPI：四根线跑最快

- MOSI(master出)/MISO(master入)/SCK(时钟)/CS(片选,每slave一根)。
- 全双工、速度快；slave 多时 CS 线多。
- SD 卡、TFT 屏常用。

### 6.5 怎么选（决策）

```mermaid
flowchart TD
    Q{"要连什么?"} -->|调试/打印/GPS| U["UART"]
    Q -->|低速传感器/OLED, 想省引脚| I["I2C"]
    Q -->|SD卡/屏幕/要快| S["SPI"]
```

### 6.6 总线一览（CAN/RS-485/USB，知道即可）

- **CAN**：汽车/工业差分总线，抗噪强，需收发器。
- **RS-485**：差分长距离多点，工业常用。
- **USB**：ESP32 原生 USB（部分型号）或经转串口芯片；入门先当"串口+供电"用。
- 入门 ESP32 优先 UART/I²C/SPI，这三个够用。

---

## 七、速查 & 误区

| 公式/约定 | 含义 |
|---|---|
| $V = raw/4095 \times 3.3$ | ADC 换算 |
| $f_s > 2f_{max}$ | 奈奎斯特 |
| $V_{avg} = V_{high} D$ | PWM 平均 |
| UART 波特率一致 / TX-RX 交叉 | 串口前提 |
| I²C 开漏+上拉+地址 | 共线前提 |

| 误区 | 真相 |
|---|---|
| 「混叠能软件修」 | 不能，硬件 RC 先滤 |
| 「PWM 就是模拟」 | 仍是 0/1，靠惯性或 RC 平均 |
| 「舵机调占空比」 | 看脉冲 ms 宽度 |
| 「I²C 不用上拉」 | 开漏必须上拉 |
| 「UART TX 接 TX」 | 要交叉 TX→RX |
| 「GPIO 直驱电机」 | 电流不够，过 MOSFET |

---

## 八、收尾记忆口诀

> **ADC 读进来、PWM 送出去；GPIO 看/推/拉；UART 交叉、I²C 上拉点名、SPI 片选跑快。**

下一步（未学）：传感器章把"读什么"补全，电机章把"驱动什么"补全；再往后拆一块 ESP32-DevKitC 把全课串起来。