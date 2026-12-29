# 从词向量到 Transformer — LLM 的核心基石

> 一句话：上篇讲到 LSTM 用门控机制解决了梯度消失，但仍是串行的、超长序列还是记不住。本篇介绍的 Transformer 彻底抛弃"逐步传递记忆"，改用"注意力机制"让每个词一次性看到所有词——这正是 ChatGPT、Claude 等大语言模型的底座。

## 一、词向量：让计算机"认识"词语

### 1.1 One-Hot 编码：最简单也最没用

计算机只认数字。最简单方案——给每个词分配唯一编号：

```python
vocab = {"猫": 0, "狗": 1, "苹果": 2, "香蕉": 3}  # 词表大小=4

"猫" → [1, 0, 0, 0]     # 长度 = 词表大小（4）
"狗" → [0, 1, 0, 0]
```

One-Hot 有三个致命问题：

```
问题 1：维度爆炸。词表 5 万个词 → 每个向量 5 万维，其中 49999 个是 0
问题 2：没有语义。任意两个词的 One-Hot 点积都=0，猫和狗跟猫和石头的距离一样
问题 3：无法计算。没有"国王 - 男人 + 女人 ≈ 女王"这种语义运算
```

> 💡 One-Hot 就像每人发一张工牌写着"第 3721 号"。你完全看不出这人是男是女、哪个部门。

### 1.2 Word2Vec 的直觉

**核心思想**：含义相近的词，出现的上下文也相似。让模型学习"根据上下文预测词"，学出来的中间产物就是能表达语义的稠密向量。

经典例子：

\[
\mathbf{v}_{\text{国王}} - \mathbf{v}_{\text{男人}} + \mathbf{v}_{\text{女人}} \approx \mathbf{v}_{\text{女王}}
\]

这说明向量空间里有"语义方向"——去掉男性语义、加上女性语义，国王就变成了女王。

### 1.3 Embedding 层：可训练的查表操作

现代深度学习里，"词向量"就是 `nn.Embedding`——**一张可训练的查找表**：

```python
import torch
import torch.nn as nn

# 词表大小=10000，每个词用 512 维向量表示
embedding = nn.Embedding(num_embeddings=10000, embedding_dim=512)

# "我 爱 北京" → 假设 ID 为 [23, 456, 1999]
input_ids = torch.tensor([[23, 456, 1999]])     # [1, 3]

vectors = embedding(input_ids)                   # [1, 3, 512]
print(f"词向量形状: {vectors.shape}")

# 内部等价于查表:
# embedding.weight 形状: [10000, 512]
# 输入 [23, 456, 1999] → 取出第 23、456、1999 行
```

**维度变化**：

```
输入 ID:      [batch, seq_len]             例如 [32, 50]
Embedding:    [batch, seq_len, embed_dim]  例如 [32, 50, 512]
```

> 💡 Embedding = 一个 `[vocab_size × embed_dim]` 的大矩阵。训练中这些 512 维向量会不断调整——含义相近的词被"拉近"，不相关的被"推远"。

| One-Hot vs Embedding |
| :--- |
| One-Hot: 维度=词表大小（5万维），稀疏，无语义 |
| Embedding: 维度自定（512维），稠密，有语义 |
| 本质区别: Embedding 是**学出来的**，不是编码出来的 |

---

## 二、注意力机制：每个词直接"看"所有词

### 2.1 从 LSTM 的痛点说起

上篇讲到，LSTM 处理句子还是"串行传话"：

```
"小猫" →(LSTM)→ "追" →(LSTM)→ "蝴蝶" →(LSTM)→ "它"
```

处理到"它"时，需要通过前面 3 步的记忆才能关联到"小猫"。中间隔了 500 个词？LSTM 也悬。

**Transformer 的思路**：别传话了，让"它"一次性看到前面所有词：

```
       小猫      追      蝴蝶
         \       |       /
          \      |      /
             "它" (同时看所有词)
```

### 2.2 Q、K、V：数据库查询类比

每个词经过 Embedding 后是一个 512 维向量。但那只是语义表示——要让它"检索"其他词，还需要三套不同的投影：

| 角色 | 数据库类比 | 大白话 |
| :--- | :--- | :--- |
| **Q（Query）** | 你输入的查询 `WHERE name LIKE '%猫%'` | 我现在想找什么 |
| **K（Key）** | 每行数据的索引/标签 | 我是什么，能被怎么检索 |
| **V（Value）** | 这行数据的实际内容 | 如果你选中我，我能提供什么 |

