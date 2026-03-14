#!/usr/bin/env python3
"""
自定义关键词论文搜索脚本
用于 paper-finder skill，根据用户提供的关键词搜索 arXiv 和 Semantic Scholar
"""

import xml.etree.ElementTree as ET
import json
import re
import os
import sys
import time
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Set, Optional, Tuple
from pathlib import Path
import urllib.request
import urllib.parse

logger = logging.getLogger(__name__)

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    logger.warning("requests library not found, using urllib for Semantic Scholar API")

# ---------------------------------------------------------------------------
# API 配置
# ---------------------------------------------------------------------------
ARXIV_NS = {
    'atom': 'http://www.w3.org/2005/Atom',
    'arxiv': 'http://arxiv.org/schemas/atom'
}

SEMANTIC_SCHOLAR_API_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
SEMANTIC_SCHOLAR_FIELDS = "title,abstract,publicationDate,citationCount,influentialCitationCount,url,authors,externalIds"

# ---------------------------------------------------------------------------
# 评分常量
# ---------------------------------------------------------------------------

# 各维度原始评分的满分值（归一化基准）
SCORE_MAX = 3.0

# 相关性评分：关键词在标题 / 摘要中匹配的加分
RELEVANCE_TITLE_KEYWORD_BOOST = 0.8
RELEVANCE_SUMMARY_KEYWORD_BOOST = 0.4

# 新近性阈值（天） -> 对应评分
RECENCY_THRESHOLDS = [
    (365, 3.0),      # 1年内
    (730, 2.5),      # 2年内
    (1095, 2.0),     # 3年内
    (1825, 1.5),     # 5年内
]
RECENCY_DEFAULT = 1.0  # 5年以上仍给基础分

# 热门度：引用数归一化
POPULARITY_CITATION_FULL_SCORE = 100  # 达到此引用数时视为满分

# 综合推荐评分权重（普通论文）
WEIGHTS_NORMAL = {
    'relevance': 0.40,
    'recency': 0.20,
    'popularity': 0.30,
    'quality': 0.10,
}

# 综合推荐评分权重（经典论文：发表5年以上且引用数>100）
WEIGHTS_CLASSIC = {
    'relevance': 0.35,
    'recency': 0.05,
    'popularity': 0.45,
    'quality': 0.15,
}

# Semantic Scholar 速率限制等待时间（秒）
S2_RATE_LIMIT_WAIT = 30
S2_REQUEST_INTERVAL = 2


def search_arxiv_by_keywords(
    keywords: str,
    categories: Optional[List[str]] = None,
    min_year: Optional[int] = None,
    max_results: int = 200,
    max_retries: int = 3
) -> List[Dict]:
    """
    使用 arXiv API 搜索关键词相关的论文

    Args:
        keywords: 搜索关键词
        categories: arXiv 分类列表（可选）
        min_year: 最早年份（可选）
        max_results: 最大结果数
        max_retries: 最大重试次数

    Returns:
        论文列表
    """
    # 构建关键词查询
    # 在标题、摘要中搜索关键词
    keyword_query = f"all:{keywords}"

    # 如果指定了分类，添加分类过滤
    if categories:
        category_query = "+OR+".join([f"cat:{cat}" for cat in categories])
        full_query = f"({keyword_query})+AND+({category_query})"
    else:
        full_query = keyword_query

    # 构建 URL
    url = (
        f"https://export.arxiv.org/api/query?"
        f"search_query={urllib.parse.quote(full_query)}&"
        f"max_results={max_results}&"
        f"sortBy=relevance&"
        f"sortOrder=descending"
    )

    logger.info("[arXiv] Searching papers with keywords: '%s'", keywords)
    if categories:
        logger.info("[arXiv] Categories: %s", ", ".join(categories))
    logger.debug("[arXiv] URL: %s...", url[:120])

    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                xml_content = response.read().decode('utf-8')
                papers = parse_arxiv_xml(xml_content)

                # 如果指定了最早年份，过滤论文
                if min_year:
                    papers = [
                        p for p in papers
                        if p.get('published_date') and p['published_date'].year >= min_year
                    ]
                    logger.info("[arXiv] Filtered to %d papers (min_year=%d)", len(papers), min_year)
                else:
                    logger.info("[arXiv] Found %d papers", len(papers))

                return papers
        except Exception as e:
            logger.warning("[arXiv] Error (attempt %d/%d): %s", attempt + 1, max_retries, e)
            if attempt < max_retries - 1:
                wait_time = (2 ** attempt) * 2
                logger.info("[arXiv] Retrying in %d seconds...", wait_time)
                time.sleep(wait_time)
            else:
                logger.error("[arXiv] Failed after %d attempts", max_retries)
                return []

    return []


