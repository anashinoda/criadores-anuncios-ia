#!/usr/bin/env python3
"""Verificador de ambiente para o Criadores Studio — Anúncios com IA."""

import shutil
import subprocess
import sys


def check_cmd(name: str, required: bool = True) -> bool:
    found = shutil.which(name) is not None
    status = "OK" if found else ("FALTANDO (obrigatório)" if required else "OPCIONAL")
    print(f"  [{status}] {name}")
    return found


def check_py_module(module: str, required: bool = False) -> bool:
    try:
        __import__(module)
        print(f"  [OK] python:{module}")
        return True
    except ImportError:
        status = "FALTANDO (obrigatório)" if required else "OPCIONAL"
        print(f"  [{status}] python:{module}")
        return False


def main() -> int:
    print("=== Criadores Studio — Anúncios com IA :: Diagnóstico ===\n")
    print(f"Python: {sys.version.split()[0]}")
    ok_ffmpeg = check_cmd("ffmpeg", required=True)
    ok_ffprobe = check_cmd("ffprobe", required=True)
    check_cmd("edge-tts", required=False)
    check_py_module("faster_whisper", required=False)

    print("\nResumo:")
    if ok_ffmpeg and ok_ffprobe:
        print("  Tudo pronto para rodar Montagem com IA e Site -> Vídeo Explicativo!")
        return 0

    print("  Instale o FFmpeg para habilitar o motor de montagem MP4:")
    print("    Linux/Ubuntu: sudo apt-get install -y ffmpeg")
    print("    macOS:        brew install ffmpeg")
    print("    Windows:      winget install Gyan.FFmpeg")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
