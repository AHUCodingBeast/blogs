# 从手写数字识别到 LSTM — 神经网络演进之路

> 一句话：本篇文章从"手写数字识别"这个具体问题出发，一步步引出 MLP、CNN、RNN 和 LSTM 这四种经典架构。每介绍一种新架构，都带着前一种的"痛点"来推导——不是罗列概念，而是让你理解**每种架构是在解决什么问题**。

## 一、手写数字识别：一个看似简单的问题

### 1.1 为什么要从手写数字识别说起

你给一个 5 岁小孩看一张手写数字，他能脱口而出"这是 7"。但如果让你用 `if` 语句写一个程序去判断"这是 0 还是 1 还是 2...还是 9"，你会发现根本写不出来。

**为什么传统编程搞不定？**

```python
# 用规则判断手写数字？疯了吧
def recognize_digit(image):
    # 规则 1：9 像圆圈加一竖
    # 规则 2：8 像两个圈
    # 规则 3：7 像横杠加斜杠
    # ...写到第 10 个人已经疯了
    # 更致命的是：换个写法，"7" 中间多一横，你的规则全崩
    pass
```

传统编程依赖规则，但手写数字没有精确的规则。我们需要一种**从数据中自动学习规则**的方法——这就是机器学习。

> 💡 核心思想：**不给规则，给数据。让模型自己从数据里悟出规则。**

### 1.2 MNIST：手写数字的"Hello World"

MNIST 是机器学习最经典的数据集：7 万张 28×28 的灰度手写数字图片（6 万训练 + 1 万测试）。

```python
import torch
import torchvision
import torchvision.transforms as transforms

transform = transforms.Compose([
    transforms.ToTensor(),                     # 像素值缩放到 [0, 1]
    transforms.Normalize((0.1307,), (0.3081,)) # 标准化
])

train_set = torchvision.datasets.MNIST(
    root='./data', train=True, download=True, transform=transform
)

image, label = train_set[0]
print(f"图片形状: {image.shape}")  # torch.Size([1, 28, 28])
print(f"标签: {label}")             # 5
```

一张 28×28 的图片，展平就是 **784 个数字**。我们的任务：输入 784 个数字，输出 0-9 中哪个数字。

| 概念 | 对应 |
| :--- | :--- |
| 输入 | 784 个像素值（28×28 展平） |
| 输出 | 10 个类别的概率 |
| 训练目标 | 让"正确类别"的概率尽可能高 |
| 难点 | 同一数字不同写法差别巨大，但答案一样 |

## 二、神经元：最小的计算单元

### 2.1 感知机：最简单的神经元

先从最简单的情况开始：一个输入，一个输出。

\[
y = w \cdot x + b
\]

- `w`（权重）：控制 x 对 y 的影响
- `b`（偏置）：x=0 时的默认输出

把 784 个输入全接上，写成矩阵形式——**注意看维度**：

\[
\underbrace{y}_{(1 \times 1)} = \underbrace{\mathbf{W}}_{(1 \times 784)} \cdot \underbrace{\mathbf{x}}_{(784 \times 1)} + \underbrace{b}_{(1 \times 1)}
\]

```python
import torch.nn as nn

# 784 个输入 → 10 个输出（对应 10 个数字类别）
linear = nn.Linear(in_features=784, out_features=10)

x = torch.randn(1, 784)                       # [batch=1, features=784]
y = linear(x)                                  # [1, 10]
print(f"权重 W 形状: {linear.weight.shape}")   # [10, 784]
print(f"偏置 b 形状: {linear.bias.shape}")     # [10]
# 矩阵乘法: (1×784) × (784×10) — PyTorch 内部自动转置为 [10,784]×[784,1]
```

### 2.2 激活函数：为什么不能只用线性

`y = Wx + b` 是线性变换。**问题**：无论堆多少层，多个线性变换叠在一起还是线性变换：

\[
\begin{aligned}
h_1 &= W_1 x + b_1 \\
h_2 &= W_2 h_1 + b_2 = W_2(W_1 x + b_1) + b_2 = (W_2 W_1)x + (W_2 b_1 + b_2)
\end{aligned}
\]

堆 100 层 = 还是 `y = Wx + b`，没区别。**激活函数就是在每一层之后加入非线性的"扭曲"，让多层变得有意义。**

三种最常见的激活函数，用 matplotlib 画出来：

