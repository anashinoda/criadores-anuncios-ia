#!/usr/bin/env python3
"""
Sistema 1 — Motor de Montagem de Anúncios com IA (Criadores Studio)

Transforma um vídeo bruto em anúncio pronto para Meta Ads / Reels / Shorts:
- Detecção e corte automático de silêncios mortos (FFmpeg silencedetect)
- Enquadramento limpo para 9:16 (1080x1920) ou 16:9 (1920x1080)
- Ritmo de câmera opcional (zoom sutil 1.0x <-> 1.08x)
- Legendas estilizadas ASS com as cores de marca.json (se --srt for passado)
- Tratamento vocal + trilha opcional com ducking + normalização -14 LUFS
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple


def run(cmd: List[str], capture: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )


def probe_duration(path: str) -> float:
    res = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        capture=True,
    )
    return float(res.stdout.strip() or 0.0)


def detect_speech_segments(
    video_path: str, noise_db: str = "-32dB", min_silence: float = 0.35, pad: float = 0.08
) -> List[Tuple[float, float]]:
    duration = probe_duration(video_path)
    proc = subprocess.run(
        [
            "ffmpeg",
            "-i",
            video_path,
            "-af",
            f"silencedetect=noise={noise_db}:d={min_silence}",
            "-f",
            "null",
            "-",
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    starts = [float(m) for m in re.findall(r"silence_start:\s*([0-9.]+)", proc.stderr)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*([0-9.]+)", proc.stderr)]

    if not starts:
        return [(0.0, duration)]

    silences: List[Tuple[float, float]] = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else duration
        silences.append((s, e))

    segments: List[Tuple[float, float]] = []
    cursor = 0.0
    for s, e in silences:
        seg_end = min(duration, s + pad)
        if seg_end - cursor > 0.15:
            segments.append((max(0.0, cursor - pad), seg_end))
        cursor = max(cursor, e - pad)

    if duration - cursor > 0.15:
        segments.append((max(0.0, cursor), duration))

    return segments or [(0.0, duration)]


def hex_to_ass_color(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return "&H00FFFFFF"
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H00{b}{g}{r}".upper()


def srt_to_ass(srt_path: str, ass_path: str, marca: dict, width: int, height: int) -> None:
    leg = marca.get("legenda", {})
    primary = hex_to_ass_color(leg.get("cor_texto", "#FFFFFF"))
    outline_col = "&H00080B14"
    font_size = int(leg.get("tamanho_px", 58)) if height > width else 46
    margin_v = int(height * (1.0 - float(leg.get("posicao_y_pct", 74)) / 100.0))

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Marca,Montserrat,{font_size},{primary},{primary},{outline_col},&H64000000,1,0,0,0,100,100,0,0,1,4,2,2,70,70,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    raw = Path(srt_path).read_text(encoding="utf-8", errors="ignore").strip()
    blocks = re.split(r"\r?\n\r?\n", raw)
    events: List[str] = []

    def to_ass_time(t: str) -> str:
        t = t.strip().replace(",", ".")
        h, m, s = t.split(":")
        sec, ms = (s.split(".") + ["00"])[:2]
        return f"{int(h)}:{int(m):02d}:{int(sec):02d}.{ms[:2].ljust(2, '0')}"

    for blk in blocks:
        lines = [ln.strip() for ln in blk.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        time_idx = 1 if "-->" in lines[1] else 0
        if "-->" not in lines[time_idx]:
            continue
        t_start, t_end = lines[time_idx].split("-->")
        text = "\\N".join(lines[time_idx + 1 :])
        events.append(
            f"Dialogue: 0,{to_ass_time(t_start)},{to_ass_time(t_end)},Marca,,0,0,0,,{text}"
        )

    Path(ass_path).write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Motor de Montagem de Anúncios com IA")
    parser.add_argument("--entrada", required=True, help="Caminho do vídeo bruto")
    parser.add_argument("--saida", required=True, help="Caminho do MP4 montado")
    parser.add_argument("--formato", choices=["9:16", "16:9"], default="9:16")
    parser.add_argument("--marca", default="marca.json", help="Arquivo marca.json")
    parser.add_argument("--srt", default="", help="Arquivo .srt opcional para legendas")
    parser.add_argument("--trilha", default="", help="Música de fundo opcional (.mp3/.wav)")
    parser.add_argument("--cortar-silencios", action="store_true")
    parser.add_argument("--zoom-dinamico", action="store_true")
    args = parser.parse_args()

    if not shutil.which("ffmpeg"):
        raise SystemExit("Erro: FFmpeg não encontrado no PATH.")

    marca = {}
    if Path(args.marca).exists():
        marca = json.loads(Path(args.marca).read_text(encoding="utf-8"))

    width, height = (1080, 1920) if args.formato == "9:16" else (1920, 1080)
    Path(args.saida).parent.mkdir(parents=True, exist_ok=True)
    dur_orig = probe_duration(args.entrada)

    with tempfile.TemporaryDirectory(prefix="cs_montagem_") as tmp:
        work_video = args.entrada

        # 1. Corte de silêncios
        segments = [(0.0, dur_orig)]
        if args.cortar_silencios:
            segments = detect_speech_segments(args.entrada)
            if len(segments) > 1 or (segments[0][1] - segments[0][0]) < dur_orig - 0.5:
                v_parts = []
                a_parts = []
                concat_inputs = []
                for idx, (s, e) in enumerate(segments):
                    zoom_expr = ""
                    if args.zoom_dinamico and idx % 2 == 1:
                        zoom_expr = f",scale={int(width*1.08)}:{int(height*1.08)}:force_original_aspect_ratio=increase,crop={width}:{height}"
                    else:
                        zoom_expr = f",scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"
                    v_parts.append(
                        f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS{zoom_expr}[v{idx}]"
                    )
                    a_parts.append(
                        f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS[a{idx}]"
                    )
                    concat_inputs.append(f"[v{idx}][a{idx}]")

                fc = (
                    ";".join(v_parts + a_parts)
                    + ";"
                    + "".join(concat_inputs)
                    + f"concat=n={len(segments)}:v=1:a=1[vout][aout]"
                )
                cut_path = os.path.join(tmp, "cortado.mp4")
                run(
                    [
                        "ffmpeg",
                        "-y",
                        "-i",
                        args.entrada,
                        "-filter_complex",
                        fc,
                        "-map",
                        "[vout]",
                        "-map",
                        "[aout]",
                        "-c:v",
                        "libx264",
                        "-preset",
                        "veryfast",
                        "-crf",
                        "20",
                        "-c:a",
                        "aac",
                        "-b:a",
                        "192k",
                        cut_path,
                    ]
                )
                work_video = cut_path

        # 2. Filtros finais de vídeo (enquadramento + legenda) e áudio (-14 LUFS + trilha)
        vf_chain = [
            f"scale={width}:{height}:force_original_aspect_ratio=increase",
            f"crop={width}:{height}",
            "fps=30",
        ]
        if args.srt and Path(args.srt).exists():
            ass_path = os.path.join(tmp, "legendas.ass")
            srt_to_ass(args.srt, ass_path, marca, width, height)
            escaped_ass = ass_path.replace("\\", "/").replace(":", "\\:")
            vf_chain.append(f"ass='{escaped_ass}'")

        vocal_fx = "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=60,loudnorm=I=-14:TP=-1.5:LRA=11"

        cmd = ["ffmpeg", "-y", "-i", work_video]
        if args.trilha and Path(args.trilha).exists():
            cmd += ["-stream_loop", "-1", "-i", args.trilha]
            af = (
                f"[0:a]{vocal_fx}[voc];"
                f"[1:a]volume=0.12[bgm];"
                f"[voc][bgm]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
            )
            cmd += [
                "-filter_complex",
                af,
                "-vf",
                ",".join(vf_chain),
                "-map",
                "0:v",
                "-map",
                "[aout]",
            ]
        else:
            cmd += ["-vf", ",".join(vf_chain), "-af", vocal_fx]

        cmd += [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            args.saida,
        ]
        run(cmd)

    dur_final = probe_duration(args.saida)
    relatorio = {
        "entrada": args.entrada,
        "saida": args.saida,
        "formato": args.formato,
        "resolucao": f"{width}x{height}",
        "duracao_original_s": round(dur_orig, 2),
        "duracao_final_s": round(dur_final, 2),
        "tempo_cortado_s": round(max(0.0, dur_orig - dur_final), 2),
        "segmentos_mantidos": len(segments),
        "loudness_alvo": "-14 LUFS",
    }
    print(json.dumps(relatorio, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
