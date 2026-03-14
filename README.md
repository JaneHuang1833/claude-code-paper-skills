# Claude Code Paper Research Skills

A comprehensive collection of Claude Code skills for academic paper research, designed to streamline your daily paper reading workflow with arXiv and Semantic Scholar integration.

## 🌟 Features

- **Daily Paper Recommendations**: Automatically discover and curate the latest papers based on your research interests
- **Custom Paper Search**: Search for papers using custom keywords across multiple academic databases
- **Deep Paper Analysis**: Generate three versions of detailed notes (logical, easy-to-understand, and structural) with Canvas visualization
- **Image Extraction**: Extract high-quality figures from papers, prioritizing arXiv source packages
- **Local Paper Search**: Search through your existing paper notes efficiently

## 📦 Skills Overview

### 1. start-my-day
**Description**: 论文阅读工作流启动 - 生成今日论文推荐笔记

Start your research day with curated paper recommendations from the last month and highly cited papers from the past year.

**Features**:
- Searches arXiv and Semantic Scholar for recent papers
- Filters based on your research interests (configured in YAML)
- Generates comprehensive daily recommendation notes
- Automatically extracts images and creates detailed reports for top 3 papers
- Supports custom date parameters

**Usage**:
\`\`\`bash
/start-my-day
/start-my-day 2026-02-27  # Generate for specific date
\`\`\`

### 2. paper-finder
**Description**: 根据自定义关键词搜索文献，支持arXiv、Google Scholar等多个数据库

Search for papers using custom keywords with advanced filtering options.

**Features**:
- Multi-database search (arXiv + Semantic Scholar)
- Comprehensive scoring system (relevance, recency, popularity, quality)
- Support for arXiv category filtering
- Minimum year filtering
- Automatic image extraction and detailed analysis for top 3 results

**Usage**:
\`\`\`bash
/paper-finder "canonical correlation analysis"
/paper-finder "volatility modeling" --top-n 15
/paper-finder "machine learning" --categories "cs.LG,stat.ML"
/paper-finder "deep learning" --min-year 2020
\`\`\`

### 3. paper-analyze
**Description**: 深度分析单篇论文，生成三个版本的详细笔记和Canvas可视化

Perform deep analysis on a single paper, generating three versions of detailed notes and a Canvas visualization.

**Features**:
- Supports arXiv papers, PDF URLs, and local PDF files
- Generates three note versions (logical, easy-to-understand, structural)
- Creates Canvas visualization of research logic flow
- Extracts all paper images from arXiv source packages

**Usage**:
\`\`\`bash
/paper-analyze 2402.12345 --topic "1-CCA方法论基础与扩展" --code "AA1" --title "Canonical correlation analysis"
\`\`\`

### 4. extract-paper-images
**Description**: 从论文中提取图片，优先从arXiv源码包获取真正的论文图

Extract images from papers with priority on arXiv source packages for high-quality figures.

**Usage**:
\`\`\`bash
/extract-paper-images 2510.24701
\`\`\`

### 5. paper-search
**Description**: 在已整理的论文笔记中搜索相关内容

Search through your existing paper notes using keywords, authors, or topics.

## 🚀 Installation

### Prerequisites

- [Claude Code CLI](https://github.com/anthropics/claude-code)
- Python 3.x
- Required Python packages:
  \`\`\`bash
  pip install PyYAML requests PyMuPDF
  \`\`\`

### Setup

1. Clone this repository:
   \`\`\`bash
   git clone https://github.com/JaneHuang1833/claude-code-paper-skills.git
   \`\`\`

2. Copy skills to your Claude Code skills directory:
   \`\`\`bash
   cp -r claude-code-paper-skills/* ~/.claude/skills/
   \`\`\`

3. Configure your research interests (see Configuration section)

## 🔧 Configuration

Create a file at \`$OBSIDIAN_VAULT_PATH/99_System/Config/research_interests.yaml\`:

\`\`\`yaml
research_interests:
  - name: "Statistical Machine Learning"
    keywords:
      - "canonical correlation"
      - "dimensionality reduction"
    categories:
      - "stat.ML"
      - "cs.LG"
    priority: high
\`\`\`

## 📝 License

MIT License - feel free to use and modify for your research needs.

## 🙏 Acknowledgments

- Built for [Claude Code](https://github.com/anthropics/claude-code)
- Integrates with [arXiv API](https://arxiv.org/help/api)
- Uses [Semantic Scholar API](https://www.semanticscholar.org/product/api)
- Designed for [Obsidian](https://obsidian.md) note-taking
