#!/usr/bin/env python3
"""每天抓取全部热点（综合/社会/生活/健康/美食/天气/节日民俗/娱乐），生成 Markdown 简报。

数据源：Google News 公开 RSS（头条源 + 分类搜索源，合规公开源，不爬违规站点）。
只用 Python 标准库，无需安装任何依赖。
"""
import html
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# 栏目 -> 搜索词；None 表示用 Google News 头条源（综合热榜）
# 想加栏目/改方向，直接在这里增删即可
CATEGORIES = {
    "社会": "社会新闻",
    "生活": "生活常识",
    "健康": "健康养生",
    "美食": "美食",
    "天气": "天气",
    "节日民俗": "民俗 节气 传统节日",
    "娱乐": "娱乐明星",
}

MAX_PER_CATEGORY = 8
MAX_TRENDS = 10  # 潮流热榜条数  # 每个栏目最多收录条数
REQUEST_INTERVAL = 3  # 请求间隔（秒），避免触发公开源限流


def rss_url(query):
    if query is None:  # 头条源
        return "https://news.google.com/rss?hl=zh-CN&gl=CN&ceid=CN:zh-Hans"
    q = urllib.parse.quote(query)
    return f"https://news.google.com/rss/search?q={q}&hl=zh-CN&gl=CN&ceid=CN:zh-Hans"


def fetch_items(category, query):
    """抓取一个栏目的 RSS，返回 [(标题, 链接, 来源)]。失败返回空列表。"""
    req = urllib.request.Request(
        rss_url(query),
        headers={"User-Agent": "Mozilla/5.0 (compatible; hotspot-brief/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
    except Exception as e:  # 网络失败/限流不让整个任务挂掉
        print(f"[warn] 栏目「{category}」抓取失败: {e}", file=sys.stderr)
        return []
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        print(f"[warn] 栏目「{category}」RSS 解析失败: {e}", file=sys.stderr)
        return []

    items = []
    for item in root.iter("item"):
        title = html.unescape((item.findtext("title") or "").strip())
        link = (item.findtext("link") or "").strip()
        source = html.unescape((item.findtext("source") or "").strip())
        if title and link:
            items.append((title, link, source))
        if len(items) >= max(MAX_PER_CATEGORY, MAX_TRENDS):
            break
    return items


def fetch_trends():
    """Google Trends 全球热搜 RSS（公开源；CN 地区不支持，用 US 看全球潮流）。
    返回 [(话题, 热度)]，失败返回空列表。"""
    url = "https://trends.google.com/trending/rss?geo=US"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; hotspot-brief/1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            root = ET.fromstring(resp.read())
    except Exception as e:
        print(f"[warn] Google Trends 抓取失败: {e}", file=sys.stderr)
        return []
    out = []
    for item in root.iter("item"):
        title = html.unescape((item.findtext("title") or "").strip())
        traffic = ""
        for child in item:
            if child.tag.endswith("approx_traffic"):
                traffic = (child.text or "").strip()
        if title:
            out.append((title, traffic))
        if len(out) >= MAX_TRENDS:
            break
    return out


def clean_title(title: str, source: str) -> str:
    """Google News 标题常带「 - 来源名」后缀，去掉更清爽。"""
    if source and title.endswith(f" - {source}"):
        title = title[: -len(f" - {source}")]
    return re.sub(r"\s+", " ", title).strip()


def main() -> int:
    now = datetime.now(ZoneInfo("Asia/Shanghai"))
    date_str = now.strftime("%Y-%m-%d")

    seen = set()  # 跨栏目去重
    sections = []
    total = 0

    # 置顶：今日潮流热榜（Google News 头条源，当下最热）
    rows = []
    for title, link, source in fetch_items("今日潮流热榜", None)[:MAX_TRENDS]:
        title = clean_title(title, source)
        if title in seen:
            continue
        seen.add(title)
        src = f"（{source}）" if source else ""
        rows.append(f"{len(rows)+1}. [{title}]({link}){src}")
        total += 1
    if rows:
        sections.append("## 🔥 今日潮流热榜\n\n" + "\n".join(rows))
    print(f"今日潮流热榜: {len(rows)} 条")

    # 全球潮流热搜（Google Trends）
    time.sleep(REQUEST_INTERVAL)
    trends = fetch_trends()
    if trends:
        rows = [f"{i+1}. {t}" + (f"（搜索量 {v}）" if v else "") for i, (t, v) in enumerate(trends)]
        sections.append("## 🌍 全球潮流热搜（Google Trends）\n\n" + "\n".join(rows))
        total += len(rows)
    print(f"全球潮流热搜: {len(trends)} 条")

    for category, query in CATEGORIES.items():
        time.sleep(REQUEST_INTERVAL)
        rows = []
        for title, link, source in fetch_items(category, query)[:MAX_PER_CATEGORY]:
            title = clean_title(title, source)
            if title in seen:
                continue
            seen.add(title)
            src = f"（{source}）" if source else ""
            rows.append(f"- [{title}]({link}){src}")
            total += 1
        if rows:
            sections.append(f"## {category}\n\n" + "\n".join(rows))
        print(f"{category}: {len(rows)} 条")

    body = "\n\n".join(sections) if sections else "今日公开源暂无抓取结果（可能是网络波动，明天会自动重试）。"

    brief = (
        f"# 每日全部热点简报 · {date_str}\n\n"
        f"> 北京时间 {now.strftime('%Y-%m-%d %H:%M')} 自动生成，共收录 {total} 条，"
        f"栏目：今日潮流热榜、全球潮流热搜、{'、'.join(CATEGORIES)}。\n"
        f"> 数据源：Google News 公开 RSS，仅供选题参考，写稿前请核实事实。\n\n"
        f"{body}\n"
    )

    out_dir = Path(__file__).parent / "briefs"
    out_dir.mkdir(exist_ok=True)
    (out_dir / f"{date_str}.md").write_text(brief, encoding="utf-8")
    (out_dir / "latest.md").write_text(brief, encoding="utf-8")
    print(f"简报已生成: briefs/{date_str}.md，共 {total} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