**为什么要分三个？** "我想找什么"（Q）和"我是什么"（K）是两回事；"标签"（K）和"内容"（V）也是两回事——书名不等于书的内容。

### 2.3 注意力计算四步走

以句子 **"小猫追蝴蝶，因为它___"** 为例，模型要搞清楚"它"指的是谁。

**第一步：生成 Q、K、V**——每个词分别乘上三个矩阵

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

d_model = 512
d_k = 64
W_Q = nn.Linear(d_model, d_k, bias=False)   # [512, 64]
W_K = nn.Linear(d_model, d_k, bias=False)
W_V = nn.Linear(d_model, d_k, bias=False)

x = torch.randn(4, 512)    # 4 个词的词向量: "小猫""追""蝴蝶""它"
Q = W_Q(x)                  # [4, 64] — 每个词的 Query
K = W_K(x)                  # [4, 64] — 每个词的 Key
V = W_V(x)                  # [4, 64] — 每个词的 Value
```

**第二步：打分**——拿"它"的 Q 和所有 K 做点积，再缩放

\[
\text{scores} = \frac{q_4 \cdot K^T}{\sqrt{d_k}}
\]

```python
q4 = Q[3]                               # [64] — "它"的 Query
scores = torch.matmul(q4, K.T) / (d_k ** 0.5)  # [4]
# 输出示例: [5.2, 0.8, 0.3, 3.1] — "小猫"得分最高
```

> ⚠️ 除以 `√d_k` 很关键：维度越大点积越大，Softmax 会极度尖锐（梯度→0）。缩放让 Softmax 保持平缓。

**第三步：归一化**——Softmax 把分数变成权重（加起来=1）

```python
weights = F.softmax(scores, dim=-1)
# [0.85, 0.01, 0.01, 0.13]
# "小猫" 85% — 模型懂了，"它"主要指小猫
# "它"   13% — 自己看自己
# "追""蝴蝶"各 1%
```

**第四步：加权混合**——按权重把各词的 V 加权求和

```python
out = torch.matmul(weights, V)  # [4] × [4, 64] = [64]
# "它"的新向量 = 85% × v(小猫) + 1% × v(追) + 1% × v(蝴蝶) + 13% × v(它)
```

"它"的新表示里灌满了"小猫"的信息 → 模型知道了"它=小猫" → 下一词预测"饿"。

### 2.4 矩阵化：一次算完所有词

上面只算了"它"一个词。实际把所有词一起算——**这就是缩放点积注意力**：

\[
\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right) V
\]

```python
def attention(Q, K, V):
    d_k = Q.size(-1)
    scores = torch.matmul(Q, K.T) / (d_k ** 0.5)   # [4, 4]
    weights = F.softmax(scores, dim=-1)
    return torch.matmul(weights, V)                 # [4, 64]

output = attention(Q, K, V)
```

**维度追踪——这是关键：**

```
Q: [4, 64]    K.T: [64, 4]    Q×K.T: [4, 4]
                                          ↑
                              每一行 = 这个词对所有词的注意力分数

注意力矩阵 [4, 4]:
       小猫  追  蝴蝶  它
小猫  [0.4, 0.2, 0.2, 0.2]
追    [0.3, 0.3, 0.2, 0.2]
蝴蝶  [0.2, 0.2, 0.4, 0.2]
它    [0.85,0.01,0.01,0.13]  ← "它"85% 关注"小猫"

