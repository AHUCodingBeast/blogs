"""阶段1 配图：分压器（单面板）。输出 imgs/stage1_divider.png"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import compose, elm, new_drawing, render, setup  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "stage1_divider.png"


def wire(d, a, b):
    d += elm.Line().at(a).to(b)


with new_drawing() as d:
    d += elm.Vdd(label="Vin (3.3V)").at((0, 3.4))
    d += elm.Resistor(label="R1 (传感器)", labelloc="left").at((0, 3.4)).to((0, 1.7))
    d += elm.Dot().at((0, 1.7))
    d += elm.Label(label="Vout", loc="center", color="#006100").at((-1.3, 1.7))
    d += elm.Resistor(label="R2", labelloc="left").at((0, 1.7)).to((0, 0))
    d += elm.Ground().at((0, 0))
    wire(d, (0, 1.7), (1.6, 1.7))
    d += elm.Label(label="接 ADC(高阻抗)", loc="center").at((3.0, 1.7))
img = render(d)

compose(
    [img],
    ["分压器：把电压按比例缩小"],
    out,
    notes=[(0, "Vout = Vin × R2/(R1+R2)\n传感器=可变电阻 → Vout 随物理量变", "#1F4E79")],
    figsize=(8, 6.5),
)