```python
import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(-5, 5, 200)

fig, axes = plt.subplots(1, 3, figsize=(14, 4))

# Sigmoid
axes[0].plot(x, 1/(1+np.exp(-x)), 'b-', linewidth=2)
axes[0].set_title('Sigmoid: σ(x) = 1/(1+e⁻ˣ)', fontsize=12)
axes[0].set_ylim(-0.1, 1.1)
axes[0].grid(True, alpha=0.3)

# Tanh
axes[1].plot(x, np.tanh(x), 'g-', linewidth=2)
axes[1].set_title('Tanh: tanh(x)', fontsize=12)
axes[1].set_ylim(-1.1, 1.1)
axes[1].grid(True, alpha=0.3)

# ReLU
axes[2].plot(x, np.maximum(0, x), 'r-', linewidth=2)
axes[2].set_title('ReLU: max(0, x)', fontsize=12)
axes[2].set_ylim(-0.5, 5.5)
axes[2].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('activation_functions.png', dpi=150, bbox_inches='tight')
plt.show()
```

| | Sigmoid | Tanh | ReLU |
| :--- | :--- | :--- | :--- |
| 公式 | \(1/(1+e^{-x})\) | \((e^x-e^{-x})/(e^x+e^{-x})\) | \(\max(0, x)\) |
| 输出范围 | (0, 1) | (-1, 1) | [0, +∞) |
| 优点 | 可解释为概率 | 零中心，收敛更快 | 计算快、缓解梯度消失 |
| 缺点 | 两端梯度→0（梯度消失） | 两端梯度也→0 | x<0 时梯度=0 |
| 用在哪 | 二分类输出层 | RNN/LSTM 内部 | **隐藏层首选** |

> 💡 **ReLU 为什么是默认选择？** 正半轴梯度恒为 1，不会像 Sigmoid 那样两端梯度趋近 0。网络深了以后，Sigmoid 连乘会让前面层的梯度趋近 0——这就是"梯度消失"。ReLU 在正半轴完美避开了这个问题。

### 2.3 单层网络的局限

```
输入 (784) → W[784×10] → 输出 (10)
```

这只能画一条直线分割数据。MNIST 数字的分布可不是直线能分开的——**单层感知机连 MNIST 都搞不定，必须加深。**

## 三、多层网络与反向传播

### 3.1 多层感知机（MLP）

既然一层不行，就多堆几层：

```
输入 (784) → 隐藏层1 (128) → 隐藏层2 (64) → 输出 (10)
```

```python
import torch.nn as nn

class SimpleMLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc1 = nn.Linear(28*28, 128)   # 784 → 128
        self.fc2 = nn.Linear(128, 64)       # 128 → 64
        self.fc3 = nn.Linear(64, 10)        # 64  → 10
        self.relu = nn.ReLU()

    def forward(self, x):
        x = x.view(-1, 28*28)              # 展平 [batch, 1, 28, 28] → [batch, 784]
        x = self.relu(self.fc1(x))         # [batch, 784] × [784, 128] = [batch, 128]
        x = self.relu(self.fc2(x))         # [batch, 128] × [128, 64]  = [batch, 64]
        x = self.fc3(x)                    # [batch, 64]  × [64, 10]   = [batch, 10]
        return x
```

**每一步维度变化（以 batch_size=64 为例）：**

```
输入:         [64, 784]      64 张展平后的图
  ↓ W₁[784,128] + b₁[128], ReLU
fc1 输出:     [64, 128]      64 张图 × 128 个隐藏特征
  ↓ W₂[128,64] + b₂[64], ReLU
fc2 输出:     [64, 64]       进一步压缩
  ↓ W₃[64,10] + b₃[10]（不加激活函数，输出 logits）
logits:       [64, 10]       每张图 10 个"得分"
```

### 3.2 损失函数：怎么算"错了多少"

模型输出 10 个 logits（原始得分），怎么知道它答得对不对？

**第一步：Softmax 把 logits 变概率**

举个具体例子——假设模型对一张"7"的图片输出：

```
logits:       [0.3, 0.1, 0.5, 0.2, 0.1, 0.8, 0.1, 2.5, 0.2, 0.4]
                 0    1    2    3    4    5    6    7    8    9
                 ↓ Softmax
概率:         [0.04,0.03,0.05,0.04,0.03,0.07,0.03,0.55,0.06,0.10]
                                                         ↑
                                                  数字 7 概率最高=55%
```

**第二步：交叉熵 = -log(正确类别的概率)**

\[
\text{Loss} = -\log(\hat{y}_{\text{正确类别}})
\]

```
预测 7 的概率 = 0.55  →  Loss = -log(0.55) = 0.598
预测 7 的概率 = 0.99  →  Loss = -log(0.99) = 0.01（很自信，惩罚小）
预测 7 的概率 = 0.01  →  Loss = -log(0.01) = 4.60（乱猜，重罚）
```

