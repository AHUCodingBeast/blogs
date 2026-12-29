"""重绘 quantization.png：3 位 vs 12 位量化台阶对比（matplotlib 数据图）。

修复点：注释文字不再与子图标题重叠（改放坐标区内部）。
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from common import BG, setup  # noqa: E402

setup()

VREF = 3.3
out = Path(__file__).resolve().parent.parent / "imgs" / "quantization.png"

fig, axes = plt.subplots(1, 2, figsize=(15, 6))

# --- 左：3 位 ADC，8 级台阶 ---
ax = axes[0]
n = 3
steps = 2 ** n
x = np.linspace(0, VREF, 2000)
y = np.clip((x // (VREF / steps)), 0, steps - 1)
ax.plot(x, y, lw=2.2, color="#3776AB")
ax.set_xlim(0, VREF)
ax.set_ylim(-0.4, steps - 0.4)
ax.set_yticks(range(steps))
ax.set_title("3 位 ADC（8 级）", fontsize=15, fontweight="bold")
ax.text(0.03, 0.95, "每级 0.41V\n台阶粗 → 误差大", transform=ax.transAxes,
        va="top", color="#C00000", fontsize=12, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.4", fc="#FFF0F0", ec="#C00000"))
ax.set_xlabel("输入电压 (V)", fontsize=12, fontweight="bold")
ax.set_ylabel("数字输出", fontsize=12, fontweight="bold")
ax.grid(alpha=0.3)

# --- 右：12 位 ADC，4096 级（密到看起来是直线）---
ax = axes[1]
n = 12
steps = 2 ** n
y = np.clip((x // (VREF / steps)), 0, steps - 1)
ax.plot(x, y, lw=1.2, color="#E8871E")
ax.set_xlim(0, VREF)
ax.set_ylim(-100, steps + 100)
ax.set_title("12 位 ADC（4096 级）", fontsize=15, fontweight="bold")
ax.text(0.03, 0.95, "每级 0.8mV\n台阶密到≈直线\nESP32 用的就是它",
        transform=ax.transAxes, va="top", color="#006100", fontsize=12,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.4", fc="#F0FFF0", ec="#006100"))
ax.set_xlabel("输入电压 (V)", fontsize=12, fontweight="bold")
ax.set_ylabel("数字输出", fontsize=12, fontweight="bold")
ax.grid(alpha=0.3)

fig.suptitle("量化：把连续电压归到最近的台阶", fontsize=17, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.93])
fig.savefig(out, dpi=110, facecolor=BG)
print("saved", out)