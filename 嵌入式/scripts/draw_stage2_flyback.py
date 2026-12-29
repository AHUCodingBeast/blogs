"""阶段2 配图：MOSFET 驱动继电器线圈 + 续流二极管（schemdraw）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import compose, elm, new_drawing, render, setup, NMos  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "stage2_flyback.png"


def wire(d, a, b):
    d += elm.Line().at(a).to(b)


with new_drawing() as d:
    d += elm.Vdd(label="12V").at((0, 0))
    d += elm.Inductor2(label="继电器线圈(电感)", labelloc="left").at((0, 0)).to((0, -2.5))
    d += elm.Dot().at((0, -2.5))
    d += (F := NMos(label="MOSFET", labelloc="right").anchor("drain").at((0, -2.5)).theta(0))
    fg, fs = tuple(F.absanchors["gate"]), tuple(F.absanchors["source"])
    wire(d, fs, (0, fs[1] - 0.6)); d += elm.Ground().at((0, fs[1] - 0.6))
    wire(d, fg, (-1.6, fg[1]))
    d += elm.Resistor(label="100Ω", labelloc="top").at((-1.6, fg[1])).to((-4.0, fg[1]))
    d += elm.Label(label="ESP32 GPIO", loc="center").at((-5.4, fg[1]))
    # 续流二极管：阳极接线圈下端(D)，阴极接 12V
    wire(d, (0, -2.5), (1.8, -2.5))
    d += elm.Diode(label="", labelloc="right").at((1.8, -2.5)).to((1.8, 0))
    d += elm.Label(label="续流二极管", loc="center").at((3.4, -1.2))
    wire(d, (1.8, 0), (0, 0))
img = render(d)

compose(
    [img],
    [""],
    out,
    suptitle="驱动感性负载：MOSFET 开关 + 续流二极管",
    notes=[
        (0, "导通时：二极管反偏不工作，电流走线圈→MOSFET→地\n"
            "关断瞬间：线圈电流不能突变 → 二极管正偏导通，给电流一条回路，\n"
            "避免产生高压尖峰击穿 MOSFET（续流 / flyback）", "#C00000"),
    ],
    figsize=(11, 8),
)