```python
loss_fn = nn.CrossEntropyLoss()  # PyTorch 内置 softmax + 交叉熵
logits = torch.tensor([[0.3, 0.1, 0.5, 0.2, 0.1, 0.8, 0.1, 2.5, 0.2, 0.4]])
target = torch.tensor([7])       # 正确答案是 7
loss = loss_fn(logits, target)
print(f"Loss: {loss.item():.4f}")  # ~0.598
```

### 3.3 反向传播：链式法则

有了损失值，如何更新参数？——**梯度下降 + 反向传播**。

**直觉**：你站在山上（损失很大），目标是走到谷底（损失最小）。看一眼脚下哪边最陡（梯度），往最陡的下坡方向走一步，重复。

反向传播用**链式法则**自动算每一层的梯度：

\[
\frac{\partial L}{\partial w} = \frac{\partial L}{\partial y_3} \cdot \frac{\partial y_3}{\partial h_2} \cdot \frac{\partial h_2}{\partial y_2} \cdot \frac{\partial y_2}{\partial h_1} \cdot \frac{\partial h_1}{\partial y_1} \cdot \frac{\partial y_1}{\partial w}
\]

PyTorch 的 `autograd` 自动完成这个过程——你只写前向传播，反向传播自动推导。

```python
# 一次训练迭代
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

optimizer.zero_grad()      # 清空上一次的梯度（否则会累加）
logits = model(images)     # 前向传播
loss = loss_fn(logits, labels)
loss.backward()            # 反向传播：自动计算每个参数的梯度
optimizer.step()           # 更新参数: w = w - lr × grad
```

### 3.4 完整 MNIST 训练代码

```python
import torch
import torch.nn as nn
import torch.optim as optim
import torchvision
import torchvision.transforms as transforms
from torch.utils.data import DataLoader

# ======== 1. 数据 ========
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.1307,), (0.3081,))
])
train_loader = DataLoader(
    torchvision.datasets.MNIST('./data', train=True, download=True, transform=transform),
    batch_size=64, shuffle=True
)
test_loader = DataLoader(
    torchvision.datasets.MNIST('./data', train=False, download=True, transform=transform),
    batch_size=1000
)

# ======== 2. 模型 ========
class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Flatten(),
            nn.Linear(784, 256), nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(256, 128), nn.ReLU(), nn.Dropout(0.2),
            nn.Linear(128, 10),
        )
    def forward(self, x):
        return self.net(x)

model = MLP()
loss_fn = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

# ======== 3. 训练 ========
def train_epoch(model, loader):
    model.train()
    total_loss, correct, total = 0, 0, 0
    for images, labels in loader:
        optimizer.zero_grad()
        logits = model(images)
        loss = loss_fn(logits, labels)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * images.size(0)
        correct += (logits.argmax(1) == labels).sum().item()
        total += images.size(0)
    return total_loss / total, correct / total

# ======== 4. 测试 ========
def evaluate(model, loader):
    model.eval()
    total_loss, correct, total = 0, 0, 0
    with torch.no_grad():
        for images, labels in loader:
            logits = model(images)
            loss = loss_fn(logits, labels)
            correct += (logits.argmax(1) == labels).sum().item()
            total += images.size(0)
    return correct / total

for epoch in range(5):
    train_loss, train_acc = train_epoch(model, train_loader)
    test_acc = evaluate(model, test_loader)
    print(f"Epoch {epoch+1}: Train Loss={train_loss:.4f}, Acc={train_acc:.3f}, Test Acc={test_acc:.3f}")

# 期望：Epoch 5 → 测试准确率 ~98%
```

### 3.5 MLP 的致命问题：它不懂"空间"

MLP 把 28×28 展平成 784 个数那一刻，**就丢失了所有空间信息**：

```
展平前（有空间结构）：              展平后（丢失结构）：
┌─────────────────────┐            [0.1, 0.2, 0.3, 0.8, 0.9, 0.7, ...]
│ 0.1  0.2  0.3       │              ↑  0.1 和 0.8 在图中是上下相邻
│ 0.8  0.9  0.7       │                但展平后它们中间隔了 3 个位置
│ 0.4  0.5  0.6       │                网络完全不知道它们"垂直相邻"
└─────────────────────┘
```

对 MLP 来说，左上角的像素和右下角的像素没有区别——**全是 784 个独立数字**。它看不到"边缘""角点""纹理"。

> ⚠️ **类比**：MLP 像一个人把拼图全拆碎，试图凭每个碎片的颜色单独判断整幅画。CNN 则先看局部图案，再拼成整体。

