"""重绘 gpio_input_loading.png：高阻抗 vs 低阻抗引脚对分压读数的影响（schemdraw 双面板）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import compose, elm, new_drawing, render, setup  # noqa: E402

setup()
out = Path(__file__).resolve().parent.parent / "imgs" / "gpio_input_loading.png"


def wire(d, a, b):
    d += elm.Line().at(a).to(b)


def panel(pin_label, color):
    with new_drawing() as d:
        d += elm.Vdd(label="3.3V").at((0, 3.4))
        d += elm.ResistorVar(label="土壤湿度传感器", labelloc="left").at((0, 3.4)).to((0, 1.7))
        d += elm.Dot().at((0, 1.7))
        d += elm.Label(label="Vout", loc="center", color="#006100").at((-1.2, 1.7))
        d += elm.Resistor(label="R2 10kΩ", labelloc="left").at((0, 1.7)).to((0, -0.5))
        d += elm.Ground().at((0, -0.5))
        wire(d, (0, 1.7), (2.4, 1.7))
        d += elm.Label(label="接 ESP32 GPIO34", loc="center", color=color).at((1.6, 2.05))
        d += elm.Resistor(label="", color=color).at((2.4, 1.7)).to((2.4, -0.5))
        d += elm.Label(label=pin_label, loc="center", color=color).at((3.9, 0.6))
        d += elm.Ground().at((2.4, -0.5))
    return render(d)


img_a = panel("引脚输入阻抗\n≈ GΩ", "#006100")
img_b = panel("引脚假设阻抗\n= 1kΩ", "#C00000")

compose(
    [img_a, img_b],
    ["引脚高阻抗：几乎不取电流", "假设引脚低阻抗 (1kΩ)：偷走电流"],
    out,
    suptitle="输入引脚为什么必须高阻抗？",
    notes=[
        (0, "I ≈ 0 → 分压比不变 → Vout = 1.2V，读数准确\n传感器电路完全不受干扰", "#006100"),
        (1, "引脚 1kΩ 并联在 R2 上 → R2 // 1kΩ = 909Ω\n分压比变了 → Vout 从 1.2V 掉到 0.3V，读数完全不准！", "#C00000"),
    ],
    figsize=(15, 7.5),
)