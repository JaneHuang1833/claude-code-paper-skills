#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成三个版本的论文笔记
"""

import sys
import os
import argparse
import json
from datetime import datetime
from pathlib import Path


def generate_logic_version(paper_info):
    """生成逻辑结构版 (梳理.md)"""
    return f"""# {paper_info['title']}

## 1. 研究动机 (What do the writers want to know) ==Motivation==

作者的核心目标是...

* **核心问题**: [描述研究要解决的核心问题]
* **现有方法的局限**: [描述现有方法存在的问题]
* **研究动机**: [为什么要做这项研究]

## 2. 核心工作 (What did they do) ==Approach/Method==

作者完成了以下工作:

* **提出的方法**: [详细描述提出的方法]
* **技术创新点**: [列出关键创新]
* **实现细节**: [描述具体实现]

## 3. 为什么这样做 (Why was it done that way) ==Context within the field==

* **对比其他方法**: [为什么不用其他方法]
* **技术选择理由**: [为什么选择这种技术路线]
* **理论基础**: [方法的理论依据]

## 4. 实验结果 (What is the result) ==Figures and Data Tables==

文献通过多张表格和图展示了方法的优越性:

* **表1**: [结果描述]
    * 例如: [具体数据]
* **图1**: [结果描述]
    * ![图片描述](images/xxx.pdf)

## 5. 结果解读 (How did they interpret the result) ==Interpretation/Discussion==

* **核心发现**: [作者的主要发现]
* **理论解释**: [为什么会有这样的结果]
* **实践意义**: [结果的实际意义]

## 6. 后续研究方向 (What should be done next) ==Future work/Suggestions==

* **作者建议**:
    * [作者提出的未来工作1]
    * [作者提出的未来工作2]
* **个人思考**:
    * [基于分析的延伸思考1]
    * [基于分析的延伸思考2]
"""


def generate_easy_version(paper_info):
    """生成通俗易懂版 (通俗易懂.md)"""
    return f"""# {paper_info['title']} - 通俗易懂版

## 这篇论文在研究什么问题?

想象一下...[用生活化例子引入]

比如说，[具体的日常场景类比]

这篇论文要解决的就是这样一个问题: [用简单语言描述]

## 为什么这个问题重要?

[解释研究意义，避免专业术语]

在实际生活中，这意味着...[实际影响]

## 他们是怎么解决的?

### 核心思路

作者的想法很巧妙: [用类比解释]

就像...[生活化类比，如做饭、开车、玩游戏等]

### 具体怎么做

让我们一步步来看:

**第一步**: [通俗描述]
- 简单来说就是...[解释]

**第二步**: [通俗描述]
- 这一步的作用是...[解释]

**第三步**: [通俗描述]
- 最后...[解释]

### 为什么这样做有效?

[用简单逻辑解释方法的有效性]

## 效果怎么样?

实验结果很不错! [用百分比、对比等直观方式]

- 在XX任务上，提升了XX%
- 比之前的方法快了XX倍
- 准确率达到了XX%

用一个形象的比喻: [类比说明效果]

## 有什么局限?

当然，这个方法也不是完美的:

1. [局限1 - 用简单语言]
2. [局限2 - 用简单语言]
3. [局限3 - 用简单语言]

## 对我们有什么启发?

这项研究告诉我们:
- [启发1]
- [启发2]
- [启发3]

在未来，这个方法可能会...[应用前景]
"""


def generate_structure_version(paper_info):
    """生成结构梳理版 (梳理(结构).md)"""
    return f"""# {paper_info['title']} - 结构梳理

## Abstract (摘要)

### 英文原文
[摘要原文]

### 中文翻译
[流畅的中文翻译]

### 核心要点
- **研究问题**: [一句话]
- **方法**: [一句话]
- **结果**: [一句话]
- **意义**: [一句话]

---

## 1. Introduction (引言)

### 1.1 研究背景
[按论文顺序梳理第一部分]

### 1.2 现有方法的问题
[按论文顺序梳理第二部分]

### 1.3 本文贡献
本文的主要贡献包括:
1. [贡献1]
2. [贡献2]
3. [贡献3]

---

## 2. Related Work (相关工作)

### 2.1 [子章节标题]
[按论文顺序梳理]

### 2.2 [子章节标题]
[按论文顺序梳理]

---

## 3. Method (方法)

### 3.1 [子章节标题]
[详细梳理，包含公式]

**关键公式**:
$$
[公式]
$$

**算法流程**:
1. [步骤1]
2. [步骤2]
3. [步骤3]

### 3.2 [子章节标题]
[详细梳理]

![方法架构图](images/xxx.pdf)

---

## 4. Experiments (实验)

### 4.1 Experimental Setup (实验设置)

**数据集**:
- 数据集1: [描述]
- 数据集2: [描述]

**基线方法**:
- 方法1: [描述]
- 方法2: [描述]