| MLP 小总结 |
| :--- |
| ✅ 简单直接，MNIST 上可以达到 ~98% |
| ❌ 丢失空间结构，展平=把地图撕成碎纸片 |
| ❌ 参数爆炸：784×256 = 200,704，这才第一层 |
| ❌ 图片稍微平移/旋转就不认识；无法泛化到 224×224 的大图 |

## 四、CNN：让网络学会"看"形状

### 4.1 卷积的直觉：一个滑动的小窗口

CNN 的核心 idea：**不看整张图，一次只看一小块**。就像你读文章不是一次看整页，而是一字一句扫过去。

这个"小窗口"就是**卷积核（Kernel）**——它在图片上滑动，每次和窗口内的像素做内积。

用边缘检测来体会"卷积到底做了什么"：

```python
import torch
import torch.nn.functional as F

# 模拟一张 5×5 灰度图（中间有一条竖线边缘：左边暗，右边亮）
image = torch.tensor([
    [0., 0., 0.5, 1., 1.],
    [0., 0., 0.5, 1., 1.],
    [0., 0., 0.5, 1., 1.],
    [0., 0., 0.5, 1., 1.],
    [0., 0., 0.5, 1., 1.],
]).unsqueeze(0).unsqueeze(0)  # [1, 1, 5, 5]

# 检测"竖线边缘"的卷积核：左边-1，右边+1
vertical_edge = torch.tensor([
    [-1., 0., 1.],
    [-1., 0., 1.],
    [-1., 0., 1.],
]).unsqueeze(0).unsqueeze(0)  # [1, 1, 3, 3]

output = F.conv2d(image, vertical_edge)  # [1, 1, 3, 3]
print(output.squeeze())
# tensor([[0., 3., 0.],    ← 中间一列输出大值（检测到边缘！）
#         [0., 3., 0.],
#         [0., 3., 0.]])
```

**卷积计算的微观过程——手动走一遍：**

```
输入 3×3 窗口 (左上角):     卷积核:               逐元素乘积:
[0.0, 0.0, 0.5]           [-1.0, 0.0, 1.0]      [ 0.0, 0.0, 0.5]
[0.0, 0.0, 0.5]     ×     [-1.0, 0.0, 1.0]  =   [ 0.0, 0.0, 0.5]
[0.0, 0.0, 0.5]           [-1.0, 0.0, 1.0]      [ 0.0, 0.0, 0.5]

求和: 0+0+0.5+0+0+0.5+0+0+0.5 = 1.5 → 平坦区域输出不大

输入 3×3 窗口 (中间，跨边缘): 卷积核:               逐元素乘积:
[0.0, 0.5, 1.0]           [-1.0, 0.0, 1.0]      [ 0.0, 0.0, 1.0]
[0.0, 0.5, 1.0]     ×     [-1.0, 0.0, 1.0]  =   [ 0.0, 0.0, 1.0]
[0.0, 0.5, 1.0]           [-1.0, 0.0, 1.0]      [ 0.0, 0.0, 1.0]

求和: 0+0+1.0+0+0+1.0+0+0+1.0 = 3.0 → 边缘处输出大值！检测到了！
```

**关键洞察**：卷积核的参数是可以训练的。一开始它可能是随机数，训练后自动学会"什么样的图案重要"——有的核学边缘，有的学纹理，有的学角点。

### 4.2 CNN 的完整维度标注

```
单层 Conv2d 的维度变换：

输入:      [batch, C_in,  H_in,  W_in ]   例如 [64, 1,  28, 28]
卷积核:    [C_out, C_in,  kH,    kW   ]   例如 [16, 1,  3,  3 ]
偏置:      [C_out]                         例如 [16]
输出:      [batch, C_out, H_out, W_out]   例如 [64, 16, 26, 26]
                           ↑ H_out = H_in - kH + 1（无 padding 时）
```

```python
conv = nn.Conv2d(in_channels=1, out_channels=16, kernel_size=3, padding=1)
x = torch.randn(64, 1, 28, 28)      # [64, 1, 28, 28]
out = conv(x)                        # [64, 16, 28, 28]  ← padding=1 保持尺寸不变
print(f"卷积核形状: {conv.weight.shape}")  # [16, 1, 3, 3]
print(f"输出形状:   {out.shape}")          # [64, 16, 28, 28]
```

### 4.3 池化（Pooling）：给特征图"缩略"一下

卷积之后，特征图可能还是很大。池化就是**每个小区域只取一个代表值**——降维但保留重要信息。

