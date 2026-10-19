#!/usr/bin/env python3
"""Count the words in each section of your report website.

Usage:
    python word_count.py Report/index.html            show the counts
    python word_count.py Report/index.html --update   also fill in the word count table in the page

How it works: every <section> that has an id is counted separately.
  data-limit="400"   the word limit for that section
  data-strict        the limit is a hard maximum ("max 400"), not an "approximately"
  data-nocount       leave this section out (references, the word count table itself)
Anything inside an element with class="prompt" is ignored, so the template's
instructions do not count. Delete the prompts as you write.

Headings, captions and table text ARE counted, so this errs on the high side.
Check the current SEC brief for exactly what counts toward the limit.
"""
import re
import sys
from html.parser import HTMLParser

TOTAL_LIMIT = 2500
OVER_TOLERANCE = 0.10     # "approximately" limits may be exceeded by this fraction before we warn

VOID = {"br", "img", "input", "meta", "link", "hr", "source", "area", "base", "col",
        "embed", "param", "track", "wbr"}
SKIP_TAGS = {"script", "style", "video", "audio", "noscript"}


def count_words(text):
    """A word is anything separated by spaces that contains a letter or a digit."""
    return len([t for t in text.split() if any(c.isalnum() for c in t)])


class SectionCounter(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sections = {}
        self.order = []
        self.current = None
        self.stack = []
        self.skipping = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "section" and a.get("id"):
            self.current = a["id"]
            self.order.append(self.current)
            limit = a.get("data-limit")
            self.sections[self.current] = {
                "words": 0,
                "limit": int(limit) if limit and limit.isdigit() else None,
                "strict": "data-strict" in a,
                "counted": "data-nocount" not in a,
            }
        if tag in VOID:
            return
        skip = tag in SKIP_TAGS or "prompt" in (a.get("class") or "").split()
        self.stack.append((tag, skip))
        if skip:
            self.skipping += 1

    def handle_startendtag(self, tag, attrs):
        pass        # <br/> and friends: nothing to count or track

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            open_tag, skip = self.stack.pop()
            if skip:
                self.skipping -= 1
            if open_tag == tag:
                break
        if tag == "section":
            self.current = None

    def handle_data(self, data):
        if self.current and not self.skipping:
            self.sections[self.current]["words"] += count_words(data)


def analyse(html_text):
    """Return (sections_in_order, total_words). Only counted sections add to the total."""
    parser = SectionCounter()
    parser.feed(html_text)
    parser.close()
    sections = [(sid, parser.sections[sid]) for sid in parser.order]
    total = sum(s["words"] for _, s in sections if s["counted"])
    return sections, total


def judge(sections, total):
    """Return a list of (status, message) where status is PASS, WARN or FAIL."""
    results = []
    for sid, s in sections:
        if not s["counted"] or s["limit"] is None:
            continue
        over = s["words"] - s["limit"]
        if over <= 0:
            results.append(("PASS", f"{sid}: {s['words']} of {s['limit']} words"))
        elif s["strict"]:
            results.append(("FAIL", f"{sid}: {s['words']} words, {over} over the hard limit of {s['limit']}"))
        elif over > s["limit"] * OVER_TOLERANCE:
            results.append(("WARN", f"{sid}: {s['words']} words, {over} over the approximate limit of {s['limit']}"))
        else:
            results.append(("PASS", f"{sid}: {s['words']} words (about {s['limit']})"))
    if total > TOTAL_LIMIT:
        results.append(("FAIL", f"total: {total} words, {total - TOTAL_LIMIT} over {TOTAL_LIMIT}"))
    else:
        results.append(("PASS", f"total: {total} of {TOTAL_LIMIT} words"))
    return results


def update_table(html_text, sections, total):
    """Fill <td data-count="section-id"> cells and the data-count="total" cell."""
    def fill(text, key, value):
        pattern = re.compile(r'(<td[^>]*data-count="%s"[^>]*>)(.*?)(</td>)' % re.escape(key), re.S)
        return pattern.sub(lambda m: f"{m.group(1)}{value}{m.group(3)}", text)
    for sid, s in sections:
        if s["counted"]:
            html_text = fill(html_text, sid, s["words"])
    return fill(html_text, "total", total)


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    path = argv[0]
    with open(path, encoding="utf-8") as f:
        html_text = f.read()
    sections, total = analyse(html_text)
    if not sections:
        print('No <section id="..."> found. Is this the right file?')
        return 2
    print(f"{'Section':<24}{'Words':>7}{'Limit':>8}")
    for sid, s in sections:
        if s["counted"]:
            limit = s["limit"] if s["limit"] is not None else ""
            print(f"{sid:<24}{s['words']:>7}{limit:>8}")
    print(f"{'TOTAL':<24}{total:>7}{TOTAL_LIMIT:>8}")
    print()
    results = judge(sections, total)
    for status, message in results:
        print(f"[{status}] {message}")
    if "--update" in argv:
        with open(path, "w", encoding="utf-8") as f:
            f.write(update_table(html_text, sections, total))
        print("\nWord count table in the page has been updated.")
    return 1 if any(status == "FAIL" for status, _ in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