weights × V: [4, 4] × [4, 64] = [4, 64]
每个词获得"所有被关注词"的加权信息
```

### 2.5 多头注意力：多角度"看"

一个头只能关注一种关系。**多头 = 多套不同的 Q/K/V 投影**，每个头学到不同关注模式：

```
头 1: "它" → 关注 "小猫"（主语指代）
头 2: "它" → 关注 "追"  （动作关系）
...
头 8: "它" → 关注 "因为"（因果关系）
```

最后把所有头的输出拼起来，再做一个线性变换。

```python
class MultiHeadAttention(nn.Module):
    def __init__(self, d_model=512, n_heads=8):
        super().__init__()
        self.d_k = d_model // n_heads               # 512/8 = 64
        self.n_heads = n_heads

        self.W_Q = nn.Linear(d_model, d_model)       # 一次投影所有头
        self.W_K = nn.Linear(d_model, d_model)
        self.W_V = nn.Linear(d_model, d_model)
        self.W_O = nn.Linear(d_model, d_model)       # 合并多头输出

    def forward(self, x):
        batch, seq_len, d_model = x.shape            # [32, 50, 512]

        # 1. 线性投影 → 拆成多头
        Q = self.W_Q(x).view(batch, seq_len, self.n_heads, self.d_k).transpose(1, 2)
        K = self.W_K(x).view(batch, seq_len, self.n_heads, self.d_k).transpose(1, 2)
        V = self.W_V(x).view(batch, seq_len, self.n_heads, self.d_k).transpose(1, 2)
        # 每个: [32, 8, 50, 64]

        # 2. 缩放点积注意力（每个头独立）
        scores = torch.matmul(Q, K.transpose(-2, -1)) / (self.d_k ** 0.5)
        # [32, 8, 50, 50]
        weights = F.softmax(scores, dim=-1)
        attn = torch.matmul(weights, V)
        # [32, 8, 50, 64]

        # 3. 合并多头
        attn = attn.transpose(1, 2).contiguous().view(batch, seq_len, d_model)
        # [32, 50, 512]

        return self.W_O(attn)                        # [32, 50, 512]

# 测试
mha = MultiHeadAttention()
x = torch.randn(32, 50, 512)
out = mha(x)
print(f"多头注意力输出: {out.shape}")  # [32, 50, 512] ← 输入输出形状相同
```

| 注意力机制总结 |
| :--- |
| 三步：打分（Q·K/√d_k）→ 归一化（Softmax）→ 加权（×V） |
| 自注意力：Q、K、V 都来自同一输入——自己看自己 |
| 多头：多套投影，从不同"角度"关注 |
| 核心好处：任意两个词之间 O(1) 距离，不受序列长度影响 |

---

## 三、Transformer 架构详解

有了注意力机制，接下来把它装进 Transformer。集中讲三个核心组件：**多头自注意力**、**层归一化**、**前馈网络（MLP）**。

### 3.1 位置编码：模型需要知道"顺序"

注意力机制本身对位置不敏感——"我 爱 你"和"你 爱 我"在 Softmax 看来是一样的（只看 Q·K，不管顺序）。

**解法：给每个位置加一个独特的信号。** 最常用正弦余弦位置编码：

```
位置 pos 的偶数维度：sin(pos / 10000^(2i/d_model))
位置 pos 的奇数维度：cos(pos / 10000^(2i/d_model))
```

```python
import math

def sinusoidal_pe(seq_len, d_model):
    pe = torch.zeros(seq_len, d_model)                # [50, 512]
    position = torch.arange(seq_len).unsqueeze(1)     # [50, 1]
    div_term = torch.exp(
        torch.arange(0, d_model, 2) * (-math.log(10000.0) / d_model)
    )
    pe[:, 0::2] = torch.sin(position * div_term)
    pe[:, 1::2] = torch.cos(position * div_term)
    return pe.unsqueeze(0)                              # [1, 50, 512]

pe = sinusoidal_pe(seq_len=50, d_model=512)
# 使用：
# x = embedding(input_ids) + pe    ← 直接加到词向量上
```

> 💡 位置编码直接加到 Embedding 上——模型同时获得"语义"+"位置"。

### 3.2 Transformer Block 的结构

一个 Encoder Block 包含两个子层，每个子层都是 **子层 + 残差连接 + 层归一化**：

```
输入 x ──→ [多头自注意力] ──→ + ──→ [LayerNorm] ──→ [前馈网络(MLP)] ──→ + ──→ [LayerNorm] ──→ 输出
              ↑                                          ↑
              └────── 残差连接 ──────────────────────────┘
```

三个核心组件逐一拆解：

#### ① 多头自注意力

就是第二章讲的内容。在 Block 里输入 `x` 同时充当 Q、K、V 的来源——**自己看自己**，每个词吸收所有词的信息。

#### ② 残差连接 + 层归一化（重点）

**残差连接（Add）**：`output = LayerNorm(x + SubLayer(x))`

为什么不直接丢掉 `x`？因为深层网络容易梯度消失。残差连接提供了一条**"高速直达通道"**，梯度可以直接跳过注意力/FFN 传回前面层。

**层归一化（LayerNorm）**：这是面试最常见的问题之一——**为什么 Transformer 用 LayerNorm 而不用 BatchNorm？**

先对比两种归一化的差别：

```
BatchNorm（跨样本归一化）：          LayerNorm（跨特征归一化）：
  样本1: [a1, a2, ..., a512]         样本1: [a1, a2, ..., a512]  ← 独立归一化
  样本2: [b1, b2, ..., b512]         样本2: [b1, b2, ..., b512]  ← 独立归一化
    ↓ 对 a1,b1 做归一化                ↓ 对 a1..a512 做归一化
    ↓ 对 a2,b2 做归一化                 不依赖 batch_size
   依赖 batch_size                    训练/推理完全一致
