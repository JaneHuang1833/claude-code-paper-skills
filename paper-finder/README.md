# paper-finder skill

根据自定义关键词搜索文献，支持 arXiv、Semantic Scholar 等多个数据库。

## 功能特点

- **自定义关键词搜索**：每次调用时手动输入搜索关键词
- **多数据库支持**：同时搜索 arXiv 和 Semantic Scholar
- **无时间限制**：不限制搜索时间范围，但优先推荐时间近和质量高的论文
- **经典文献优先**：对于高引用的经典文献（发表5年以上且引用数>100），即使发表时间较早也包含
- **智能评分**：综合相关性、新近性、热门度、质量四个维度进行评分
- **自动生成笔记**：生成格式化的推荐笔记，与 start-my-day 保持一致
- **前三篇深度分析**：自动提取图片并生成详细报告

## 使用方法

### 基本用法

```bash
# 基本搜索（返回10篇）
/paper-finder "canonical correlation analysis"

# 指定返回数量
/paper-finder "volatility modeling" --top-n 15

# 指定 arXiv 分类
/paper-finder "machine learning" --categories "cs.LG,stat.ML"

# 指定最早年份
/paper-finder "deep learning" --min-year 2020

# 组合使用
/paper-finder "sentiment analysis" --top-n 20 --categories "cs.CL" --min-year 2018
```

### 参数说明

- `keywords`: 搜索关键词（必需）
- `--top-n`: 返回论文数量（默认10）
- `--categories`: arXiv分类，逗号分隔（可选）
- `--min-year`: 最早年份（可选）

## 与其他 skills 的区别

### paper-finder (本skill)
- **目的**：根据用户自定义关键词搜索文献
- **搜索范围**：无时间限制，优先时间近和质量高的论文
- **触发方式**：用户手动调用，提供关键词
- **适用场景**：
  - 研究特定主题时需要文献综述
  - 寻找某个方法的相关论文
  - 探索新的研究方向

### start-my-day
- **目的**：每日推荐最新论文
- **搜索范围**：最近30天 + 过去一年热门论文
- **触发方式**：用户每天手动触发，无需提供关键词
- **适用场景**：每日例行文献阅读

### paper-search
- **目的**：在已整理的笔记中搜索
- **搜索范围**：本地 vault 中的论文笔记
- **适用场景**：查找已读过的论文

## 评分机制

### 综合推荐评分

```yaml
推荐评分 =
  相关性评分: 40%
  新近性评分: 20%
  热门度评分: 30%
  质量评分: 10%
```

### 特殊处理

- **经典论文**（发表5年以上且引用数>100）：
  ```yaml
  推荐评分 =
    相关性评分: 35%
    新近性评分: 5%
    热门度评分: 45%
    质量评分: 15%
  ```

### 评分细则

1. **相关性评分** (40%)
   - 标题关键词匹配：每个+0.8分
   - 摘要关键词匹配：每个+0.4分

2. **新近性评分** (20%)
   - 1年内：+3分
   - 2年内：+2.5分
   - 3年内：+2分
   - 5年内：+1.5分
   - 5年以上：+1分（基础分）

3. **热门度评分** (30%)
   - 基于引用数归一化（100引用为满分）
   - 如果没有引用数据，使用质量评分的50%

4. **质量评分** (10%)
   - 从摘要推断：显著创新、明确方法、量化结果等

## 输出格式

生成的推荐笔记保存在 `D:\obsidian\hope\1_Voice/YYYY-MM-DD论文搜索-[关键词].md`，包含：

1. **搜索概览**：总结搜索结果的整体情况
2. **论文列表**：按评分从高到低排列
3. **前三篇特殊处理**：
   - 自动提取第一张图片并插入
   - 自动生成详细分析报告
   - 使用 wikilink 格式关联

## 依赖项

- Python 3.x
- PyYAML（可选）
- requests（可选，用于 Semantic Scholar API）
- 网络连接（访问 arXiv API 和 Semantic Scholar API）
- `extract-paper-images` skill（用于提取论文图片）
- `paper-analyze` skill（用于生成详细报告）

## 示例

### 搜索 CCA 相关论文

```bash
/paper-finder "canonical correlation analysis, CCA" --top-n 10
```

生成的笔记文件：`D:\obsidian\hope\1_Voice/2026-03-08论文搜索-CCA.md`

### 搜索金融波动率相关论文

```bash
/paper-finder "volatility modeling, GARCH" --categories "q-fin.ST,stat.AP" --min-year 2018
```

生成的笔记文件：`D:\obsidian\hope\1_Voice/2026-03-08论文搜索-volatility.md`

## 技术实现

### 搜索流程

1. **arXiv 搜索**：使用关键词搜索 arXiv API，获取最多200篇相关论文
2. **Semantic Scholar 搜索**：搜索高影响力论文，补充经典文献
3. **合并去重**：合并两个来源的结果，基于 arXiv ID 或标题去重
4. **筛选评分**：计算综合推荐评分，按评分排序
5. **生成笔记**：创建推荐笔记，前三篇自动生成详细报告

### 脚本说明

- `search_custom.py`：核心搜索脚本，负责搜索、解析、筛选和评分
- `scan_existing_notes.py`：扫描现有笔记，构建关键词索引
- `link_keywords.py`：自动链接关键词到现有笔记
- `common_words.py`：通用词过滤列表

## 注意事项

1. **API 限制**：Semantic Scholar API 有速率限制，如果遇到 429 错误会自动等待
2. **网络连接**：需要稳定的网络连接访问 arXiv 和 Semantic Scholar
3. **时间范围**：虽然没有时间限制，但可以通过 `--min-year` 参数过滤较早的论文
4. **分类过滤**：可以通过 `--categories` 参数限制搜索范围，提高相关性

## 未来改进

- [ ] 支持更多数据库（Google Scholar、PubMed 等）
- [ ] 支持更复杂的查询语法（布尔运算、短语匹配等）
- [ ] 支持按作者、机构过滤
- [ ] 支持导出为 BibTeX 格式
- [ ] 支持批量搜索多个关键词
