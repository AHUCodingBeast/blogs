"""嵌入式笔记绘图公共工具。

约定（见仓库根 AGENT.md）：
- 数据统计图 / 波形图：matplotlib / seaborn
- 电路图：schemdraw
- 流程图 / 时序图：Mermaid（写在 markdown 里，不生成 png）
"""
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import schemdraw  # noqa: E402
from schemdraw import elements as elm  # noqa: E402,F401
from schemdraw.elements.transistors import NMos, PMos  # noqa: E402,F401

BG = "#F8FAFC"
NOTE_BG = "#FFFBE6"


def setup():
    # STHeiti/Heiti TC 简体字形覆盖全；PingFang HK 缺部分简体字（如「稳」）
    schemdraw.config(font="STHeiti", fontsize=13, lw=2)
    plt.rcParams["font.family"] = ["STHeiti", "Heiti TC", "Arial Unicode MS"]
    plt.rcParams["axes.unicode_minus"] = False


def new_drawing():
    return schemdraw.Drawing(show=False, dpi=150, transparent=True)


def render(dwg):
    """把 schemdraw Drawing 渲染成 numpy 图像。"""
    return plt.imread(io.BytesIO(dwg.get_imagedata("png")))


def C(el, name="center"):
    """取元素锚点的【绝对】坐标元组，供 .at() 使用。

    注意：el.anchors 是局部坐标，el.absanchors 才是绝对坐标。
    """
    return tuple(el.absanchors[name])


def compose(images, titles, outfile, suptitle=None, notes=None,
            figsize=None, dpi=110):
    """把多张 schemdraw 渲染图横向拼成一张 png。

    notes: [(panel_idx, text, color), ...] 面板下方的说明框
    """
    n = len(images)
    if figsize is None:
        figsize = (7.2 * n, 6.2)
    fig, axes = plt.subplots(1, n, figsize=figsize, squeeze=False)
    axes = axes[0]
    for ax, img, t in zip(axes, images, titles):
        ax.imshow(img)
        ax.axis("off")
        if t:
            ax.set_title(t, fontsize=15, fontweight="bold", pad=10)
    if notes:
        for idx, text, color in notes:
            axes[idx].text(
                0.5, -0.02, text, transform=axes[idx].transAxes,
                color=color, fontsize=12, fontweight="bold",
                ha="center", va="top",
                bbox=dict(boxstyle="round,pad=0.45", fc=NOTE_BG, ec=color),
            )
    if suptitle:
        fig.suptitle(suptitle, fontsize=17, fontweight="bold")
        fig.tight_layout(rect=[0, 0.02, 1, 0.94])
    else:
        fig.tight_layout(rect=[0, 0.02, 1, 1])
    fig.savefig(outfile, dpi=dpi, facecolor=BG)
    plt.close(fig)
    print("saved", outfile)