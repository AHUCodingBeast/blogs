"""修正版继电器电路：按键+线圈+续流二极管（左） / 12V+灯+常开触点（右）。

对应博客原图（继电器.png）的修正：线圈两端反并联续流二极管；去掉悬空 NC、只用 NO。
输出：嵌入式/继电器-修正版.png
"""
import io
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import schemdraw
from schemdraw import elements as elm

schemdraw.config(font="STHeiti", fontsize=13, lw=2)
plt.rcParams["font.family"] = ["STHeiti", "Heiti TC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False


def wire(d, a, b, ls="-"):
    d += elm.Line(ls=ls).at(a).to(b)


with schemdraw.Drawing(show=False, dpi=150, transparent=True) as d:
    # ---- 左：控制回路 5V + 按键 + 线圈 + 续流二极管 ----
    d += elm.SourceV(label="5V", labelloc="left").at((0, 0)).to((0, 3))
    wire(d, (0, 3), (1, 3))
    d += elm.Switch(label="按键", lblloc="top").at((1, 3)).to((2.2, 3))
    wire(d, (2.2, 3), (3, 3))
    d += elm.Dot().at((3, 3))
    d += elm.Inductor2(label="线圈", labelloc="left").at((3, 3)).to((3, 1))
    d += elm.Dot().at((3, 1))
    wire(d, (3, 1), (3, 0))
    wire(d, (3, 0), (0, 0))
    # 续流二极管：阴极(上)接线圈+端，阳极(下)接线圈-端
    wire(d, (3, 3), (4.3, 3))
    d += elm.Diode().at((4.3, 1)).to((4.3, 3))
    wire(d, (4.3, 1), (3, 1))
    d += elm.Label(label="续流二极管", loc="center", color="#C00000").at((5.5, 2.0))
    d += elm.Label(label="K阴极接+", loc="center", color="#C00000").at((5.3, 3.0))
    d += elm.Label(label="A阳极接-", loc="center", color="#C00000").at((5.3, 1.0))

    # ---- 右：负载回路 12V + 灯 + 常开触点 ----
    wire(d, (8, 3), (8, 2.4))
    d += elm.Switch(label="", lblloc="right").at((8, 2.4)).to((8, 1.2))
    d += elm.Label(label="常开触点", loc="center").at((6.9, 0.7))
    wire(d, (8, 1.2), (8, 0))
    wire(d, (8, 0), (11, 0))
    d += elm.SourceV(label="12V", labelloc="right").at((11, 0)).to((11, 1.6))
    d += elm.Lamp(label="灯", labelloc="right").at((11, 1.6)).to((11, 3))
    wire(d, (8, 3), (11, 3))

    # ---- 继电器内部磁耦合联动（虚线，非电气连接）----
    wire(d, (3, 3), (3, 4.0), ls="--")
    wire(d, (8, 3), (8, 4.0), ls="--")
    wire(d, (3, 4.0), (8, 4.0), ls="--")
    d += elm.Label(label="继电器内部：线圈磁力吸合触点", loc="center").at((5.5, 4.3))

img = plt.imread(io.BytesIO(d.get_imagedata("png")))
fig, ax = plt.subplots(figsize=(13, 7))
ax.imshow(img)
ax.axis("off")
ax.set_title("修正版：线圈两端反并联续流二极管（直流继电器）", fontsize=16, fontweight="bold")
fig.text(0.5, 0.02,
         "吸合时二极管反偏不工作；按键断开瞬间线圈电流经二极管续流，\n"
         "钳位电压≈0.7V，保护按键触点（半导体驱动时保护 MOSFET）。两侧回路电气隔离，无需共地。",
         ha="center", fontsize=12, color="#333")
fig.tight_layout(rect=[0, 0.06, 1, 1])
out = pathlib.Path(__file__).resolve().parent.parent / "imgs" / "继电器-修正版.png"
fig.savefig(out, dpi=110, facecolor="#F8FAFC")
print("saved", out)