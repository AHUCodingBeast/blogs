"""重绘 gpio_led.png：GPIO → 限流电阻 → LED → GND（schemdraw）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import compose, elm, new_drawing, render, setup  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "gpio_led.png"

with new_drawing() as d:
    d += elm.SourceV(label="GPIO\n输出高 3.3V", labelloc="left").up()
    d += elm.Resistor(label="220Ω 限流电阻", labelloc="top").right()
    mid = tuple(d.here)
    d += elm.LED(label="LED (Vf ≈ 2.0V)", labelloc="bottom").right()
    d += elm.Line().right(0.8)
    d += elm.Ground()
    d += elm.Label(
        label="电流方向（GPIO 输出高时）：I = (3.3 − 2.0) / 220 ≈ 5.9mA",
        loc="center", color="#C00000").at((mid[0] + 0.8, mid[1] + 1.1))

img = render(d)
compose(
    [img],
    [""],
    out,
    suptitle="LED 接法：GPIO → 限流电阻 → LED → GND",
    notes=[
        (0, "限流电阻 = (V_GPIO − Vf) / I = (3.3V − 2.0V) / 10mA = 130Ω\n"
            "取 220Ω 更安全：电流更小、LED 稍暗但寿命更长", "#7F7F7F"),
    ],
    figsize=(11, 6.5),
)