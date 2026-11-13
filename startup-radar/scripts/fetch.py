#!/usr/bin/env python3
"""Bir web sayfasını düz metne çevirir (ücretsiz, yalnızca standart kütüphane).

Kullanım: python scripts/fetch.py <url> [--max 15000]
"""
import argparse
import sys
import urllib.request
from html.parser import HTMLParser

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


class _Metin(HTMLParser):
    ATLA = {"script", "style", "noscript", "svg", "nav", "footer", "header", "form"}
    BLOK = {"p", "div", "li", "br", "h1", "h2", "h3", "h4", "tr", "section", "article"}

    def __init__(self):
        super().__init__()
        self.parcalar, self.derinlik, self.baslik, self._t = [], 0, "", False

    def handle_starttag(self, tag, attrs):
        if tag in self.ATLA:
            self.derinlik += 1
        if tag == "title":
            self._t = True
        if tag in self.BLOK:
            self.parcalar.append("\n")

    def handle_endtag(self, tag):
        if tag in self.ATLA and self.derinlik:
            self.derinlik -= 1
        if tag == "title":
            self._t = False

    def handle_data(self, data):
        if self._t:
            self.baslik += data
        elif not self.derinlik and data.strip():
            self.parcalar.append(data.strip() + " ")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("url")
    p.add_argument("--max", type=int, default=15000)
    a = p.parse_args()
    req = urllib.request.Request(a.url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) StartupRadar/1.0",
        "Accept-Language": "en,tr;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            ham = r.read(3_000_000)
            cs = r.headers.get_content_charset() or "utf-8"
    except Exception as e:
        print(f"HATA: {e}")
        sys.exit(1)
    m = _Metin()
    m.feed(ham.decode(cs, errors="replace"))
    metin = "".join(m.parcalar)
    satirlar = [s.strip() for s in metin.splitlines() if len(s.strip()) > 2]
    print(f"BAŞLIK: {m.baslik.strip()}\nURL: {a.url}\n")
    print("\n".join(satirlar)[: a.max])


if __name__ == "__main__":
    main()
