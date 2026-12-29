# 嵌入式笔记索引（ESP32 方向）

> 来源：[Ohmwork](https://ohmwork.linjiejim.com/learn/basics)。
> 组织方式：**每阶段一篇完整笔记**（主线+原深入篇已合并），不再拆分浅/深两层，避免重复与割裂。
> 绘图约定见根目录 [AGENT.md](../AGENT.md)：数据图 matplotlib/seaborn、电路图 schemdraw、流程/时序 Mermaid、公式 LaTeX 且逐符号注释、每图必配解读。

---

## 推荐阅读路径

```mermaid
flowchart TD
    S1["阶段1 电路基础<br/>欧姆/分压/RC/元件/交流"] --> S2["阶段2 半导体与电源<br/>二极管/BJT/MOSFET/继电器/稳压/电池"]
    S2 --> S3["阶段3 数字与单片机<br/>GPIO/ADC/PWM/UART/I2C/SPI"]
```

每篇内部自成体系：先"这阶段学什么"地图，再按依赖顺序展开，最后速查+误区+口诀。

---

## 文件地图

| 文件 | 内容 |
|---|---|
| [stage1-00-circuit-basics.md](stage1-00-circuit-basics.md) | 欧姆定律/功率/串并联/分压/R-C-L-开关/交流/RC 滤波 |
| [stage2-00-semiconductors-power.md](stage2-00-semiconductors-power.md) | 二极管/LED/齐纳/BJT/MOSFET(含继电器续流)/整流/LDO/Buck/电池 |
| [stage3-00-digital-mcu.md](stage3-00-digital-mcu.md) | 逻辑基础/GPIO/ADC(混叠+抗混叠)/PWM(+RC DAC+傅里叶选读+舵机)/UART/I²C/SPI |

---

## 已跳过 / 未学（缺口清单）

| 内容 | 状态 | 原因 |
|---|---|---|
| LC 谐振、频谱与分贝 | 跳过 | 进阶，ESP32 入门用不到（傅里叶仅作 PWM 底层选读保留） |
| 交流接触器 | 跳过 | 工业器件 |
| 模电章（运放/放大/555） | 跳过 | 入门优先数字手段(ADC/PWM) |
| 传感器章、电机章 | 未学 | 学到通信接口为止 |
| 阶段4（射频/原理图/PCB/拆板） | 未学 | 后续 |

---

## 配图与脚本

- 图片统一放在 [imgs/](imgs/)，与笔记分离；笔记里用 `imgs/xxx.png` 引用。
- 生成脚本在 [scripts/](scripts/)（**仅本地保留，已 gitignore 不入库**），改图 = 改脚本重跑；公共工具 [scripts/common.py](scripts/common.py)。入库的是生成好的图。
- 电路图用显式坐标布局，生成后目视检查无文字重叠再入库。