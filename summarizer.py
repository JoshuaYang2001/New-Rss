"""AI Summarizer - 用 Claude 生成日报摘要"""

import os
import anthropic
import logging

logger = logging.getLogger(__name__)


def build_prompt(articles_by_category):
    """构建发给 Claude 的 prompt"""
    sections = []
    for category, articles in articles_by_category.items():
        lines = [f"## {category}"]
        for a in articles:
            lines.append(f"- [{a['title']}]({a['link']})")
            if a["summary"]:
                lines.append(f"  摘要: {a['summary'][:300]}")
        sections.append("\n".join(lines))

    return "\n\n".join(sections)


def summarize(articles_by_category, model="claude-sonnet-4-20250514"):
    """调用 Claude 生成中文日报"""
    content = build_prompt(articles_by_category)
    total = sum(len(v) for v in articles_by_category.values())
    logger.info(f"Summarizing {total} articles with {model}")

    api_key = os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN")
    client = anthropic.Anthropic(api_key=api_key)

    system_prompt = """你是一个专业的 AI 行业资讯编辑。你的任务是将收集到的 RSS 文章整理成一份高质量的中文日报。

要求：
1. 用中文撰写，专业术语可保留英文
2. 按重要性排序，最重要的新闻放最前面
3. 每条新闻用 1-2 句话概括核心内容
4. 在日报开头写一段"今日要点"（3-5 条最重要的事）
5. 按以下分类组织：行业动态、研究突破、产品发布、开源项目、社区热议
6. 去重：相同事件只保留一条
7. 每条保留原文链接
8. 末尾加一段简短的编辑点评（2-3句话总结今天的趋势）"""

    resp = client.messages.create(
        model=model,
        max_tokens=4096,
        system=system_prompt,
        messages=[{
            "role": "user",
            "content": f"以下是今天收集到的 AI 相关文章，请整理成日报：\n\n{content}"
        }],
    )

    return resp.content[0].text
