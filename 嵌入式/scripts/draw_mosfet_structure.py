"""重绘 mosfet_structure.png。

左：物理结构剖面（matplotlib 补丁，标签全部放在色块内部/外部空白处，不重叠）
右：实际接线（schemdraw 电路图）
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).parent))
from common import BG, C, compose, elm, new_drawing, render, setup, NMos  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "mosfet_structure.png"

# ---------- 左：剖面图 ----------
fig, ax = plt.subplots(figsize=(8, 6.5))
ax.set_xlim(0, 12)
ax.set_ylim(0, 10)
ax.axis("off")

ax.add_patch(Rectangle((2.5, 7.8), 7, 1.0, fc="#C8C8C8", ec="k", lw=1.5))
ax.text(6, 8.3, "G 栅极 (Gate) — 金属", ha="center", va="center",
        fontsize=13, fontweight="bold")

ax.add_patch(Rectangle((2.5, 6.4), 7, 1.0, fc="#FFF9C4", ec="orange",
                       lw=2, ls="--"))
ax.text(6, 6.9, "SiO₂ 绝缘层：电流进不去！", ha="center", va="center",
        fontsize=12.5, fontweight="bold", color="#C00000")

ax.add_patch(Rectangle((2.5, 2.2), 7, 1.8, fc="#E6DDF7", ec="purple", lw=2))
ax.text(6, 3.1, "P 型衬底（接 GND）", ha="center", va="center",
        fontsize=12.5, fontweight="bold")

ax.add_patch(Rectangle((2.5, 4.0), 2.2, 2.4, fc="#ADD8E6", ec="steelblue", lw=2))
ax.text(3.6, 5.2, "N+\n源极 S", ha="center", va="center",
        fontsize=11.5, fontweight="bold")
ax.add_patch(Rectangle((7.3, 4.0), 2.2, 2.4, fc="#ADD8E6", ec="steelblue", lw=2))
ax.text(8.4, 5.2, "N+\n漏极 D", ha="center", va="center",
        fontsize=11.5, fontweight="bold")

ax.add_patch(Rectangle((4.7, 4.95), 2.6, 0.55, fc="#90EE90", ec="green", lw=1.5))
ax.text(6, 5.22, "导电沟道", ha="center", va="center",
        fontsize=9.5, fontweight="bold", color="#005000")

ax.annotate("", xy=(1.3, 8.8), xytext=(1.3, 6.4),
            arrowprops=dict(arrowstyle="->", lw=2.2, color="#006100"))
ax.text(0.9, 7.6, "Vgs", fontsize=13, fontweight="bold", color="#006100")

ax.text(6, 1.15, "绿色 = 导电沟道：Vgs > Vth 时在绝缘层下方感应形成，连通 S 和 D",
        ha="center", va="center", fontsize=11.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.45", fc="#FFFBE6", ec="#7F7F7F"))
ax.set_title("N-MOSFET 物理结构（剖面）", fontsize=15, fontweight="bold")
fig.tight_layout()
fig.savefig("/tmp/_mosfet_left.png", dpi=150, facecolor=BG, transparent=True)
left = plt.imread("/tmp/_mosfet_left.png")
plt.close(fig)

# ---------- 右：实际接线（schemdraw，显式坐标）----------
def wire(d, a, b):
    d += elm.Line().at(a).to(b)


with new_drawing() as d:
    d += elm.Vdd(label="VCC (12V)").at((0, 0))
    d += elm.Resistor(label="负载", labelloc="left").at((0, 0)).to((0, -3))
    d += (F := NMos(label="AO3400 (Vth≈0.9V)", labelloc="right").anchor("drain").at((0, -3)).theta(0))
    fg, fs = tuple(F.absanchors["gate"]), tuple(F.absanchors["source"])
    wire(d, fs, (0, fs[1] - 0.6)); d += elm.Ground().at((0, fs[1] - 0.6))
    wire(d, fg, (-2.2, fg[1]))
    d += elm.Dot().at((-2.2, fg[1]))
    d += elm.Resistor(label="100Ω", labelloc="top").at((-2.2, fg[1])).to((-5.2, fg[1]))
    d += elm.Label(label="ESP32 GPIO\n3.3V", loc="center").at((-6.8, fg[1]))
    d += elm.Resistor(label="10kΩ", labelloc="left").at((-2.2, fg[1])).to((-2.2, fg[1] - 3))
    d += elm.Ground().at((-2.2, fg[1] - 3))
right = render(d)

compose(
    [left, right],
    ["", "实际接线：ESP32 驱动负载"],
    out,
    suptitle="MOSFET：栅极隔着绝缘层，用电压控制沟道",
    notes=[
        (0, "核心：栅极与沟道之间隔着绝缘层 → 电压控制，稳态几乎不耗电流", "#7F7F7F"),
        (1, "栅极串联 100Ω 限浪涌；下拉 10kΩ 保证上电默认关断", "#7F7F7F"),
    ],
    figsize=(16, 7.5),
)