```python
# 最大池化：2×2 窗口里取最大值
pool = nn.MaxPool2d(kernel_size=2, stride=2)
x = torch.randn(1, 1, 4, 4)
print("输入:")
print(x.squeeze())
# tensor([[...]])  # 4×4

out = pool(x)
print("最大池化后 (2×2):")
print(out.squeeze())  # 每个 2×2 窗口取最大值 → 变成 2×2
```

池化的效果：尺寸减半，但**最强信号**被保留下来——就像缩略图，细节丢了但轮廓还在。

### 4.4 CNN 做 MNIST：完整代码

```python
class SimpleCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 16, kernel_size=3, padding=1)   # [B,1,28,28]→[B,16,28,28]
        self.conv2 = nn.Conv2d(16, 32, kernel_size=3, padding=1)  # [B,16,14,14]→[B,32,14,14]
        self.pool = nn.MaxPool2d(2, 2)                              # 尺寸减半
        self.fc = nn.Linear(32 * 7 * 7, 10)                       # 32通道 × 7×7 = 1568 → 10

    def forward(self, x):
        x = self.pool(torch.relu(self.conv1(x)))   # [B,1,28,28]→[B,16,14,14]
        x = self.pool(torch.relu(self.conv2(x)))   # [B,16,14,14]→[B,32,7,7]
        x = x.view(x.size(0), -1)                   # [B, 32×7×7] = [B, 1568]
        x = self.fc(x)                               # [B, 10]
        return x

# 维度追踪（batch=64）：
# 输入:     [64, 1,  28, 28]
# conv1:    [64, 16, 28, 28]
# pool:     [64, 16, 14, 14]
# conv2:    [64, 32, 14, 14]
# pool:     [64, 32, 7,  7 ]
# flatten:  [64, 1568]
# fc:       [64, 10]
```

CNN 在 MNIST 上轻松达到 **99%+** 准确率，远超 MLP 的 98%。

### 4.5 CNN 的局限：它只看"一张图"

CNN 很擅长**空间模式**——边缘、纹理、形状。但很多问题是有**时间顺序**的：

- "我今天很高兴" → 情感分析，词和词之间有先后依赖
- 股票价格序列 → 昨天的价格影响今天的预测
- 语音识别 → 音素是连续变化的

**CNN 只能看固定大小的窗口，看不到"前面发生的事情对后面的影响"**。这就是 RNN 登场的理由。

| CNN 小总结 |
| :--- |
| ✅ 保留空间结构，卷积核自动学边缘/纹理/形状 |
| ✅ 参数共享（同一个核扫全图），参数量远小于 MLP |
| ✅ MNIST 99%+，平移不变性好 |
| ❌ 只能捕捉局部模式，窗口再大也有边界 |
| ❌ 不关心顺序——"我打你"和"你打我"对 CNN 来说区别不大 |
| ❌ 输入大小固定（全连接层的限制） |

> 💡 从 MLP 到 CNN 的关键飞跃：**从"看每一个像素"到"看局部图案"。** 但现实世界不只是图片——语言、语音、股票都有时间先后。接下来，RNN 和 LSTM 登场。

---

## 五、RNN：让网络学会"记"

### 5.1 序列问题：需要记忆

CNN 每次只看一张独立的图片，上一张图和下一张图没有关系。但如果输入是句子呢？

```
"我 今天 很 高兴"
```

这些词不是独立的——"高兴"是"我"的感受，"今天"是时间状语。要理解整句话，需要在处理"高兴"时还记得"我"。

**这就是序列问题：当前输出不仅依赖当前输入，还依赖过去的输入。**

### 5.2 RNN 的核心：隐藏状态（传话游戏类比）

RNN 的思想用一个类比就能说清楚——**传话游戏**：

```
小猫 →(h₁)→ 追 →(h₂)→ 蝴蝶 →(h₃)→ 它
```

每处理一个新词，RNN 都会：
1. 接收**当前词的信息**
2. 结合**上一个词的隐藏状态**（里面装着前面所有词的信息）
3. 产出**新的隐藏状态**（传给下一个词）

**数学表达**——`t` 时刻的隐藏状态：

\[
h_t = \tanh(W_{ih} \cdot x_t + b_{ih} + W_{hh} \cdot h_{t-1} + b_{hh})
\]

```
拆解（注意维度）：
  x_t:        当前输入     [batch, input_size]        例如 [1, 128]（一个词向量）
  h_{t-1}:    上一时刻隐状态 [batch, hidden_size]     例如 [1, 256]
  W_{ih}:     输入→隐层权重  [input_size, hidden_size] 例如 [128, 256]
  W_{hh}:     隐层→隐层权重  [hidden_size, hidden_size] 例如 [256, 256]
  输出 h_t:   新隐状态     [batch, hidden_size]       例如 [1, 256]
```

