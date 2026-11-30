#!/usr/bin/env python3
"""
Transcritor e Alinhador Palavra-por-Palavra com Pontuação e Maiúsculas (Criadores Studio)

1. Transcreve o áudio enviado (ElevenLabs ou gravação própria) via faster-whisper
   com word_timestamps=True em português.
2. Quando --roteiro é fornecido, alinha os tokens originais do roteiro (preservando
   exatamente maiúsculas, nomes próprios e pontuações: ',', '.', '?', '...') aos
   timestamps reais do áudio.
3. Gera palavras.json pronto para engine/render_guache_short.py e legendas.srt.
"""

import argparse
import difflib
import json
import re
import subprocess
import unicodedata
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel


def load_audio_16k(audio_path: str) -> np.ndarray:
    proc = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", audio_path,
            "-ar", "16000", "-ac", "1", "-f", "f32le", "-",
        ],
        check=True,
        stdout=subprocess.PIPE,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32)


def norm(token: str) -> str:
    t = unicodedata.normalize("NFD", token.lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]", "", t)


def align_with_script(asr_words: list, script_text: str) -> list:
    script_tokens = [tok for tok in re.split(r"\s+", script_text.strip()) if tok]
    s_norm = [norm(t) for t in script_tokens]
    a_norm = [norm(w["text"]) for w in asr_words]

    sm = difflib.SequenceMatcher(None, s_norm, a_norm, autojunk=False)
    ratio = sm.ratio()
    print(f"[Alinhamento] Similaridade com roteiro: {ratio:.1%}", flush=True)

    # Se o áudio for um texto totalmente diferente do roteiro, mantém o ASR pontuado
    if ratio < 0.55:
        print("[Alinhamento] Áudio difere do roteiro; usando transcrição direta do Whisper.", flush=True)
        return asr_words

    aligned = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        s_slice = script_tokens[i1:i2]
        a_slice = asr_words[j1:j2]

        if tag == "equal":
            for tok, aw in zip(s_slice, a_slice):
                aligned.append({"text": tok, "start": aw["start"], "end": aw["end"]})
        elif tag == "replace":
            t0 = a_slice[0]["start"]
            t1 = a_slice[-1]["end"]
            n = len(s_slice)
            span = max(0.08, t1 - t0)
            for k, tok in enumerate(s_slice):
                st = round(t0 + span * (k / n), 3)
                en = round(t0 + span * ((k + 1) / n), 3)
                aligned.append({"text": tok, "start": st, "end": en})
        elif tag == "delete":
            t_ref = aligned[-1]["end"] if aligned else (asr_words[j1]["start"] if j1 < len(asr_words) else 0.0)
            t_next = asr_words[j1]["start"] if j1 < len(asr_words) else t_ref + 0.25
            span = max(0.12, min(0.5, t_next - t_ref))
            n = len(s_slice)
            for k, tok in enumerate(s_slice):
                aligned.append({
                    "text": tok,
                    "start": round(t_ref + span * (k / n), 3),
                    "end": round(t_ref + span * ((k + 1) / n), 3),
                })
        elif tag == "insert":
            for aw in a_slice:
                aligned.append(aw)

    return aligned


def main() -> int:
    parser = argparse.ArgumentParser(description="Transcreve e alinha áudio palavra por palavra com pontuação.")
    parser.add_argument("--audio", required=True)
    parser.add_argument("--saida-json", required=True)
    parser.add_argument("--roteiro", default="", help="Opcional: arquivo roteiro_fala.txt para alinhar pontuação/maiúsculas")
    parser.add_argument("--modelo", default="small", help="Modelo faster-whisper (tiny, base, small)")
    args = parser.parse_args()

    print(f"[1/2] Carregando faster-whisper ({args.modelo}) e transcrevendo...", flush=True)
    audio_np = load_audio_16k(args.audio)
    model = WhisperModel(args.modelo, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio_np,
        language="pt",
        word_timestamps=True,
        vad_filter=True,
        beam_size=5,
    )

    asr_words = []
    full_text_parts = []
    for seg in segments:
        full_text_parts.append(seg.text.strip())
        if seg.words:
            for w in seg.words:
                txt = w.word.strip()
                if txt:
                    asr_words.append({
                        "text": txt,
                        "start": round(float(w.start), 3),
                        "end": round(float(w.end), 3),
                    })

    print(f"[OK] Duração detectada: {info.duration:.2f}s | Palavras ASR: {len(asr_words)}", flush=True)
    print("Transcrição:", " ".join(full_text_parts), flush=True)

    final_words = asr_words
    if args.roteiro and Path(args.roteiro).exists():
        script_text = Path(args.roteiro).read_text(encoding="utf-8")
        final_words = align_with_script(asr_words, script_text)

    out = Path(args.saida_json)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(final_words, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[2/2] Salvo em: {out} ({len(final_words)} palavras)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
