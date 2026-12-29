"""重绘 gpio_input_structure.png：传感器分压 + ESP32 内部 CMOS 输入缓冲器（schemdraw）。

要点：
- Ic 必须第一个加入 drawing（否则继承前一元素方向被旋转 90°）
- 芯片说明文字放在框外上方，避免与引脚名重叠
- 全部显式坐标 + .to() 正交连线
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import compose, elm, new_drawing, render, setup  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "gpio_input_structure.png"


def wire(d, a, b):
    d += elm.Line().at(a).to(b)


with new_drawing() as d:
    # 1) 芯片框（先加，theta=0），说明文字放框外
    d += (ic := elm.Ic(
        pins=[
            elm.IcPin(name="GPIO34", side="left"),
            elm.IcPin(name="OUT", side="right"),
        ],
        size=(5, 4),
        label="",
    ).anchor("GPIO34").at((0, 1.5)))
    g = tuple(ic.absanchors["GPIO34"])
    o = tuple(ic.absanchors["OUT"])
    top = tuple(ic.absanchors["center"])[1] + 2.0
    d += elm.Label(label="ESP32 芯片内部\nCMOS 输入缓冲器", loc="top").at((g[0] + 2.5, top + 0.5))

    # 2) 外部分压：中点与引脚同高 → 水平连线
    x0 = g[0] - 4.5
    d += elm.Vdd(label="3.3V").at((x0, 3.0))
    d += elm.ResistorVar(label="土壤湿度传感器", labelloc="left").at((x0, 3.0)).to((x0, 1.5))
    d += elm.Dot().at((x0, 1.5))
    d += elm.Label(label="Vout", loc="center", color="#006100").at((x0 - 1.2, 1.5))
    d += elm.Resistor(label="R2 10kΩ", labelloc="left").at((x0, 1.5)).to((x0, 0))
    d += elm.Ground().at((x0, 0))
    wire(d, (x0, 1.5), g)

    # 3) 芯片输出
    wire(d, o, (o[0] + 2.0, o[1]))
    d += elm.Label(label="内部逻辑 / ADC 读数", loc="center").at((o[0] + 3.6, o[1]))

img = render(d)
compose(
    [img],
    [""],
    out,
    suptitle="GPIO 输入：引脚连到 CMOS 缓冲器的栅极（绝缘层）→ 高阻抗",
    notes=[
        (0, "引脚 = MOSFET 栅极 = SiO₂ 绝缘层 → I ≈ 0（几乎不取电流）→ 输入阻抗 ≈ GΩ 级\n"
            "只「看」电压、不「取」电流，所以不会干扰外部传感器分压电路", "#006100"),
    ],
    figsize=(11, 8),
)