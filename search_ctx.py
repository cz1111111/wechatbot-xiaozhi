import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"}
TRIGGERS = ["查一下", "搜一下", "搜索", "最新", "新闻", "查查", "帮我查"]

def _fetch(url, timeout=12):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "ignore")

def search_context(text):
    if not any(t in text for t in TRIGGERS):
        return ""
    query = text
    for t in ["查一下", "搜一下", "帮我查", "查查"] + ["请", "帮我", "一下"]:
        query = query.replace(t, " ")
    query = re.sub(r"https?://\S+", " ", query).strip() or text
    try:
        from bs4 import BeautifulSoup
        url = "https://www.bing.com/search?cc=CN&setlang=zh-CN&mkt=zh-CN&q=" + urllib.parse.quote(query)
        soup = BeautifulSoup(_fetch(url), "html.parser")
        rows = []
        for li in soup.select("li.b_algo")[:5]:
            a = li.select_one("h2 a")
            if not a:
                continue
            p = li.select_one("p")
            rows.append("- " + a.get_text(" ", strip=True) + "：" + (p.get_text(" ", strip=True) if p else "") + " (" + str(a.get("href", "")) + ")")
        if not rows:
            return ""
        return "请据此回答，注明信息来自搜索：\n" + "\n".join(rows)
    except Exception:
        return ""

def link_context(text):
    urls = re.findall(r"https?://[^\s，。；、）)]+", text)
    if not urls:
        return ""
    parts = []
    for url in urls[:2]:
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(_fetch(url), "html.parser")
            title = soup.title.get_text(" ", strip=True) if soup.title else ""
            paras = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
            body = "\n".join(x for x in paras if len(x) > 20)[:8000]
            if body:
                parts.append("" + title + " " + url + "\n" + body)
        except Exception:
            continue
    if not parts:
        return ""
    return "\n\n".join(parts) + "\n请总结以上链接内容并回答用户问题。"
