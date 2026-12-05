"""Copy the News list from the homepage repo into this README.

Reads _pages/about.md from HongweiRuan/HongweiRuan.github.io, takes the items of
<ul class="news">, converts them to Markdown, and writes them between the
<!-- news:start --> and <!-- news:end --> markers in README.md.

Usage: python sync_news.py [README.md] [max_items]
"""
import re
import sys
import urllib.request
from html.parser import HTMLParser

SOURCE = ("https://raw.githubusercontent.com/HongweiRuan/HongweiRuan.github.io/"
          "main/_pages/about.md")
START, END = "<!-- news:start -->", "<!-- news:end -->"


class NewsParser(HTMLParser):
    """Collects (date, markdown_text) for each <li> inside <ul class="news">."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_news = False
        self.items = []
        self.cur = None       # dict(date=str, parts=list) while inside an <li>
        self.in_date = False
        self.href = None
        self.link_text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "ul" and "news" in classes:
            self.in_news = True
        elif not self.in_news:
            return
        elif tag == "li":
            self.cur = {"date": "", "parts": []}
        elif tag == "span" and "news-date" in classes and self.cur is not None:
            self.in_date = True
        elif tag == "a" and self.cur is not None:
            self.href = a.get("href")
            self.link_text = []

    def handle_endtag(self, tag):
        if not self.in_news:
            return
        if tag == "ul":
            self.in_news = False
        elif tag == "li" and self.cur is not None:
            text = re.sub(r"\s+", " ", "".join(self.cur["parts"])).strip()
            self.items.append((self.cur["date"].strip(), text))
            self.cur = None
        elif tag == "span" and self.in_date:
            self.in_date = False
        elif tag == "a" and self.href is not None and self.cur is not None:
            label = "".join(self.link_text).strip()
            self.cur["parts"].append(f"[{label}]({self.href})")
            self.href = None

    def handle_data(self, data):
        if self.cur is None:
            return
        if self.in_date:
            self.cur["date"] += data
        elif self.href is not None:
            self.link_text.append(data)
        else:
            self.cur["parts"].append(data)


def main():
    readme = sys.argv[1] if len(sys.argv) > 1 else "README.md"
    max_items = int(sys.argv[2]) if len(sys.argv) > 2 else 5

    req = urllib.request.Request(SOURCE, headers={"User-Agent": "profile-news-sync"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        source = resp.read().decode("utf-8")

    parser = NewsParser()
    parser.feed(source)
    if not parser.items:
        raise SystemExit("No news items found; the homepage layout may have changed.")

    lines = [f"- `{date}` {text}" for date, text in parser.items[:max_items]]
    block = START + "\n" + "\n".join(lines) + "\n" + END

    with open(readme, encoding="utf-8") as f:
        content = f.read()
    if START not in content or END not in content:
        raise SystemExit(f"Markers {START} / {END} not found in {readme}.")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    updated = pattern.sub(lambda _: block, content)

    if updated != content:
        with open(readme, "w", encoding="utf-8") as f:
            f.write(updated)
        print(f"Updated {readme} with {len(lines)} news items.")
    else:
        print("News already up to date.")


if __name__ == "__main__":
    main()
