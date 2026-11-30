#!/usr/bin/env python3
"""
Gerador de Voz Neural PT-BR + Legendas SRT (Criadores Studio)

Usa edge-tts (gratuito) com a voz configurada em marca.json para gerar
locução .mp3 e legendas .srt prontas para usar na Montagem com IA,
Reels Virais e Vídeos Explicativos.
"""

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera narração neural PT-BR (.mp3) e legendas (.srt).")
    parser.add_argument("--texto", required=True, help="Texto direto ou caminho de arquivo .txt")
    parser.add_argument("--saida-mp3", required=True, help="Caminho do arquivo MP3 de saída")
    parser.add_argument("--saida-srt", default="", help="Caminho opcional das legendas .srt")
    parser.add_argument("--marca", default="marca.json", help="Arquivo marca.json")
    parser.add_argument("--voz", default="", help="Ex.: pt-BR-AntonioNeural ou pt-BR-FranciscaNeural")
    parser.add_argument("--velocidade", default="", help="Ex.: +10%, +0%, -5%")
    args = parser.parse_args()

    if not shutil.which("edge-tts"):
        raise SystemExit("Erro: 'edge-tts' não encontrado. Instale com: pip install edge-tts")

    marca = {}
    if Path(args.marca).exists():
        marca = json.loads(Path(args.marca).read_text(encoding="utf-8"))
    voz_cfg = marca.get("voz", {})

    voz = args.voz or voz_cfg.get("voz", "pt-BR-AntonioNeural")
    rate = args.velocidade or voz_cfg.get("velocidade", "+10%")

    txt_path = Path(args.texto)
    conteudo = txt_path.read_text(encoding="utf-8").strip() if txt_path.exists() else args.texto.strip()

    mp3_out = Path(args.saida_mp3)
    mp3_out.parent.mkdir(parents=True, exist_ok=True)
    srt_out = Path(args.saida_srt) if args.saida_srt else mp3_out.with_suffix(".srt")

    cmd = [
        "edge-tts",
        "--voice",
        voz,
        f"--rate={rate}",
        "--text",
        conteudo,
        "--write-media",
        str(mp3_out),
        "--write-subtitles",
        str(srt_out),
    ]
    subprocess.run(cmd, check=True)
    print(f"[OK] Narração gerada: {mp3_out}")
    print(f"[OK] Legendas geradas: {srt_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