def search_semantic_scholar_by_keywords(
    keywords: str,
    min_year: Optional[int] = None,
    top_k: int = 50,
    max_retries: int = 3
) -> List[Dict]:
    """
    使用 Semantic Scholar API 搜索关键词相关的高影响力论文

    Args:
        keywords: 搜索关键词
        min_year: 最早年份（可选）
        top_k: 返回前 K 篇高影响力论文
        max_retries: 最大重试次数

    Returns:
        按引用数排序的论文列表
    """
    # 构建请求参数
    params = {
        "query": keywords,
        "limit": 100,  # 先拉取100篇相关度最高的
        "fields": SEMANTIC_SCHOLAR_FIELDS
    }

    # 如果指定了最早年份，添加年份过滤
    if min_year:
        params["year"] = f"{min_year}-"

    headers = {
        "User-Agent": "PaperFinder/1.0"
    }

    logger.info("[S2] Searching papers with keywords: '%s'", keywords)
    if min_year:
        logger.info("[S2] Min year: %d", min_year)

    for attempt in range(max_retries):
        try:
            if HAS_REQUESTS:
                response = requests.get(
                    SEMANTIC_SCHOLAR_API_URL,
                    params=params,
                    headers=headers,
                    timeout=15
                )
                response.raise_for_status()
                data = response.json()
            else:
                # 使用 urllib
                query_string = urllib.parse.urlencode(params)
                url = f"{SEMANTIC_SCHOLAR_API_URL}?{query_string}"
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=15) as response:
                    data = json.loads(response.read().decode('utf-8'))

            papers = data.get("data", [])
            if not papers:
                logger.info("[S2] No papers found")
                return []

            # 本地二次过滤与排序
            valid_papers = []
            for p in papers:
                # 过滤掉没有标题或摘要的无效条目
                if not p.get("title") or not p.get("abstract"):
                    continue

                # 处理可能的 None 值
                inf_cit = p.get("influentialCitationCount") or 0
                cit = p.get("citationCount") or 0

                p["influentialCitationCount"] = inf_cit
                p["citationCount"] = cit

                # 标记来源
                p["source"] = "semantic_scholar"

                valid_papers.append(p)

            # 按引用数倒序排列
            sorted_papers = sorted(
                valid_papers,
                key=lambda x: x["citationCount"],
                reverse=True
            )

            logger.info("[S2] Found %d valid papers, returning top %d", len(sorted_papers), top_k)
            return sorted_papers[:top_k]

        except Exception as e:
            error_msg = str(e)
            logger.warning("[S2] Error (attempt %d/%d): %s", attempt + 1, max_retries, e)

            # 检查是否是 429 错误（Too Many Requests）
            is_rate_limit = "429" in error_msg or "Too Many Requests" in error_msg

            if attempt < max_retries - 1:
                # 对于 429 错误，使用更长的等待时间
                if is_rate_limit:
                    wait_time = S2_RATE_LIMIT_WAIT
                    logger.warning("[S2] Rate limit hit. Waiting %d seconds...", wait_time)
                else:
                    wait_time = (2 ** attempt) * 2
                    logger.info("[S2] Retrying in %d seconds...", wait_time)
                time.sleep(wait_time)
            else:
                logger.error("[S2] Failed after %d attempts", max_retries)
                return []

    return []


