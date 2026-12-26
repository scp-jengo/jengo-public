#!/usr/bin/env python3
"""
Bouwt Niemand Thuis naar HTML + PDF uit de losse markdown-delen.

Waarom dit script bestaat: de oude niemand-thuis.html/pdf (mei 2026) waren
ad-hoc gebouwd en verouderden 3 maanden zonder dat iemand ze kon regenereren.
Dit script maakt de build reproduceerbaar.

Vereist: pandoc (op PATH) en Google Chrome (headless) voor de PDF.
Draai vanuit deze map:  python build.py

Twee valkuilen die hier bewust worden opgelost:
1. De losse deel-bestanden hebben elk YAML-frontmatter; die moet eruit voor
   het samenvoegen, anders leest pandoc het als document-metadata.
2. De `---` sectiescheidingen in de tekst staan niet altijd met lege regels
   eromheen. Zonder fix leest pandoc "tekst\n---" als een setext-kop (h2) en
   slokt de volgende `##`-kop op -> kapotte kopstructuur en lege inhoudsopgave.
   Daarom worden ze vervangen door `* * *` mét verplichte lege regels.
"""
import os, re, subprocess, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.dirname(HERE)                 # knowledge/niemand-thuis
OUT  = os.path.dirname(BOOK)                 # knowledge/  (waar .html/.pdf komen)

FILES = [
    "00-voorwoord-inleiding.md",
    "deel-1-deugnieten.md",
    "deel-2-presteerder.md",
    "deel-3-wie-wel-thuis-is.md",
    "deel-4-thuiskomen.md",
    "deel-5-de-machine.md",
]

def find_chrome():
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(p):
            return p
    return None

def main():
    parts = []
    for fn in FILES:
        s = open(os.path.join(BOOK, fn), encoding="utf-8").read()
        s = re.sub(r'^﻿?---\n.*?\n---\n', '', s, count=1, flags=re.S)  # strip frontmatter
        if fn.startswith("00"):
            s = re.sub(r'^\s*# Niemand Thuis\s*\n', '', s, count=1)
            s = re.sub(r'^\s*\*Over twee maskers en wat erdoorheen wil\*\s*\n', '', s, count=1)
        parts.append(s.strip())
    body = "\n\n".join(parts)
    body = re.sub(r'(?m)^[ \t]*---[ \t]*$', '\n\n* * *\n\n', body)  # separators -> safe hr
    body = re.sub(r'\n{3,}', '\n\n', body)

    tmp = os.path.join(HERE, "_body.md")
    open(tmp, "w", encoding="utf-8").write(body)

    meta = os.path.join(HERE, "meta.yaml")
    if not os.path.exists(meta):
        open(meta, "w", encoding="utf-8").write(
            '---\ntitle: "Niemand Thuis"\n'
            'subtitle: "Over twee maskers en wat erdoorheen wil"\n'
            'author: "Jengo · 2026"\nlang: nl\n---\n')

    html = os.path.join(OUT, "niemand-thuis.html")
    subprocess.run([
        "pandoc", tmp, "--metadata-file=" + meta,
        "-f", "markdown+smart", "-t", "html5", "--standalone",
        "--toc", "--toc-depth=2",
        "--css=" + os.path.join(HERE, "style.css"),
        "-o", html,
    ], check=True)
    print("HTML  ->", html)

    chrome = find_chrome()
    if chrome:
        pdf = os.path.join(OUT, "niemand-thuis.pdf")
        subprocess.run([
            chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--no-pdf-header-footer", "--print-to-pdf=" + pdf,
            "--virtual-time-budget=30000",
            "file:///" + html.replace("\\", "/"),
        ], check=True)
        print("PDF   ->", pdf)
    else:
        print("Chrome niet gevonden - PDF overgeslagen (HTML is klaar).")

    os.remove(tmp)

if __name__ == "__main__":
    sys.exit(main())