两个关键点：
- **`W_{ih}·x_t`**：这次输入带来了什么新信息
- **`W_{hh}·h_{t-1}`**：上次记了些什么，这次还能用上

```python
import torch.nn as nn

# 最简单的 RNN：输入维度=128（词向量），隐藏维度=256
rnn = nn.RNN(input_size=128, hidden_size=256, num_layers=1, batch_first=True)

# 模拟：batch=1，序列长度=4（"小猫 追 蝴蝶 它"）
x = torch.randn(1, 4, 128)           # [batch=1, seq_len=4, input_size=128]
h0 = torch.zeros(1, 1, 256)          # [num_layers=1, batch=1, hidden_size=256]

output, hn = rnn(x, h0)

print(f"output 形状: {output.shape}")  # [1, 4, 256] — 每一步的隐藏状态
print(f"hn 形状:     {hn.shape}")       # [1, 1, 256] — 最后一步的隐藏状态

# output[:, -1, :] == hn[0]  ← 最后一个输出 = 最终隐藏状态
```

> 💡 RNN 的魔力在于：**同一个 `W` 矩阵在所有时间步共享**。就像同一个大脑在听第 1 个词和第 100 个词——参数不变，但"记忆"（隐藏状态）在变。

### 5.3 展开看：RNN 怎么处理一句话

以句子"我 爱 北京"为例，一步步看 RNN 在做什么：

```
t=1: h₁ = tanh(W_ih·"我" + W_hh·h₀)     → h₁ 里装着"我"的信息
t=2: h₂ = tanh(W_ih·"爱" + W_hh·h₁)     → h₂ 里装着"我 爱"的信息
t=3: h₃ = tanh(W_ih·"北京" + W_hh·h₂)   → h₃ 里装着"我 爱 北京"的信息
```

到 t=3 时，`h₃` 理论上包含了整句话的信息。把它扔给一个分类器（一个全连接层），就能做情感分析。

```python
class RNNClassifier(nn.Module):
    def __init__(self, vocab_size, embed_dim, hidden_dim, num_classes):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim)  # 词表 → 词向量
        self.rnn = nn.RNN(embed_dim, hidden_dim, batch_first=True)
        self.fc = nn.Linear(hidden_dim, num_classes)           # 分类头

    def forward(self, x):                       # x: [batch, seq_len] 整数序列
        x = self.embedding(x)                   # [batch, seq_len, embed_dim]
        _, hn = self.rnn(x)                    # hn: [1, batch, hidden_dim]
        out = self.fc(hn.squeeze(0))           # [batch, num_classes]
        return out
```

### 5.4 BPTT：穿越时间的反向传播

RNN 的反向传播叫 **BPTT（Backpropagation Through Time）**——把时间轴展开再反向传播：

```
前向:  h₀ → h₁ → h₂ → h₃ → Loss
反向:  Loss 的梯度沿时间轴反向传递：
       ∂L/∂h₃ → ∂L/∂h₂ → ∂L/∂h₁ → ∂L/∂W

每一步都要乘以 W_hh（递归权重），而且是连乘！
```

### 5.5 梯度消失：RNN 的致命伤

**问题就出在 `W_hh` 的连乘上。**

假设处理一个 100 词的句子——梯度需要反向经过 100 个时间步，每一步都乘以 `W_hh`：

```
∂L/∂h₁ = ∂L/∂h₁₀₀ · W_hh⁹⁹

如果 W_hh 的特征值 < 1：W_hh⁹⁹ → 0，梯度消失 → 前面的词学不到
如果 W_hh 的特征值 > 1：W_hh⁹⁹ → ∞，梯度爆炸 → 参数更新失控
```

回到"传话游戏"的类比：**经过 100 个人传话后，第一个人说的内容基本丢光了**。RNN 处理长序列时，最前面词的信息经过层层传递后几乎消失。

```
"小猫 在 花园 里 追 一只 色彩 鲜艳 的 蝴蝶，因为 它 很..."

问: "它"指的是谁？→ 需要回头看"小猫"
但 RNN 传了 11 步，"小猫"的梯度快消失了 → "它"看不到"小猫"，只能猜
```

### 5.6 RNN 的一些改进尝试

除了 Vanilla RNN，还有一些变体：

```python
# GRU（门控循环单元）：RNN 和 LSTM 之间的折中
gru = nn.GRU(input_size=128, hidden_size=256, batch_first=True)

# 多层 RNN：堆叠多个 RNN
rnn_stacked = nn.RNN(input_size=128, hidden_size=256, num_layers=3, batch_first=True)

# 双向 RNN：同时从前到后、从后到前读取
rnn_bi = nn.RNN(input_size=128, hidden_size=256, bidirectional=True, batch_first=True)
# 输出 hidden_size 翻倍 → [batch, seq_len, 512]
```

