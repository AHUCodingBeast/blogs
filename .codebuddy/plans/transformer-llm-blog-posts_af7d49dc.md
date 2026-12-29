---
name: transformer-llm-blog-posts
overview: 撰写两篇 AI 学习笔记：上篇《从手写数字识别到 LSTM — 神经网络演进之路》，下篇《从词向量到 Transformer — LLM 的核心基石》。使用 PyTorch 示例代码、matplotlib 绘图、矩阵维度标注，风格对齐现有 VLLM-Notes.md。
todos:
  - id: write-part1
    content: 撰写上篇《从手写数字识别到 LSTM — 神经网络演进之路》，涵盖 6 大章节：手写数字识别问题定义、神经元与激活函数（配 matplotlib 曲线图）、多层网络与反向传播（配 PyTorch MNIST 完整代码）、CNN 卷积核直觉与池化、RNN 传话游戏类比与 BPTT、LSTM 三门机制与梯度消失解法。全文采用递进推导结构，矩阵变换标注维度，每章配小结表格。
    status: completed
  - id: write-part2
    content: 撰写下篇《从词向量到 Transformer — LLM 的核心基石》，涵盖 6 大章节：One-hot 到 Word2Vec 到 Embedding 层（PyTorch 示例）、Seq2Seq 信息瓶颈痛点、Q/K/V 注意力机制详解（数据库查询类比 + 完整维度标注计算例子）、自注意力与多头注意力（PyTorch 实现代码）、Transformer 全景（位置编码/LayerNorm/残差/FFN/Encoder-Decoder）、GPT Decoder-Only 与预训练/微调/RLHF 极简版。
    status: completed
  - id: update-readme
    content: 修改 README.md 第 84 行，将「Transformer 与 LLM 基础」替换为两篇笔记的链接列表
    status: completed
    dependencies:
      - write-part1
      - write-part2
---

## 用户需求

撰写两篇高质量 AI 学习笔记，替代 README.md 第 84 行「Transformer 与 LLM 基础」的占位内容。

## 核心要求

- **拆分两篇**：上篇《从手写数字识别到 LSTM — 神经网络演进之路》(已完成)，下篇《从词向量到 Transformer — LLM 的核心基石》
- **循序渐进**：从手写数字识别这个具体问题出发，逐步引出 MLP / CNN / RNN / LSTM / 注意力 / Transformer / LLM
- **代码示例**：使用 Python 与 PyTorch，矩阵变换标注清楚维度
- **图表配合**：使用 matplotlib 绘制激活函数曲线、卷积效果对比等专业图表
- **写作风格**：对齐 VLLM-Notes.md——类比降低门槛、递进推导、ASCII 流程图、对比表格、一句话总结

## 下篇结构调整（用户已确认）

用户要求：注意力机制先讲，最后集中详细介绍 Transformer。Transformer 部分重点讲：注意力机制、层归一化、MLP（Feed-Forward）。

**新大纲（4 章）：**

1. **词向量入门** — One-hot 的问题、Word2Vec 直觉（国王-男人+女人=女王）、Embedding 层的本质（PyTorch 示例）
2. **注意力机制详解** — Q/K/V（数据库查询类比）、缩放点积注意力、Softmax 的作用（配完整数值计算例子）、自注意力（每个词看所有词）、多头注意力（PyTorch 实现代码）
3. **Transformer 架构详解** — 位置编码（为什么需要+怎么算）、多头自注意力在 Transformer 中的角色、Add & Norm（残差连接+层归一化，LayerNorm vs BatchNorm）、Feed-Forward Network（MLP 的本质+维度变换）、Encoder 和 Decoder 的分工、完整前向传播维度追踪
4. **从 Transformer 到 LLM** — GPT 的 Decoder-Only 设计、预训练 vs 微调、RLHF 极简版

## 目标文件

1. **已完成** `/AI/Neural-Network-Evolution-Notes.md` — 上篇
2. **待写** `/AI/Transformer-LLM-Notes.md` — 下篇
3. **待改** `README.md` 第 84 行 — 添加两篇笔记链接