```

**为什么 NLP 必须用 LayerNorm：**

| | BatchNorm | LayerNorm |
| :--- | :--- | :--- |
| 归一化维度 | 跨样本，同特征 | 跨特征，同样本 |
| 依赖 batch_size | ✅（batch 太小方差不准） | ❌（每个样本独立） |
| 变长序列支持 | ❌（padding 位置无法归一化） | ✅（天然适配） |
| 训练/推理一致 | ❌（推理用训练期统计量） | ✅（完全一致） |

```python
class LayerNorm(nn.Module):
    def __init__(self, d_model, eps=1e-6):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(d_model))   # 可学习缩放 [512]
        self.beta  = nn.Parameter(torch.zeros(d_model))   # 可学习平移 [512]
        self.eps = eps

    def forward(self, x):                                  # x: [32, 50, 512]
        mean = x.mean(dim=-1, keepdim=True)                # [32, 50, 1]
        std  = x.std(dim=-1, keepdim=True, unbiased=False) # [32, 50, 1]
        return self.gamma * (x - mean) / (std + self.eps) + self.beta

# PyTorch 内置
ln = nn.LayerNorm(512)
x = torch.randn(32, 50, 512)
out = ln(x)
print(f"均值: {out.mean().item():.6f}")   # 接近 0
print(f"标准差: {out.std().item():.4f}")    # 接近 1
```

#### ③ 前馈网络（MLP）—— 就是全连接

Transformer 论文里叫 Feed-Forward Network，本质是**两层全连接 + ReLU**：

```python
class FeedForward(nn.Module):
    def __init__(self, d_model=512, d_ff=2048):
        super().__init__()
        self.fc1 = nn.Linear(d_model, d_ff)    # 升维 512 → 2048
        self.fc2 = nn.Linear(d_ff, d_model)    # 降维 2048 → 512

    def forward(self, x):                        # [32, 50, 512]
        x = F.relu(self.fc1(x))                 # [32, 50, 2048]
        x = self.fc2(x)                          # [32, 50, 512]
        return x
```

为什么注意力后面还要接一个 MLP？**分工不同：**

| 多头自注意力 | 前馈网络（MLP） |
| :--- | :--- |
| 跨词交流——"它"和"小猫"建立联系 | 独立思考——吸收信息后自己琢磨 |
| 混合不同位置的信息 | 对每个位置独立做非线性变换 |
| "开会讨论" | "各自消化" |

### 3.3 完整 Encoder Block

把三个组件组装起来：

```python
class TransformerEncoderBlock(nn.Module):
    def __init__(self, d_model=512, n_heads=8, d_ff=2048, dropout=0.1):
        super().__init__()
        self.self_attn = MultiHeadAttention(d_model, n_heads)
        self.norm1 = nn.LayerNorm(d_model)
        self.ffn = FeedForward(d_model, d_ff)
        self.norm2 = nn.LayerNorm(d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x):                                     # [32, 50, 512]
        # 子层 1：自注意力 + 残差 + LayerNorm
        attn_out = self.self_attn(x)
        x = self.norm1(x + self.dropout(attn_out))           # [32, 50, 512]
        # 子层 2：前馈网络 + 残差 + LayerNorm
        ffn_out = self.ffn(x)
        x = self.norm2(x + self.dropout(ffn_out))            # [32, 50, 512]
        return x

# 测试
block = TransformerEncoderBlock()
x = torch.randn(32, 50, 512)
out = block(x)
print(f"Encoder Block 输出: {out.shape}")  # [32, 50, 512] ← 形状不变！
```

### 3.4 完整前向传播维度追踪

6 层 Encoder，输入 batch=32，seq_len=50，d_model=512：

```
1. Embedding:        [32, 50]     → [32, 50, 512]
2. + 位置编码:       [32, 50, 512] + [1, 50, 512] = [32, 50, 512]
3. Block × 6:         [32, 50, 512] → ... → [32, 50, 512]  ← 形状全程不变！
   每层内部：
   ├─ 多头自注意力:  [32,50,512] → [32,8,50,64] → [32,50,512]
   ├─ Add + LayerNorm: [32,50,512] → [32,50,512]
   ├─ FFN(MLP):       [32,50,512] → [32,50,2048] → [32,50,512]
   └─ Add + LayerNorm: [32,50,512] → [32,50,512]
