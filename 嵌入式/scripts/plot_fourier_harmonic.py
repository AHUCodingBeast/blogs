"""重绘 fourier_harmonic_math.png：基频 + 3 次谐波叠加（matplotlib 数据图）。

修复点：x=π/6、x=π/2 的注释移到坐标区内部空白处，不再压住子图标题。
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from common import BG, setup  # noqa: E402

setup()

out = Path(__file__).resolve().parent.parent / "imgs" / "fourier_harmonic_math.png"

x = np.linspace(0, 2 * np.pi, 1000)
fund = np.sin(x)
h3 = np.sin(3 * x) / 3
total = fund + h3

fig, axes = plt.subplots(3, 1, figsize=(12, 11), sharex=True)

axes[0].plot(x, fund, lw=2.2, color="#3776AB")
axes[0].set_title("基频：sin(x)，一个周期振荡 1 次",
                  fontsize=14, fontweight="bold")

axes[1].plot(x, h3, lw=2.2, color="#E8871E")
axes[1].set_title("3 次谐波：(1/3)sin(3x)，一个周期振荡 3 次，幅值只有 1/3",
                  fontsize=14, fontweight="bold")

axes[2].plot(x, fund, lw=1.2, ls="--", color="#3776AB", alpha=0.45,
             label="基频 sin(x)")
axes[2].plot(x, h3, lw=1.2, ls="--", color="#E8871E", alpha=0.45,
             label="3 次谐波 (1/3)sin(3x)")
axes[2].plot(x, total, lw=3, color="#8B0000", label="叠加结果")
axes[2].set_title("叠加：sin(x) + (1/3)sin(3x) — 顶部变平、底部变平，开始像方波",
                  fontsize=14, fontweight="bold")
axes[2].legend(loc="upper right", fontsize=11)

# 注释放在左下空白区（该区域曲线为正值，不会相撞），箭头指向关键点
axes[2].annotate(
    "x=π/6：0.5 + 1/3 = 5/6\n（侧面被抬高）",
    xy=(np.pi / 6, 5 / 6), xytext=(0.15, -1.42),
    textcoords="data", color="#B25000", fontsize=11.5, fontweight="bold",
    arrowprops=dict(arrowstyle="->", color="#B25000", lw=1.8),
)
axes[2].annotate(
    "x=π/2：1 − 1/3 = 2/3\n（峰顶被压平）",
    xy=(np.pi / 2, 2 / 3), xytext=(2.35, -1.42),
    textcoords="data", color="#8B0000", fontsize=11.5, fontweight="bold",
    arrowprops=dict(arrowstyle="->", color="#8B0000", lw=1.8),
)
axes[2].scatter([np.pi / 6, np.pi / 2], [5 / 6, 2 / 3],
                color=["#B25000", "#8B0000"], zorder=5, s=40)

for ax in axes:
    ax.set_ylim(-1.5, 1.5)
    ax.set_ylabel("幅值", fontsize=12, fontweight="bold")
    ax.grid(alpha=0.3)
axes[2].set_xlabel("x（弧度）", fontsize=12, fontweight="bold")

fig.suptitle("基频 + 3 次谐波 = 方波的第一步", fontsize=17, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.95])
fig.savefig(out, dpi=110, facecolor=BG)
print("saved", out)