def parse_arxiv_xml(xml_content: str) -> List[Dict]:
    """
    解析 arXiv XML 结果

    Args:
        xml_content: XML 内容

    Returns:
        论文列表，每篇论文包含 ID、标题、作者、摘要等信息
    """
    papers = []

    try:
        root = ET.fromstring(xml_content)

        # 查找所有 entry 元素
        for entry in root.findall('atom:entry', ARXIV_NS):
            paper = {}

            # 提取 ID
            id_elem = entry.find('atom:id', ARXIV_NS)
            if id_elem is not None:
                paper['id'] = id_elem.text
                # 提取 arXiv ID（从 URL 中提取）
                match = re.search(r'arXiv:(\d+\.\d+)', paper['id'])
                if match:
                    paper['arxiv_id'] = match.group(1)
                else:
                    match = re.search(r'/(\d+\.\d+)$', paper['id'])
                    if match:
                        paper['arxiv_id'] = match.group(1)

            # 提取标题
            title_elem = entry.find('atom:title', ARXIV_NS)
            if title_elem is not None:
                paper['title'] = title_elem.text.strip()

            # 提取摘要
            summary_elem = entry.find('atom:summary', ARXIV_NS)
            if summary_elem is not None:
                paper['summary'] = summary_elem.text.strip()

            # 提取作者
            authors = []
            for author in entry.findall('atom:author', ARXIV_NS):
                name_elem = author.find('atom:name', ARXIV_NS)
                if name_elem is not None:
                    authors.append(name_elem.text)
            paper['authors'] = authors

            # 提取发布日期
            published_elem = entry.find('atom:published', ARXIV_NS)
            if published_elem is not None:
                paper['published'] = published_elem.text
                # 解析日期
                try:
                    paper['published_date'] = datetime.fromisoformat(
                        paper['published'].replace('Z', '+00:00')
                    )
                except (ValueError, TypeError):
                    paper['published_date'] = None

            # 提取更新日期
            updated_elem = entry.find('atom:updated', ARXIV_NS)
            if updated_elem is not None:
                paper['updated'] = updated_elem.text

            # 提取分类
            categories = []
            for category in entry.findall('atom:category', ARXIV_NS):
                term = category.get('term')
                if term:
                    categories.append(term)
            paper['categories'] = categories

            # 提取 PDF 链接
            for link in entry.findall('atom:link', ARXIV_NS):
                if link.get('title') == 'pdf':
                    paper['pdf_url'] = link.get('href')
                    break

            # 提取主页面链接
            if 'id' in paper:
                paper['url'] = paper['id']

            # 标记来源
            paper['source'] = 'arxiv'

            papers.append(paper)

    except ET.ParseError as e:
        logger.error("Error parsing XML: %s", e)
        raise

    return papers


def calculate_relevance_score(
    paper: Dict,
    keywords: str
) -> Tuple[float, List[str]]:
    """
    计算论文与搜索关键词的相关性评分

    Args:
        paper: 论文信息
        keywords: 搜索关键词

    Returns:
        (相关性评分, 匹配的关键词列表)
    """
    title = paper.get('title', '').lower()
    summary = paper.get('summary', '').lower() if 'summary' in paper else paper.get('abstract', '').lower()

    # 将关键词分割成单词列表
    keyword_list = [kw.strip().lower() for kw in re.split(r'[,\s]+', keywords) if kw.strip()]

    score = 0
    matched_keywords = []

    for keyword in keyword_list:
        if keyword in title:
            score += RELEVANCE_TITLE_KEYWORD_BOOST
            matched_keywords.append(keyword)
        elif keyword in summary:
            score += RELEVANCE_SUMMARY_KEYWORD_BOOST
            matched_keywords.append(keyword)

    return score, matched_keywords


def calculate_recency_score(published_date: Optional[datetime]) -> float:
    """
    根据发布日期计算新近性评分

    Args:
        published_date: 发布日期

    Returns:
        新近性评分 (0-3)
    """
    if published_date is None:
        return RECENCY_DEFAULT

    now = datetime.now(published_date.tzinfo) if published_date.tzinfo else datetime.now()
    days_diff = (now - published_date).days

    for max_days, score in RECENCY_THRESHOLDS:
        if days_diff <= max_days:
            return score
    return RECENCY_DEFAULT


def calculate_quality_score(summary: str) -> float:
    """
    从摘要推断质量评分

    Args:
        summary: 论文摘要

    Returns:
        质量评分 (0-3)
    """
    score = 0.0
    summary_lower = summary.lower()

    strong_innovation = [
        'state-of-the-art', 'sota', 'breakthrough', 'first',
        'surpass', 'outperform', 'pioneering'
    ]
    weak_innovation = [
        'novel', 'propose', 'introduce', 'new approach',
        'new method', 'innovative'
    ]
    method_indicators = [
        'framework', 'architecture', 'algorithm', 'mechanism',
        'pipeline', 'end-to-end'
    ]
    quantitative_indicators = [
        'outperforms', 'improves by', 'achieves', 'accuracy',
        'f1', 'bleu', 'rouge', 'beats', 'surpasses'
    ]
    experiment_indicators = [
        'experiment', 'evaluation', 'benchmark', 'ablation',
        'baseline', 'comparison'
    ]

    strong_count = sum(1 for ind in strong_innovation if ind in summary_lower)
    if strong_count >= 2:
        score += 1.0
    elif strong_count == 1:
        score += 0.7
    else:
        weak_count = sum(1 for ind in weak_innovation if ind in summary_lower)
        if weak_count > 0:
            score += 0.3

    if any(ind in summary_lower for ind in method_indicators):
        score += 0.5

    if any(ind in summary_lower for ind in quantitative_indicators):
        score += 0.8
    elif any(ind in summary_lower for ind in experiment_indicators):
        score += 0.4

    return min(score, SCORE_MAX)