但这些都不能**根本**解决长距离依赖的问题。真正的答案——LSTM。

| RNN 小总结 |
| :--- |
| ✅ 能处理变长序列，每一步共享参数 |
| ✅ 隐藏状态累积历史信息——有"记忆" |
| ❌ 梯度消失/爆炸——长序列前面学不到，后面记不住 |
| ❌ 串行计算——t 时刻必须等 t-1 算完，无法并行 |
| ❌ 实际有效记忆长度：大约 20-30 步，再长就"忘"了 |

---

## 六、LSTM：给记忆装上"门"

### 6.1 问题：哪些该记，哪些该忘

RNN 把所有过去信息不加区分地塞进隐藏状态——不管重要不重要，全揉在一起。但人不是这么记东西的：你读一篇文章，会**选择性**记住关键信息，忽略不重要的细节。

LSTM 的核心创新就是引入**"门"（Gate）机制**——让网络自己学会：
- 什么时候**记住**新信息
- 什么时候**忘记**旧信息
- 什么时候**输出**记忆

### 6.2 LSTM 的结构全景

LSTM 在每个时间步维护两个"记忆"：

| | 隐藏状态 `h_t` | 细胞状态 `c_t` |
| :--- | :--- | :--- |
| 作用 | 短期记忆，决定对外输出什么 | 长期记忆，稳定传递信息 |
| 类比 | 你这会儿在想什么 | 你记得的知识 |
| 形状 | `[batch, hidden_size]` | `[batch, hidden_size]` |

LSTM 通过三个"门"来控制信息流：

```
              遗忘门                输入门                输出门
          决定丢掉什么            决定存入什么           决定透露什么

c_{t-1} ──→ [ × σ(...) ] ──→ [ + σ(...)×tanh(...) ] ──→ c_t
                               ↑
h_{t-1}, x_t ──→ 三扇门的输入都是 [h_{t-1}, x_t] 拼接
                               ↓
c_t ──→ [ × σ(...) ] ──→ h_t = σ(...) × tanh(c_t)
              ↑
            输出门
```

### 6.3 遗忘门：决定丢掉什么旧记忆

\[
f_t = \sigma(W_f \cdot [h_{t-1}, x_t] + b_f)
\]

```
遗忘门 f_t 是一个 0~1 之间的向量（Sigmoid 输出），乘以 c_{t-1}:
- 位置接近 0 → "这部分旧记忆我不要了"
- 位置接近 1 → "这部分旧记忆保留"
```

**例子**：读到"小猫追蝴蝶" → 现在读到"转换话题，我们来聊聊..." → 遗忘门把关于猫和蝴蝶的记忆擦掉大部分。

### 6.4 输入门：决定存什么新信息

输入门分两步：

**① 决定更新哪些位置**（Sigmoid）：

\[
i_t = \sigma(W_i \cdot [h_{t-1}, x_t] + b_i)
\]

**② 创建候选新信息**（Tanh）：

\[
\tilde{c}_t = \tanh(W_c \cdot [h_{t-1}, x_t] + b_c)
\]

**③ 更新细胞状态**：

\[
c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t
\]

```
新细胞状态 = 旧记忆 × 遗忘门  +  新信息 × 输入门
              ↑ 留下的部分        ↑ 新加的部分
```

**例子**：读到"小猫追蝴蝶" → 词向量里"小猫"的语义被提取出来 → 输入门打开，"猫科动物、毛茸茸"这类信息写入细胞状态。

### 6.5 输出门：决定对外说什么

\[
o_t = \sigma(W_o \cdot [h_{t-1}, x_t] + b_o)
\]
\[
h_t = o_t \odot \tanh(c_t)
\]

```
输出门决定"从长期记忆中提取哪些部分用于当前输出"
- o_t 接近 0 → 这部分记忆暂时不说
- o_t 接近 1 → 这部分记忆现在要用
```

**例子**：现在要预测下一个词，细胞状态里有"小猫、花园、追蝴蝶、累"等。但当前输出门可能只放行"小猫 + 累"，输出"小猫很累"。

### 6.6 为什么 LSTM 能解决梯度消失

回头看细胞状态的更新公式：

\[
c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t
\]

**关键**：细胞状态 `c_t` 到 `c_{t-1}` 的梯度除了乘遗忘门 `f_t` 之外，还有一个**加法旁路** `+ i_t ⊙ c̃_t`。

