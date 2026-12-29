"""重绘 gpio_pushpull_opendrain.png：推挽 vs 开漏输出级（schemdraw 双面板）。

全部使用显式坐标 + .to() 连线，避免隐式方向继承导致错位。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import compose, elm, new_drawing, render, setup, NMos, PMos  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "gpio_pushpull_opendrain.png"


def wire(d, a, b):
    d += elm.Line().at(a).to(b)


# ---------- 推挽 ----------
with new_drawing() as d:
    d += (P := PMos(label="P-MOS 上管", labelloc="right").anchor("drain").at((0, 0)))
    d += (N := NMos(label="N-MOS 下管", labelloc="right").anchor("drain").at((0, 0)))
    pg, ng = tuple(P.absanchors["gate"]), tuple(N.absanchors["gate"])
    ps, ns = tuple(P.absanchors["source"]), tuple(N.absanchors["source"])
    wire(d, ps, (0, ps[1] + 0.6)); d += elm.Vdd(label="VCC 3.3V").at((0, ps[1] + 0.6))
    wire(d, ns, (0, ns[1] - 0.6)); d += elm.Ground().at((0, ns[1] - 0.6))
    d += elm.Dot().at((0, 0))
    wire(d, (0, 0), (2.6, 0))
    d += elm.Label(label="引脚输出", loc="center", color="#C00000").at((3.2, 0.45))
    wire(d, pg, (-2.0, pg[1]))
    wire(d, ng, (-2.0, ng[1]))
    wire(d, (-2.0, pg[1]), (-2.0, ng[1]))
    wire(d, (-2.0, 0), (-3.0, 0))
    d += elm.Label(label="控制端\n(程序写 0/1)", loc="center").at((-3.8, 0))
img_a = render(d)

# ---------- 开漏 ----------
with new_drawing() as d:
    d += elm.Vdd(label="VCC 3.3V").at((0, 3.4))
    d += elm.Resistor(label="R上拉 4.7kΩ", labelloc="right").at((0, 3.4)).to((0, 0.4))
    d += elm.Dot().at((0, 0.4))
    d += (N := NMos(label="N-MOS 下管", labelloc="right").anchor("drain").at((0, 0.4)).theta(0))
    ng, ns = tuple(N.absanchors["gate"]), tuple(N.absanchors["source"])
    wire(d, ns, (0, ns[1] - 0.6)); d += elm.Ground().at((0, ns[1] - 0.6))
    wire(d, (0, 0.4), (2.6, 0.4))
    d += elm.Label(label="引脚输出", loc="center", color="#C00000").at((2.6, 0.9))
    wire(d, ng, (-2.2, ng[1]))
    d += elm.Label(label="控制端\n(程序写 0/1)", loc="center").at((-3.6, ng[1]))
img_b = render(d)

compose(
    [img_a, img_b],
    ["推挽输出 (Push-Pull)", "开漏输出 (Open-Drain)"],
    out,
    suptitle="GPIO 输出级：推挽 vs 开漏",
    notes=[
        (0, "写 1：上管开、下管关 → 主动输出 3.3V\n写 0：上管关、下管开 → 主动输出 0V\n能主动拉高也能拉低，普通 GPIO 默认用它", "#1F4E79"),
        (1, "写 1：下管关 → 高电平靠外部上拉电阻\n写 0：下管开 → 主动拉低 0V\n多个开漏共用一根线不打架 → I²C 总线就用它", "#1F4E79"),
    ],
    figsize=(15, 8),
)