**评估指标**:
- 指标1: [描述]
- 指标2: [描述]

### 4.2 Main Results (主要结果)

| 方法 | 指标1 | 指标2 | 指标3 |
|------|-------|-------|-------|
| 基线1 | X.X | X.X | X.X |
| 基线2 | X.X | X.X | X.X |
| 本文 | **X.X** | **X.X** | **X.X** |

**结果分析**:
[详细分析实验结果]

### 4.3 Ablation Study (消融实验)
[消融实验结果和分析]

---

## 5. Discussion (讨论)
[按论文顺序梳理讨论部分]

---

## 6. Conclusion (结论)

本文的主要结论:
1. [结论1]
2. [结论2]
3. [结论3]

**未来工作**:
- [未来方向1]
- [未来方向2]

---

## References (关键参考文献)

[列出论文中引用的关键文献]
"""


def generate_canvas(paper_info):
    """生成Canvas可视化"""
    canvas = {
        "nodes": [
            {
                "id": "node1",
                "type": "text",
                "text": f"## 研究背景\n\n{paper_info['title']}\n\n[现有问题描述]",
                "x": 0,
                "y": 0,
                "width": 280,
                "height": 180,
                "color": "1"
            },
            {
                "id": "node2",
                "type": "text",
                "text": "## 核心问题\n\n[要解决的问题]",
                "x": 320,
                "y": 0,
                "width": 280,
                "height": 180,
                "color": "2"
            },
            {
                "id": "node3",
                "type": "text",
                "text": "## 提出方法\n\n[方法概述]\n\n**核心思想**: [一句话]",
                "x": 640,
                "y": 0,
                "width": 280,
                "height": 180,
                "color": "3"
            },
            {
                "id": "node4",
                "type": "text",
                "text": "## 实验验证\n\n**数据集**: [列表]\n**结果**: [关键数据]",
                "x": 960,
                "y": 0,
                "width": 280,
                "height": 180,
                "color": "4"
            },
            {
                "id": "node5",
                "type": "text",
                "text": "## 主要贡献\n\n1. [贡献1]\n2. [贡献2]\n3. [贡献3]",
                "x": 1280,
                "y": 0,
                "width": 280,
                "height": 180,
                "color": "5"
            },
            {
                "id": "node6",
                "type": "text",
                "text": "## 未来方向\n\n- [方向1]\n- [方向2]",
                "x": 640,
                "y": 220,
                "width": 280,
                "height": 150,
                "color": "6"
            }
        ],
        "edges": [
            {
                "id": "edge1",
                "fromNode": "node1",
                "fromSide": "right",
                "toNode": "node2",
                "toSide": "left",
                "label": "引出"
            },
            {
                "id": "edge2",
                "fromNode": "node2",
                "fromSide": "right",
                "toNode": "node3",
                "toSide": "left",
                "label": "提出"
            },
            {
                "id": "edge3",
                "fromNode": "node3",
                "fromSide": "right",
                "toNode": "node4",
                "toSide": "left",
                "label": "验证"
            },
            {
                "id": "edge4",
                "fromNode": "node4",
                "fromSide": "right",
                "toNode": "node5",
                "toSide": "left",
                "label": "得出"
            },
            {
                "id": "edge5",
                "fromNode": "node3",
                "fromSide": "bottom",
                "toNode": "node6",
                "toSide": "top",
                "label": "启发"
            }
        ]
    }
    return json.dumps(canvas, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(description='生成三个版本的论文笔记')
    parser.add_argument('--title', type=str, required=True, help='论文标题')
    parser.add_argument('--topic', type=str, required=True, help='主题文件夹')
    parser.add_argument('--code', type=str, required=True, help='论文编号 (如 AA1)')
    parser.add_argument('--output-dir', type=str, required=True, help='输出目录')
    args = parser.parse_args()

    paper_info = {
        'title': args.title,
        'topic': args.topic,
        'code': args.code
    }

    # 创建输出目录
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / 'images').mkdir(exist_ok=True)

    # 生成三个版本
    logic_content = generate_logic_version(paper_info)
    easy_content = generate_easy_version(paper_info)
    structure_content = generate_structure_version(paper_info)
    canvas_content = generate_canvas(paper_info)

    # 保存文件
    (output_dir / '梳理.md').write_text(logic_content, encoding='utf-8')
    (output_dir / '通俗易懂.md').write_text(easy_content, encoding='utf-8')
    (output_dir / '梳理(结构).md').write_text(structure_content, encoding='utf-8')
    (output_dir / '可视化.canvas').write_text(canvas_content, encoding='utf-8')

    print(f"✅ 已生成三个版本的笔记:")
    print(f"   - {output_dir / '梳理.md'}")
    print(f"   - {output_dir / '通俗易懂.md'}")
    print(f"   - {output_dir / '梳理(结构).md'}")
    print(f"   - {output_dir / '可视化.canvas'}")


if __name__ == '__main__':
    main()