def is_classic_paper(published_date: Optional[datetime], citation_count: int) -> bool:
    """
    判断是否是经典论文（发表5年以上且引用数>100）

    Args:
        published_date: 发布日期
        citation_count: 引用数

    Returns:
        是否是经典论文
    """
    if published_date is None:
        return False

    now = datetime.now(published_date.tzinfo) if published_date.tzinfo else datetime.now()
    years_diff = (now - published_date).days / 365.25

    return years_diff >= 5 and citation_count >= 100


def calculate_recommendation_score(
    relevance_score: float,
    recency_score: float,
    popularity_score: float,
    quality_score: float,
    is_classic: bool = False
) -> float:
    """
    计算综合推荐评分

    Args:
        relevance_score: 相关性评分 (0-SCORE_MAX)
        recency_score: 新近性评分 (0-SCORE_MAX)
        popularity_score: 热门度评分 (0-SCORE_MAX)
        quality_score: 质量评分 (0-SCORE_MAX)
        is_classic: 是否是经典论文

    Returns:
        综合推荐评分 (0-10)
    """
    scores = {
        'relevance': relevance_score,
        'recency': recency_score,
        'popularity': popularity_score,
        'quality': quality_score,
    }
    # 归一化到 0-10 分
    normalized = {k: (v / SCORE_MAX) * 10 for k, v in scores.items()}

    weights = WEIGHTS_CLASSIC if is_classic else WEIGHTS_NORMAL
    final_score = sum(normalized[k] * weights[k] for k in weights)

    return round(final_score, 2)


