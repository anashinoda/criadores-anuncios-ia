#!/usr/bin/env python3
"""
Renderizador 3D Determinístico (Playwright + Three.js + FFmpeg)

Captura frames exatos via window.renderFrame(t) em 1080x1920, mistura a narração
com uma cama musical ambiental calma gerada proceduralmente (livre de copyright),
normaliza em -14 LUFS e exporta MP4 Full HD + folha de contato QA 4x4.
"""

import argparse
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from playwright.sync_api import sync_playwright


def generate_calm_ambient_bed(wav_path: Path, duration: float, sr: int = 44100) -> None:
    """Gera cama ambiental minimalista quente (acordes suaves Fmaj7 -> Dm7 -> Am7 -> Cmaj7)."""
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [146.83, 220.00, 261.63, 349.23],  # Dm7
        [164.81, 220.00, 261.63, 392.00],  # Am7
        [130.81, 196.00, 246.94, 329.63],  # Cmaj7
    ]
    total_samples = int(duration * sr)
    chord_len = 6.0
    frames = bytearray()

    for n in range(total_samples):
        t = n / sr
        c_idx = int(t // chord_len) % len(chords)
        local = t % chord_len
        # Envelope suave entre acordes
        env = math.sin(min(1.0, local / 1.2) * math.pi / 2) * math.sin(
            min(1.0, (chord_len - local) / 1.2) * math.pi / 2
        )
        # Fade-in e fade-out globais
        g_env = min(1.0, t / 2.0) * min(1.0, max(0.0, (duration - t) / 2.5))
        s = 0.0
        for f in chords[c_idx]:
            s += math.sin(2.0 * math.pi * f * t) * 0.22
            s += math.sin(2.0 * math.pi * (f * 2.0) * t) * 0.035
        sample = max(-1.0, min(1.0, s * env * g_env * 0.28))
        val = int(sample * 32767)
        frames += struct.pack("<hh", val, val)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(frames)


def main() -> int:
    parser = argparse.ArgumentParser(description="Renderiza cena Three.js 9:16 para MP4 + QA.")
    parser.add_argument("--html", required=True)
    parser.add_argument("--audio", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--qa", required=True)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--render-scale", type=float, default=0.5)
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--duration", type=float, default=47.6)
    args = parser.parse_args()

    html_abs = Path(args.html).resolve()
    out_mp4 = Path(args.out).resolve()
    qa_jpg = Path(args.qa).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    qa_jpg.parent.mkdir(parents=True, exist_ok=True)

    rw = int(round(args.width * args.render_scale))
    rh = int(round(args.height * args.render_scale))
    total_frames = int(round(args.duration * args.fps))

    with tempfile.TemporaryDirectory(prefix="ep_3d_") as tmp:
        tmp_dir = Path(tmp)
        bgm_wav = tmp_dir / "bgm.wav"
        mix_wav = tmp_dir / "audio_mix.wav"
        raw_mp4 = tmp_dir / "video_raw.mp4"

        print(f"[1/4] Gerando cama musical ambiental ({args.duration:.1f}s)...", flush=True)
        generate_calm_ambient_bed(bgm_wav, args.duration)

        print("[2/4] Mixando voz feminina + ambiente em -14 LUFS...", flush=True)
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(Path(args.audio).resolve()),
                "-i", str(bgm_wav),
                "-filter_complex",
                "[0:a]highpass=f=75,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=80,apad=whole_dur="
                + f"{args.duration:.2f}[v];"
                "[1:a]volume=0.14[m];"
                "[v][m]amix=inputs=2:duration=first:dropout_transition=2,loudnorm=I=-14:TP=-1.5:LRA=9[aout]",
                "-map", "[aout]",
                "-ar", "44100", "-ac", "2",
                str(mix_wav),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        print(f"[3/4] Renderizando {total_frames} frames 3D ({rw}x{rh} -> {args.width}x{args.height} @ {args.fps}fps)...", flush=True)
        vf_scale = f"scale={args.width}:{args.height}:flags=lanczos"
        ff = subprocess.Popen(
            [
                "ffmpeg", "-y",
                "-f", "image2pipe",
                "-vcodec", "mjpeg",
                "-r", str(args.fps),
                "-i", "-",
                "-vf", vf_scale,
                "-c:v", "libx264",
                "-preset", "veryfast",
                "-crf", "18",
                "-pix_fmt", "yuv420p",
                str(raw_mp4),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--use-angle=swiftshader",
                    "--enable-unsafe-swiftshader",
                    "--ignore-gpu-blocklist",
                ],
            )
            page = browser.new_page(viewport={"width": rw, "height": rh})
            page.goto(f"file://{html_abs}?render=1&w={rw}&h={rh}", wait_until="load")
            page.wait_for_function("typeof window.renderFrame === 'function'")

            for i in range(total_frames):
                t = i / args.fps
                page.evaluate("t => window.renderFrame(t)", t)
                jpg = page.screenshot(type="jpeg", quality=92)
                ff.stdin.write(jpg)
                if (i + 1) % 150 == 0 or i == total_frames - 1:
                    print(f"      Frame {i + 1}/{total_frames} ({(i + 1) * 100 // total_frames}%)", flush=True)

            browser.close()

        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("FFmpeg falhou ao codificar o vídeo bruto.")

        print("[4/4] Combinando vídeo limpo (sem texto) + áudio mixado e gerando qa_sheet.jpg...")
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(raw_mp4),
                "-i", str(mix_wav),
                "-map", "0:v:0",
                "-map", "1:a:0",
                "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k",
                "-shortest",
                "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(out_mp4),
                "-vf", f"fps=16/{args.duration:.2f},scale=360:-1,tile=4x4:padding=8:color=0x161B24",
                str(qa_jpg),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    print(f"[OK] MP4 final limpo (sem texto): {out_mp4}")
    print(f"[OK] Folha de contato QA: {qa_jpg}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