```
RNN:    ∂h_t/∂h_{t-1} = W_hh · tanh'(...)   ← 每一步都乘同一个矩阵，连乘后消失
LSTM:   ∂c_t/∂c_{t-1} = f_t + (额外项)       ← 有加法！梯度可以通过加法直接传递
```

> 💡 **类比**：RNN 像一条没有岔路的管道，水流越远损耗越大。LSTM 的细胞状态像一条**高速公路**，旁边有出入口（门）——该下去的信息下去，该上来的信息上来，但高速公路本身一直畅通。

### 6.7 LSTM 的 PyTorch 实现

```python
import torch.nn as nn

class LSTMClassifier(nn.Module):
    def __init__(self, vocab_size, embed_dim, hidden_dim, num_classes):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.lstm = nn.LSTM(embed_dim, hidden_dim, num_layers=2, batch_first=True, dropout=0.3)
        self.fc = nn.Linear(hidden_dim, num_classes)

    def forward(self, x):                         # x: [batch, seq_len]
        x = self.embedding(x)                      # [batch, seq_len, embed_dim]
        out, (hn, cn) = self.lstm(x)              # out: [batch, seq_len, hidden_dim]
                                                   # hn:  [2, batch, hidden_dim]
                                                   # cn:  [2, batch, hidden_dim]
        last_out = out[:, -1, :]                   # [batch, hidden_dim]  取最后一步
        logits = self.fc(last_out)                  # [batch, num_classes]
        return logits

# 维度追踪（batch=32, seq_len=50, vocab_size=10000, embed_dim=256, hidden_dim=512）:
# 输入:      [32, 50]                    32 句话，每句 50 个词
# embedding: [32, 50, 256]               每个词变成 256 维向量
# lstm out:  [32, 50, 512]               每步输出 512 维
# last_out:  [32, 512]                   最后一步
# fc:        [32, 2]                     二分类（正面/负面）
```

### 6.8 LSTM 的局限

LSTM 解决了梯度消失，但带来了新问题：

```
1. 还是串行的——t 时刻必须等 t-1 算完，无法并行
2. 参数量大——4 个门 × (hidden_size × (hidden_size + input_size))
3. 有效记忆长度仍然有限——几百步还行，上千步也撑不住
4. 理解长文本仍然费劲——"它"要看"小猫"，中间隔了 500 个词，LSTM 也悬
```

**这引出了下一个问题**：能不能不"逐步传递"记忆，而是——

**让每个词直接"看到"所有其他词？**

这就是注意力机制（Attention）要解决的问题，我们下篇见。

| LSTM 小总结 |
| :--- |
| ✅ 三个门（遗忘/输入/输出）让网络学会选择性记忆 |
| ✅ 细胞状态的加法旁路有效缓解梯度消失 |
| ✅ 实际可用记忆长度大幅提升（数十到数百步） |
| ❌ 仍然串行计算，无法并行训练 |
| ❌ 超长序列（500+ 词）仍然有遗忘问题 |
| ❌ 参数量约为同尺寸 RNN 的 4 倍 |

---

## 全文总结：四种架构演进全景图

```
问题: 手写数字识别（784个像素 → 10个类别）

  MLP: 所有像素全连接 → 准确率 98%，但展平丢失空间结构，参数爆炸
   ↓ 痛点：不懂形状，只看"散落的像素点"
  CNN: 滑动窗口看局部 → 准确率 99%+，保留空间结构，参数共享
   ↓ 痛点：只能看一张图，不关心顺序（"我打你" = "你打我"）
  RNN: 隐藏状态传递记忆 → 能处理序列，记住历史
   ↓ 痛点：长序列梯度消失，传着传着就忘了
 LSTM: 三个门控制记忆流 → 解决梯度消失，选择性记忆
   ↓ 痛点：还是串行慢，还是不够长
Transformer: 注意力机制 → 下篇继续...
```

| 架构 | 擅长 | 不擅长 | 关键创新 |
| :--- | :--- | :--- | :--- |
| MLP | 简单分类 | 图像（丢失空间）、序列 | 非线性激活 + 反向传播 |
| CNN | 图像（空间模式）| 序列（顺序）| 卷积核共享 + 池化 |
| RNN | 短序列 | 长序列（梯度消失）| 隐藏状态（记忆）|
| LSTM | 中长序列 | 超长序列、并行 | 门控机制（选择性记忆） |

> 💡 下篇预告：《从词向量到 Transformer — LLM 的核心基石》将介绍：词向量（Embedding）→ 注意力机制（Attention）→ Transformer 全景 → 从 Transformer 到 LLM。