def filter_and_score_papers(
    papers: List[Dict],
    keywords: str
) -> List[Dict]:
    """
    筛选和评分论文

    Args:
        papers: 论文列表
        keywords: 搜索关键词

    Returns:
        筛选和评分后的论文列表
    """
    scored_papers = []

    for paper in papers:
        # 计算相关性
        relevance, matched_keywords = calculate_relevance_score(paper, keywords)

        # 如果相关性为0，跳过
        if relevance == 0:
            continue

        # 计算新近性
        if 'published_date' in paper:
            recency = calculate_recency_score(paper.get('published_date'))
            pub_date = paper['published_date']
        else:
            # 对于 Semantic Scholar 的论文，使用 publicationDate
            pub_date_str = paper.get('publicationDate')
            if pub_date_str:
                try:
                    pub_date = datetime.strptime(pub_date_str, '%Y-%m-%d')
                    recency = calculate_recency_score(pub_date)
                except (ValueError, TypeError):
                    recency = RECENCY_DEFAULT
                    pub_date = None
            else:
                recency = RECENCY_DEFAULT
                pub_date = None

        # 计算热门度
        citation_count = paper.get('citationCount', 0)
        if citation_count > 0:
            popularity = min(
                citation_count / (POPULARITY_CITATION_FULL_SCORE / SCORE_MAX),
                SCORE_MAX
            )
        else:
            # 没有引用数据，使用质量评分作为热门度
            summary = paper.get('summary', '') if 'summary' in paper else paper.get('abstract', '')
            popularity = calculate_quality_score(summary) * 0.5

        # 计算质量
        summary = paper.get('summary', '') if 'summary' in paper else paper.get('abstract', '')
        quality = calculate_quality_score(summary)

        # 判断是否是经典论文
        is_classic = is_classic_paper(pub_date, citation_count)

        # 计算综合推荐评分
        recommendation_score = calculate_recommendation_score(
            relevance, recency, popularity, quality, is_classic
        )

        # 添加评分信息
        paper['scores'] = {
            'relevance': round(relevance, 2),
            'recency': round(recency, 2),
            'popularity': round(popularity, 2),
            'quality': round(quality, 2),
            'recommendation': recommendation_score
        }
        paper['matched_keywords'] = matched_keywords
        paper['is_classic'] = is_classic

        scored_papers.append(paper)

    # 按推荐评分排序
    scored_papers.sort(key=lambda x: x['scores']['recommendation'], reverse=True)

    return scored_papers


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='Search papers by custom keywords from arXiv and Semantic Scholar')
    parser.add_argument('--keywords', type=str, required=True,
                        help='Search keywords (required)')
    parser.add_argument('--output', type=str, default='custom_filtered.json',
                        help='Output JSON file path')
    parser.add_argument('--max-results', type=int, default=200,
                        help='Maximum number of results to fetch from arXiv')
    parser.add_argument('--top-n', type=int, default=10,
                        help='Number of top papers to return')
    parser.add_argument('--categories', type=str, default=None,
                        help='Comma-separated list of arXiv categories (optional)')
    parser.add_argument('--min-year', type=int, default=None,
                        help='Minimum publication year (optional)')
    parser.add_argument('--skip-semantic-scholar', action='store_true',
                        help='Skip searching Semantic Scholar')

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%H:%M:%S',
        stream=sys.stderr,
    )

    logger.info("Searching papers with keywords: '%s'", args.keywords)
    if args.categories:
        logger.info("Categories: %s", args.categories)
    if args.min_year:
        logger.info("Min year: %d", args.min_year)

    # 解析分类
    categories = args.categories.split(',') if args.categories else None

    all_papers = []
    arxiv_papers = []
    s2_papers = []

    # ========== 第一步：搜索 arXiv ==========
    logger.info("=" * 70)
    logger.info("Step 1: Searching arXiv")
    logger.info("=" * 70)

    arxiv_papers = search_arxiv_by_keywords(
        keywords=args.keywords,
        categories=categories,
        min_year=args.min_year,
        max_results=args.max_results
    )

    if arxiv_papers:
        logger.info("Found %d papers from arXiv", len(arxiv_papers))
        all_papers.extend(arxiv_papers)
    else:
        logger.warning("No papers found from arXiv")

    # ========== 第二步：搜索 Semantic Scholar ==========
    if not args.skip_semantic_scholar:
        logger.info("=" * 70)
        logger.info("Step 2: Searching Semantic Scholar")
        logger.info("=" * 70)

        time.sleep(S2_REQUEST_INTERVAL)  # 避免请求过快

        s2_papers = search_semantic_scholar_by_keywords(
            keywords=args.keywords,
            min_year=args.min_year,
            top_k=50
        )

        if s2_papers:
            logger.info("Found %d papers from Semantic Scholar", len(s2_papers))
            all_papers.extend(s2_papers)
        else:
            logger.warning("No papers found from Semantic Scholar")
    else:
        logger.info("Skipping Semantic Scholar search (disabled by user)")

    # ========== 第三步：合并结果并排序 ==========
    logger.info("=" * 70)
    logger.info("Step 3: Merging and ranking results")
    logger.info("=" * 70)

    if len(all_papers) == 0:
        logger.warning("No papers found!")
        return 1

    # 筛选和评分
    scored_papers = filter_and_score_papers(all_papers, args.keywords)

    # 去重（基于 arXiv ID 或标题）
    seen_ids = set()
    unique_papers = []
    for p in scored_papers:
        arxiv_id = p.get('arxiv_id') or (p.get('externalIds', {}).get('ArXiv') if p.get('externalIds') else None)
        if arxiv_id:
            if arxiv_id not in seen_ids:
                seen_ids.add(arxiv_id)
                unique_papers.append(p)
        else:
            # 没有 arXiv ID 的，使用标题去重
            title = p.get('title', '')
            if title not in seen_ids:
                seen_ids.add(title)
                unique_papers.append(p)

    logger.info("Total unique papers after deduplication: %d", len(unique_papers))

    # 取前 N 篇
    top_papers = unique_papers[:args.top_n]

    # 准备输出
    output = {
        'search_query': args.keywords,
        'categories': args.categories,
        'min_year': args.min_year,
        'total_arxiv': len(arxiv_papers),
        'total_s2': len(s2_papers),
        'total_unique': len(unique_papers),
        'top_papers': top_papers
    }

    # 保存结果
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2, default=str)

    logger.info("Results saved to: %s", args.output)
    logger.info("Top %d papers:", len(top_papers))
    for i, p in enumerate(top_papers, 1):
        classic_marker = " [CLASSIC]" if p.get('is_classic') else ""
        logger.info("  %d. %s... (Score: %s)%s", i, p.get('title', 'N/A')[:60], p['scores']['recommendation'], classic_marker)

    # 同时输出到 stdout
    print(json.dumps(output, ensure_ascii=False, indent=2, default=str))

    return 0


if __name__ == '__main__':
    sys.exit(main())
