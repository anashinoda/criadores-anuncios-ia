#!/usr/bin/env python3
"""
Sistema 3 (Parte 1) — Analisador Automático de Site (Criadores Studio)

Recebe qualquer URL, extrai título, proposta de valor, headlines, tópicos,
CTA e paleta de cores predominante, gerando site_briefing.json pronto para
o gerador de vídeo explicativo 16:9 + 9:16.
"""

import argparse
import json
import re
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tag = ""
        self.skip = False
        self.title = ""
        self.meta_desc = ""
        self.theme_color = ""
        self.h1s = []
        self.h2s = []
        self.buttons = []
        self.paragraphs = []
        self._buf = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("script", "style", "noscript", "svg"):
            self.skip = True
            return
        if tag == "meta":
            name = (d.get("name") or d.get("property") or "").lower()
            content = (d.get("content") or "").strip()
            if name in ("description", "og:description") and not self.meta_desc and content:
                self.meta_desc = content
            if name == "theme-color" and content:
                self.theme_color = content
        if tag in ("title", "h1", "h2", "button", "a", "p"):
            self.tag = tag
            self._buf = []

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg"):
            self.skip = False
            return
        txt = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        if txt:
            if tag == "title" and not self.title:
                self.title = txt
            elif tag == "h1" and len(txt) <= 140:
                self.h1s.append(txt)
            elif tag == "h2" and 4 <= len(txt) <= 120:
                self.h2s.append(txt)
            elif tag == "button" and 2 <= len(txt) <= 48:
                self.buttons.append(txt)
            elif tag == "p" and 25 <= len(txt) <= 220:
                self.paragraphs.append(txt)
        if tag == self.tag:
            self.tag = ""
            self._buf = []

    def handle_data(self, data):
        if not self.skip and self.tag:
            self._buf.append(data)


def extract_accent_colors(html: str, theme_color: str) -> list:
    hexes = re.findall(r"#[0-9a-fA-F]{6}\b", html)
    filtered = [
        c.upper()
        for c in hexes
        if c.upper() not in ("#FFFFFF", "#000000", "#111111", "#222222", "#333333", "#F5F5F5", "#EEEEEE")
    ]
    top = [c for c, _ in Counter(filtered).most_common(4)]
    if theme_color and theme_color.startswith("#") and theme_color.upper() not in top:
        top.insert(0, theme_color.upper())
    return top[:3]


def clean_unique(items: list, limit: int) -> list:
    seen = set()
    out = []
    for it in items:
        k = it.lower()
        if k not in seen:
            seen.add(k)
            out.append(it)
        if len(out) >= limit:
            break
    return out


def analyze_url(url: str) -> dict:
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0.0.0 Safari/537.36"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode("utf-8", errors="ignore")

    parser = SiteParser()
    parser.feed(html)

    parsed = urlparse(url)
    domain = parsed.netloc.replace("www.", "")
    brand_name = (parser.title.split("—")[0].split("|")[0].split("-")[0]).strip() or domain
    headline = (parser.h1s[0] if parser.h1s else parser.title or brand_name).strip()
    subheadline = (parser.meta_desc or (parser.paragraphs[0] if parser.paragraphs else "")).strip()
    pilares = clean_unique(parser.h2s, 3)
    while len(pilares) < 3:
        pilares.append(["Simples de começar", "Rápido na prática", "Feito para escalar"][len(pilares)])
    cta = clean_unique(parser.buttons, 1)[0] if parser.buttons else f"Acesse {domain}"
    colors = extract_accent_colors(html, parser.theme_color)

    cenas = [
        {
            "numero": 1,
            "tipo": "gancho",
            "duracao_s": 6,
            "titulo": "Você ainda faz isso do jeito difícil?",
            "subtitulo": subheadline[:110] if subheadline else f"Conheça uma forma mais rápida com {brand_name}.",
            "narracao": f"Se você perde tempo tentando resolver tudo manualmente, precisa ver o que {brand_name} faz em minutos.",
        },
        {
            "numero": 2,
            "tipo": "marca",
            "duracao_s": 7,
            "titulo": brand_name,
            "subtitulo": headline[:110],
            "narracao": f"Conheça {brand_name}: {headline}.",
        },
        {
            "numero": 3,
            "tipo": "pilares",
            "duracao_s": 10,
            "titulo": "Como funciona na prática",
            "itens": pilares,
            "narracao": f"Tudo em um fluxo direto: {pilares[0]}, {pilares[1]} e {pilares[2]}.",
        },
        {
            "numero": 4,
            "tipo": "destaque",
            "duracao_s": 8,
            "titulo": "Feito para resultado real",
            "subtitulo": (parser.paragraphs[1] if len(parser.paragraphs) > 1 else subheadline)[:120]
            or f"Experimente {brand_name} direto no seu navegador.",
            "narracao": f"Sem complicação técnica e pronto para aplicar hoje mesmo no seu negócio.",
        },
        {
            "numero": 5,
            "tipo": "cta",
            "duracao_s": 6,
            "titulo": cta,
            "subtitulo": domain,
            "narracao": f"Acesse agora {domain} e veja na prática.",
        },
    ]

    return {
        "url": url,
        "dominio": domain,
        "marca": brand_name,
        "headline": headline,
        "descricao": subheadline,
        "pilares": pilares,
        "cta": cta,
        "cores_detectadas": colors,
        "duracao_total_s": sum(c["duracao_s"] for c in cenas),
        "cenas": cenas,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Analisa um site e gera briefing para vídeo explicativo.")
    parser.add_argument("--url", required=True, help="URL do site a analisar")
    parser.add_argument("--saida", required=True, help="Caminho do JSON de saída")
    args = parser.parse_args()

    briefing = analyze_url(args.url)
    out = Path(args.saida)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(briefing, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Briefing salvo em: {out}")
    print(f"     Marca: {briefing['marca']} | Domínio: {briefing['dominio']} | Cenas: {len(briefing['cenas'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
