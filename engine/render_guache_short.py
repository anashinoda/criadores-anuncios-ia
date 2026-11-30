#!/usr/bin/env python3
"""
Motor Cinematográfico Guache Acolhedor — Entre Pensamentos (1080x1920 @ 30fps)

Anima ilustrações em guache (1 cena para teste de 5s ou múltiplas cenas para
episódios completos de 1:05+) com:
- Movimento cinematográfico suave de câmera (zoom Ken Burns + pan orgânico)
- Crossfade macio entre cenas (0,55s)
- Partículas quentes de poeira luminosa + vapor delicado opcional
- Legendas dinâmicas palavra por palavra em Montserrat ExtraBold na paleta oficial
  (#26384B Azul Profundo + destaque #C77C61 Terracota + #F7F4EF Off-white)
- Mixagem de voz masculina + cama musical ambiental calma em -14 LUFS
"""

import argparse
import json
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


W, H = 1080, 1920

PAL = {
    "areia": (233, 223, 208),
    "azul": (38, 56, 75),
    "terracota": (199, 124, 97),
    "salvia": (167, 184, 162),
    "offwhite": (247, 244, 239),
    "muted": (118, 128, 138),
}


def generate_calm_ambient_bed(wav_path: Path, duration: float, sr: int = 44100) -> None:
    chords = [
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [146.83, 220.00, 261.63, 349.23],  # Dm7
        [164.81, 220.00, 261.63, 392.00],  # Am7
        [130.81, 196.00, 246.94, 329.63],  # Cmaj7
    ]
    total_samples = int(duration * sr)
    chord_len = 5.5
    frames = bytearray()
    for n in range(total_samples):
        t = n / sr
        c_idx = int(t // chord_len) % len(chords)
        local = t % chord_len
        env = math.sin(min(1.0, local / 1.1) * math.pi / 2) * math.sin(
            min(1.0, (chord_len - local) / 1.1) * math.pi / 2
        )
        g_env = min(1.0, t / 1.4) * min(1.0, max(0.0, (duration - t) / 1.8))
        s = 0.0
        for f in chords[c_idx]:
            s += math.sin(2.0 * math.pi * f * t) * 0.22
            s += math.sin(2.0 * math.pi * (f * 2.0) * t) * 0.03
        sample = max(-1.0, min(1.0, s * env * g_env * 0.26))
        val = int(sample * 32767)
        frames += struct.pack("<hh", val, val)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(frames)


def group_words(words: list, max_per_group: int = 4) -> list:
    groups = []
    cur = []
    for i, w in enumerate(words):
        cur.append(i)
        txt = w["text"]
        ends_punct = txt.endswith((".", "?", "!", ",", "…"))
        next_gap = (words[i + 1]["start"] - w["end"]) if i + 1 < len(words) else 9.0
        if len(cur) >= max_per_group or ends_punct or next_gap > 0.30:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def make_particles(count: int = 28) -> list:
    out = []
    for i in range(count):
        def h(n):
            v = math.sin(i * 127.1 + n * 311.7) * 43758.5453
            return v - math.floor(v)
        out.append({
            "x": 90 + h(1) * (W - 180),
            "y": 140 + h(2) * 1180,
            "r": 2.2 + h(3) * 4.5,
            "vy": 12 + h(4) * 20,
            "amp": 12 + h(5) * 24,
            "ph": h(6) * math.pi * 2,
            "alpha": int(45 + h(7) * 90),
        })
    return out


def render_ken_burns(img: Image.Image, prog: float, mode: str = "zoom_in") -> Image.Image:
    """Aplica zoom/pan suave mantendo proporção 1080x1920 nítida."""
    iw, ih = img.size
    if mode == "zoom_in":
        scale = 1.00 + 0.075 * prog
        dx = 0.015 * math.sin(prog * math.pi)
        dy = -0.012 * prog
    elif mode == "zoom_out":
        scale = 1.075 - 0.065 * prog
        dx = -0.012 * math.sin(prog * math.pi)
        dy = 0.010 * prog
    elif mode == "pan_right":
        scale = 1.06
        dx = -0.022 + 0.044 * prog
        dy = -0.008 * prog
    else:
        scale = 1.06
        dx = 0.022 - 0.044 * prog
        dy = 0.008 * prog

    crop_w = iw / scale
    crop_h = ih / scale
    cx = iw * (0.5 + dx)
    cy = ih * (0.5 + dy)
    x0 = max(0.0, min(iw - crop_w, cx - crop_w / 2))
    y0 = max(0.0, min(ih - crop_h, cy - crop_h / 2))
    cropped = img.crop((x0, y0, x0 + crop_w, y0 + crop_h))
    return cropped.resize((W, H), Image.Resampling.BILINEAR)


def draw_atmosphere(frame: Image.Image, t: float, particles: list, steam_xy=None) -> None:
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Partículas quentes flutuando na luz da janela
    for p in particles:
        py = ((p["y"] - t * p["vy"]) % 1220) + 120
        px = p["x"] + math.sin(t * 1.1 + p["ph"]) * p["amp"]
        r = p["r"]
        a = int(p["alpha"] * (0.65 + 0.35 * math.sin(t * 2.1 + p["ph"])))
        d.ellipse((px - r, py - r, px + r, py + r), fill=(247, 244, 239, a))

    # Vapor sutil animado (ex.: sobre a caneca quente)
    if steam_xy:
        sx, sy = steam_xy
        for s_idx in range(3):
            ox = sx + (s_idx - 1) * 18
            pts = []
            for step in range(0, 140, 10):
                px = ox + math.sin(t * 2.4 + step * 0.055 + s_idx * 1.8) * (7 + step * 0.06)
                py = sy - step
                pts.append((px, py))
            for k in range(len(pts) - 1):
                fade = int(68 * (1.0 - k / len(pts)))
                d.line([pts[k], pts[k + 1]], fill=(247, 244, 239, fade), width=5)

    frame.alpha_composite(overlay)


def draw_captions(frame: Image.Image, t: float, words: list, groups: list, font: ImageFont.FreeTypeFont, y_center: int = 1615) -> None:
    active_grp = None
    active_wi = -1
    for grp in groups:
        g_start = words[grp[0]]["start"] - 0.05
        g_end = words[grp[-1]]["end"] + 0.22
        if g_start <= t <= g_end:
            active_grp = grp
            for wi in grp:
                if words[wi]["start"] - 0.03 <= t <= words[wi]["end"] + 0.09:
                    active_wi = wi
            if active_wi == -1:
                active_wi = grp[-1]
            break

    if not active_grp:
        return

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Quebra limpa em até 2 linhas
    gap = 20
    lines = []
    cur = []
    cur_w = 0
    for wi in active_grp:
        txt = words[wi]["text"]
        bbox = d.textbbox((0, 0), txt, font=font)
        tw = bbox[2] - bbox[0]
        if cur and cur_w + gap + tw > 860:
            lines.append((cur, cur_w))
            cur = [(wi, txt, tw)]
            cur_w = tw
        else:
            cur.append((wi, txt, tw))
            cur_w += (gap if len(cur) > 1 else 0) + tw
    if cur:
        lines.append((cur, cur_w))

    line_h = 84
    # Cartão editorial suave em Off-white translúcido (combina com borda Areia e garante contraste sobre qualquer cena)
    box_w = max(lw for _, lw in lines) + 84
    box_h = len(lines) * line_h + 44
    bx0, by0 = W // 2 - box_w // 2, y_center - box_h // 2
    d.rounded_rectangle(
        (bx0, by0, bx0 + box_w, by0 + box_h),
        radius=30,
        fill=(247, 244, 239, 235),
        outline=(199, 124, 97, 85),
        width=3,
    )

    for li, (items, lw) in enumerate(lines):
        ly = y_center - ((len(lines) - 1) * line_h) // 2 + li * line_h
        x = W // 2 - lw // 2
        for wi, txt, tw in items:
            is_act = wi == active_wi
            w_end = words[wi]["end"]
            if is_act:
                pad_x, pad_y = 14, 10
                d.rounded_rectangle(
                    (x - pad_x, ly - 32 - pad_y, x + tw + pad_x, ly + 32 + pad_y),
                    radius=16,
                    fill=(*PAL["terracota"], 255),
                )
                col = (*PAL["offwhite"], 255)
            else:
                col = (*PAL["azul"], 255) if t >= w_end else (*PAL["muted"], 235)
            d.text((x, ly), txt, font=font, fill=col, anchor="lm")
            x += tw + gap

    frame.alpha_composite(overlay)


def main() -> int:
    parser = argparse.ArgumentParser(description="Renderiza vídeo Guache Cinematográfico com legendas palavra por palavra.")
    parser.add_argument("--config", required=True, help="JSON com cenas, palavras, audio e duração")
    parser.add_argument("--out", required=True, help="Caminho do MP4 final")
    parser.add_argument("--qa", required=True, help="Caminho da tira/grade QA .jpg")
    parser.add_argument("--font", default="projetos/entre-pensamentos/vendor/fonts/Montserrat-ExtraBold.ttf")
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    duration = float(cfg["duracao_s"])
    audio_path = Path(cfg["audio"]).resolve()
    words = json.loads(Path(cfg["palavras_json"]).read_text(encoding="utf-8"))
    groups = group_words(words, max_per_group=4)
    particles = make_particles(28)
    font = ImageFont.truetype(args.font, 56)

    # Pré-carregar imagens das cenas
    scenes = []
    for sc in cfg["cenas"]:
        im = Image.open(sc["imagem"]).convert("RGB")
        # Ajustar proporção base para cobrir 1080x1920 com margem p/ zoom
        im = im.resize((1220, 2168), Image.Resampling.LANCZOS)
        scenes.append({
            "img": im,
            "start": float(sc["start"]),
            "end": float(sc["end"]),
            "motion": sc.get("motion", "zoom_in"),
            "steam": sc.get("steam"),
        })

    out_mp4 = Path(args.out).resolve()
    qa_jpg = Path(args.qa).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    qa_jpg.parent.mkdir(parents=True, exist_ok=True)

    total_frames = int(round(duration * args.fps))
    xfade = 0.55

    with tempfile.TemporaryDirectory(prefix="guache_") as tmp:
        tmp_dir = Path(tmp)
        bgm_wav = tmp_dir / "bgm.wav"
        mix_wav = tmp_dir / "audio_mix.wav"
        raw_mp4 = tmp_dir / "video_raw.mp4"

        print(f"[1/4] Gerando cama musical ambiental ({duration:.1f}s)...", flush=True)
        generate_calm_ambient_bed(bgm_wav, duration)

        print("[2/4] Mixando voz masculina + ambiente em -14 LUFS...", flush=True)
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(audio_path),
                "-i", str(bgm_wav),
                "-filter_complex",
                "[0:a]highpass=f=75,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=80,apad=whole_dur="
                + f"{duration:.2f}[v];"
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

        print(f"[3/4] Renderizando {total_frames} frames Guache ({W}x{H} @ {args.fps}fps)...", flush=True)
        ff = subprocess.Popen(
            [
                "ffmpeg", "-y",
                "-f", "rawvideo",
                "-vcodec", "rawvideo",
                "-pix_fmt", "rgb24",
                "-s", f"{W}x{H}",
                "-r", str(args.fps),
                "-i", "-",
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

        for i in range(total_frames):
            t = i / args.fps
            # Encontrar cena ativa
            cur_idx = len(scenes) - 1
            for idx, sc in enumerate(scenes):
                if sc["start"] <= t < sc["end"]:
                    cur_idx = idx
                    break
            sc = scenes[cur_idx]
            local_p = max(0.0, min(1.0, (t - sc["start"]) / max(0.1, sc["end"] - sc["start"])))
            base = render_ken_burns(sc["img"], local_p, sc["motion"])

            # Crossfade suave com a próxima cena se houver
            if cur_idx + 1 < len(scenes) and (sc["end"] - t) < xfade:
                nxt = scenes[cur_idx + 1]
                alpha = 1.0 - max(0.0, (sc["end"] - t) / xfade)
                nxt_im = render_ken_burns(nxt["img"], 0.0, nxt["motion"])
                base = Image.blend(base, nxt_im, alpha)

            rgba = base.convert("RGBA")
            draw_atmosphere(rgba, t, particles, steam_xy=sc.get("steam"))
            draw_captions(rgba, t, words, groups, font, y_center=int(cfg.get("legenda_y", 1645)))

            ff.stdin.write(rgba.convert("RGB").tobytes())
            if (i + 1) % 150 == 0 or i == total_frames - 1:
                print(f"      Frame {i + 1}/{total_frames} ({(i + 1) * 100 // total_frames}%)", flush=True)

        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("FFmpeg falhou ao codificar vídeo.")

        print("[4/4] Finalizando MP4 com áudio e gerando preview QA...", flush=True)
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

        tile = "4x1" if duration <= 12 else "4x4"
        n_frames = 4 if duration <= 12 else 16
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(out_mp4),
                "-vf", f"fps={n_frames}/{duration:.2f},scale=360:-1,tile={tile}:padding=10:color=0x161B24",
                str(qa_jpg),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    print(f"[OK] MP4 final pronto: {out_mp4}")
    print(f"[OK] Preview QA pronto: {qa_jpg}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