```

**形状全程不变——这就是残差架构的精妙之处：可以轻松堆叠几十层。**

### 3.5 Encoder 和 Decoder

完整 Transformer 有 Encoder 和 Decoder 两部分：

```
翻译任务：   "I love Beijing"  ──→  Encoder  ──→  Decoder  ──→  "我 爱 北京"

Encoder: 把源序列"理解"成丰富的向量表示
Decoder: 根据 Encoder 的输出，逐个生成目标序列
  ├─ Masked Self-Attention: 只能看到已生成的词（不能偷看未来）
  └─ Cross-Attention: Q 来自 Decoder，K/V 来自 Encoder
```

但 **GPT 只用 Decoder**（去掉 Cross-Attention），因为生成任务不需要"对照另一个序列"。

| Transformer 架构三核心 |
| :--- |
| **多头自注意力**：每个词看到所有词，吸收上下文（"开会讨论"） |
| **层归一化**：每个样本独立归一化，不依赖 batch_size，适配变长序列 |
| **前馈网络（MLP）**：512→2048→512，对每个词独立思考（"各自消化"） |

---

## 四、从 Transformer 到 LLM

### 4.1 GPT：只用 Decoder

GPT = **G**enerative **P**re-trained **T**ransformer。它只用 Transformer 的 Decoder 部分：

```
GPT 的结构（简化）：
  [Masked Self-Attention]  ← 只看前面的词，不能偷看未来
  [LayerNorm]
  [Feed-Forward]
  [LayerNorm]
  (重复 N 层，GPT-3 有 96 层)
  最终预测下一个词
```

> 💡 GPT 把"预测下一个词"做到极致——语料够大、模型够大，语法、知识、推理都会自然涌现，因为这些能力都可以归约为"预测下一个词"。

### 4.2 训练三阶段

大语言模型训练分三步：

```
阶段 1: 预训练 (Pre-training)
  └─ 海量互联网文本，自监督：给定前文，预测下一个词
  └─ 数月 × 数千 GPU × 几百万美元电费
  └─ 产出：一个"接着往下说"能力极强的基座模型

阶段 2: 监督微调 (SFT)
  └─ 人工标注的高质量问答对（几千到几万条）
  └─ 教会模型按指令格式回答——"听得懂人话"
  └─ 产出：能按指令回答的助手模型

阶段 3: RLHF（人类反馈强化学习）
  └─ 人类对模型的不同回答打分排序
  └─ 训练"奖励模型"→ 用 PPO 优化原模型
  └─ 产出：回答更有用、更安全、更符合人类偏好
```

> 一句话：**预训练学会说话，微调学会听话，RLHF 学会说好话。**

### 4.3 为什么 Transformer 赢了

| | RNN/LSTM | Transformer |
| :--- | :--- | :--- |
| 计算方式 | 串行（t 必须等 t-1） | 并行（所有位置同时算） |
| 长距离依赖 | 梯度消失，实际几十到几百步 | 注意力直接连接任意距离 |
| 训练速度 | 慢 | 快（充分利用 GPU 矩阵乘法） |
| 可扩展性 | 层深了训练不稳 | 残差连接，轻松堆几十到上百层 |
| 核心机制 | 门控记忆 | **注意力 + 残差 + LayerNorm** |

---

## 全文总结：两篇联动

```
上篇《神经网络演进之路》         下篇《Transformer 与 LLM 基石》
    MLP                             词向量 Embedding
     ↓                                 ↓
    CNN                             注意力机制 (Q/K/V)
     ↓                                 ↓
    RNN                   Transformer 架构
     ↓                    ├ 多头自注意力
    LSTM                  ├ 层归一化 (LayerNorm)
     ↓                    └ 前馈网络 (MLP)
  (痛点: 串行、记不住)          ↓
                         从 Transformer 到 LLM
                         (GPT / 预训练 / SFT / RLHF)

从 MNIST 手写数字，到大语言模型——六十年神经网络演进，殊途同归。