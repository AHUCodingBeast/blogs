# 嵌入式笔记索引（ESP32 方向）

> 来源：[Ohmwork](https://ohmwork.linjiejim.com/learn/basics)。
> 组织方式：**阶段主线（00）= 浅显复习骨架；深入篇（01+）= 单 topic 推导与实战**。先读主线建立地图，需要细节再跳深入篇。
> 绘图约定见根目录 [AGENT.md](../AGENT.md)：数据图 matplotlib/seaborn、电路图 schemdraw、流程/时序 Mermaid、公式 LaTeX。

---

## 推荐阅读路径

```mermaid
flowchart TD
    S1["阶段1 主线<br/>电路基础"] --> S2["阶段2 主线<br/>半导体与电源"]
    S2 --> D2["深入: MOSFET"]
    S2 --> S3["阶段3 主线<br/>数字与单片机"]
    S3 --> D3a["深入: ADC/DAC"]
    S3 --> D3b["深入: PWM"]
    S3 --> D3c["深入: GPIO"]
    D3b -.选读.-> D3d["深入: 傅里叶"]
```

---

## 文件地图

| 文件 | 类型 | 内容 |
|---|---|---|
| [stage1-00-circuit-basics.md](stage1-00-circuit-basics.md) | 阶段1 主线 | 欧姆定律/功率/串并联/分压/R-C-L-开关/交流/RC 滤波 |
| [stage2-00-semiconductors-power.md](stage2-00-semiconductors-power.md) | 阶段2 主线 | 二极管/LED/稳压管/BJT/MOSFET/整流/稳压/电池 |
| [stage2-01-mosfet.md](stage2-01-mosfet.md) | 阶段2 深入 | MOSFET 结构/逻辑电平/栅极电阻/发热/BJT 对比 |
| [stage3-00-digital-mcu.md](stage3-00-digital-mcu.md) | 阶段3 主线 | 逻辑/ADC-DAC/PWM/GPIO/UART/I²C/SPI/总线一览 |
| [stage3-01-adc-dac.md](stage3-01-adc-dac.md) | 阶段3 深入 | 采样/量化/混叠/奈奎斯特/抗混叠 RC |
| [stage3-02-pwm.md](stage3-02-pwm.md) | 阶段3 深入 | 占空比/频率/PWM+RC=DAC/舵机/MOSFET 驱动 |
| [stage3-03-fourier-square-wave.md](stage3-03-fourier-square-wave.md) | 阶段3 深入·选读 | 方波傅里叶分解（PWM+RC 底层补充） |
| [stage3-04-gpio.md](stage3-04-gpio.md) | 阶段3 深入 | 输入高阻/推挽开漏/上下拉/负载能力 |

---

## 已跳过 / 未学（缺口清单）

| 内容 | 状态 | 原因 |
|---|---|---|
| LC 谐振、频谱与分贝 | 跳过 | 进阶，ESP32 入门用不到 |
| 交流接触器 | 跳过 | 工业器件 |
| 模电章（运放/放大/555） | 跳过 | 入门优先数字手段(ADC/PWM) |
| 传感器章、电机章 | 未学 | 学到通信接口为止 |
| 阶段4（射频/原理图/PCB/拆板） | 未学 | 后续 |

---

## 配图与脚本

- 图片与笔记同目录（`*.png`）。
- 生成脚本在 [scripts/](scripts/)，改图 = 改脚本重跑；公共工具 [scripts/common.py](scripts/common.py)。
- 电路图用显式坐标布局，生成后目视检查无文字重叠再入库。