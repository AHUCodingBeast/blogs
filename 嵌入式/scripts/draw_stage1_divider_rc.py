"""阶段1 配图：分压器 + RC 低通滤波器（schemdraw 双面板）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import compose, elm, new_drawing, render, setup  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "stage1_divider_rc.png"


def wire(d, a, b):
    d += elm.Line().at(a).to(b)


# ---------- 分压器 ----------
with new_drawing() as d:
    d += elm.Vdd(label="Vin (3.3V)").at((0, 3.4))
    d += elm.Resistor(label="R1 (传感器)", labelloc="left").at((0, 3.4)).to((0, 1.7))
    d += elm.Dot().at((0, 1.7))
    d += elm.Label(label="Vout", loc="center", color="#006100").at((-1.3, 1.7))
    d += elm.Resistor(label="R2", labelloc="left").at((0, 1.7)).to((0, 0))
    d += elm.Ground().at((0, 0))
    wire(d, (0, 1.7), (1.6, 1.7))
    d += elm.Label(label="接 ADC(高阻抗)", loc="center").at((3.0, 1.7))
img_a = render(d)

# ---------- RC 低通 ----------
with new_drawing() as d:
    d += elm.Label(label="Vin", loc="center").at((-1.0, 1.7))
    wire(d, (0, 1.7), (1.2, 1.7))
    d += elm.Resistor(label="R", labelloc="top").at((1.2, 1.7)).to((3.0, 1.7))
    d += elm.Dot().at((3.0, 1.7))
    d += elm.Label(label="Vout", loc="center", color="#006100").at((3.0, 2.3))
    d += elm.Capacitor(label="C", labelloc="right").at((3.0, 1.7)).to((3.0, 0))
    d += elm.Ground().at((3.0, 0))
    wire(d, (3.0, 1.7), (4.4, 1.7))
    d += elm.Label(label="接 ADC", loc="center").at((5.4, 1.7))
img_b = render(d)

compose(
    [img_a, img_b],
    ["分压器：把电压按比例缩小", "RC 低通：只放行低频"],
    out,
    suptitle="阶段1 两个最常用的电路：分压 & 滤波",
    notes=[
        (0, "Vout = Vin × R2/(R1+R2)\n传感器=可变电阻 → Vout 随物理量变", "#1F4E79"),
        (1, "fc = 1/(2πRC)\n高于 fc 的成分被电容短路到地", "#1F4E79"),
    ],
    figsize=(15, 7),
)