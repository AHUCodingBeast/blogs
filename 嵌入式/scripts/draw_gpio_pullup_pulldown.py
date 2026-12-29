"""重绘 gpio_pullup_pulldown.png：上拉 / 下拉电阻给悬空引脚默认电平（schemdraw 双面板）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import compose, elm, new_drawing, render, setup  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "gpio_pullup_pulldown.png"


def wire(d, a, b):
    d += elm.Line().at(a).to(b)


# ---------- 上拉 ----------
with new_drawing() as d:
    d += elm.Vdd(label="3.3V").at((0, 3.4))
    d += elm.Resistor(label="R 10kΩ 上拉", labelloc="right").at((0, 3.4)).to((0, 0.4))
    d += elm.Dot().at((0, 0.4))
    d += elm.Label(label="引脚\n默认读到 1", loc="center", color="#006100").at((-1.5, 0.4))
    wire(d, (0, 0.4), (2.2, 0.4))
    d += elm.Switch(label="按键", lblloc="right").at((2.2, 0.4)).to((2.2, -2.0))
    d += elm.Ground().at((2.2, -2.0))
img_a = render(d)

# ---------- 下拉 ----------
with new_drawing() as d:
    d += elm.Vdd(label="3.3V").at((0, 3.4))
    d += elm.Switch(label="按键", lblloc="left").at((0, 3.4)).to((0, 0.4))
    d += elm.Dot().at((0, 0.4))
    d += elm.Label(label="引脚\n默认读到 0", loc="center", color="#006100").at((-1.5, 0.4))
    d += elm.Resistor(label="R 10kΩ 下拉", labelloc="right").at((0, 0.4)).to((0, -2.0))
    d += elm.Ground().at((0, -2.0))
img_b = render(d)

compose(
    [img_a, img_b],
    ["上拉电阻：默认高电平", "下拉电阻：默认低电平"],
    out,
    suptitle="上拉 / 下拉电阻：给悬空引脚一个默认电平",
    notes=[
        (0, "没按下：无电流 → 电阻无压降 → 引脚 3.3V（读到 1）\n按下：引脚经按键接地 → 0V（读到 0）", "#1F4E79"),
        (1, "没按下：引脚被下拉到 0V（读到 0）\n按下：引脚经按键接 3.3V（读到 1）", "#1F4E79"),
    ],
    figsize=(14, 8),
)