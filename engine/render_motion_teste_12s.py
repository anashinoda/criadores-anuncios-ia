#!/usr/bin/env python3
"""
Take Teste 12s — Motion Graphics Editorial Dinâmico (Entre Pensamentos)

Zero imagem parada! Cortes e animações com spring physics (easeOutBack) a cada 1-2s,
ícones vetoriais vivos, chat mental animado, SFX sutis (pop + whoosh), voz real
ElevenLabs e legendas dinâmicas palavra por palavra com pontuação e maiúsculas.
"""

import json
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30
DUR = 12.1

PAL = {
    "areia": (233, 223, 208),
    "azul": (38, 56, 75),
    "azul_dark": (22, 34, 48),
    "terracota": (199, 124, 97),
    "salvia": (167, 184, 162),
    "offwhite": (247, 244, 239),
    "muted": (140, 152, 164),
}

AUDIO_IN = Path("projetos/entre-pensamentos/ep01-guache-1m05/ElevenLabs_2026-11-30T15_50_44_Fabio Oliveira - Deep Portuguese_pvc_s50_sim75_v4.mp3")
WORDS_IN = Path("projetos/entre-pensamentos/ep01-guache-1m05/palavras_elevenlabs.json")
FONT_BOLD = "projetos/entre-pensamentos/vendor/fonts/Montserrat-ExtraBold.ttf"
OUT_MP4 = Path("projetos/entre-pensamentos/teste-motion-12s/take_dinamico_12s.mp4")
OUT_QA = Path("projetos/entre-pensamentos/teste-motion-12s/qa_8frames.jpg")


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def ease_out_cubic(x: float) -> float:
    c = clamp01(x)
    return 1.0 - (1.0 - c) ** 3


def ease_out_back(x: float, overshoot: float = 1.70158) -> float:
    c = clamp01(x)
    c1 = overshoot
    c3 = c1 + 1.0
    return 1.0 + c3 * ((c - 1.0) ** 3) + c1 * ((c - 1.0) ** 2)


def generate_sfx_and_bgm(wav_path: Path, duration: float, sr: int = 44100) -> None:
    """Gera cama minimalista rítmica leve + pops elásticos e whooshes nos tempos exatos."""
    pops = [0.10, 1.66, 2.42, 3.05, 5.06, 7.42, 8.24, 9.98]
    whooshes = [1.55, 6.55]

    n_samples = int(duration * sr)
    buf = [0.0] * n_samples

    # Cama suave minimalista (pulso calmo quente)
    chords = [
        [174.61, 220.00, 261.63, 329.63],
        [146.83, 220.00, 261.63, 349.23],
        [164.81, 220.00, 261.63, 392.00],
    ]
    for i in range(n_samples):
        t = i / sr
        c = chords[int(t // 4.0) % len(chords)]
        pulse = 0.72 + 0.28 * math.sin(2 * math.pi * 1.6 * t)
        env = min(1.0, t / 0.8) * min(1.0, max(0.0, (duration - t) / 0.9))
        s = sum(math.sin(2 * math.pi * f * t) for f in c) * 0.045 * pulse * env
        buf[i] += s

    # Pops elásticos limpos (sine sweep rápido 320Hz -> 680Hz em 75ms)
    for pt in pops:
        start_i = int(pt * sr)
        plen = int(0.085 * sr)
        for k in range(plen):
            idx = start_i + k
            if idx >= n_samples:
                break
            u = k / plen
            freq = 300.0 + 420.0 * u
            amp = math.sin(u * math.pi) * (1.0 - u) * 0.36
            buf[idx] += math.sin(2 * math.pi * freq * (k / sr)) * amp

    # Whooshes macios (ruído filtrado por envelope em 220ms)
    for wt in whooshes:
        start_i = int(wt * sr)
        wlen = int(0.24 * sr)
        prev = 0.0
        for k in range(wlen):
            idx = start_i + k
            if idx >= n_samples:
                break
            u = k / wlen
            noise = math.sin(k * 12.9898) * 43758.5453
            noise = (noise - math.floor(noise)) * 2.0 - 1.0
            lp = prev * 0.88 + noise * 0.12
            prev = lp
            env = math.sin(u * math.pi) ** 1.5
            buf[idx] += lp * env * 0.42

    frames = bytearray()
    for s in buf:
        val = int(max(-1.0, min(1.0, s)) * 32767)
        frames += struct.pack("<hh", val, val)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(frames)


def draw_grid_bg(d: ImageDraw.ImageDraw, bg_col: tuple, line_col: tuple, t: float) -> None:
    d.rectangle((0, 0, W, H), fill=bg_col)
    step = 90
    off_y = int((t * 18) % step)
    for x in range(0, W, step):
        d.line([(x, 0), (x, H)], fill=line_col, width=2)
    for y in range(-step, H + step, step):
        d.line([(0, y + off_y), (W, y + off_y)], fill=line_col, width=2)


def draw_scene_1(img: Image.Image, t: float, f_huge, f_sub) -> None:
    """0.00 - 1.60s: Gancho com ondas mentais vivas + '?' saltando com spring."""
    d = ImageDraw.Draw(img, "RGBA")
    draw_grid_bg(d, PAL["azul_dark"], (255, 255, 255, 11), t)

    cx, cy = W // 2, 780
    # Ondas mentais concêntricas pulsando continuamente
    for k in range(4):
        prog = ((t * 0.85 + k * 0.25) % 1.0)
        r = 120 + prog * 360
        alpha = int((1.0 - prog) * 140)
        col = (*PAL["terracota"], alpha) if k % 2 == 0 else (*PAL["areia"], alpha)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=6)

    # Silhueta circular central com pop-in elástico
    s = ease_out_back(t / 0.45)
    rad = int(175 * s)
    d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=(*PAL["azul"], 255), outline=(*PAL["areia"], 180), width=5)

    # Ponto de interrogação gigante com leve balanço
    qs = ease_out_back((t - 0.18) / 0.45)
    if qs > 0.05:
        q_y = cy + int(math.sin(t * 7.0) * 12)
        d.text((cx, q_y), "?", font=f_huge, fill=(*PAL["terracota"], 255), anchor="mm")

    # Tag editorial superior
    tag_p = ease_out_cubic((t - 0.12) / 0.35)
    ty = int(260 + (1.0 - tag_p) * 35)
    d.rounded_rectangle((W // 2 - 220, ty - 28, W // 2 + 220, ty + 28), radius=28, fill=(*PAL["terracota"], int(230 * tag_p)))
    d.text((W // 2, ty), "ENTRE PENSAMENTOS", font=f_sub, fill=(*PAL["offwhite"], int(255 * tag_p)), anchor="mm")


def draw_scene_2(img: Image.Image, t: float, f_card, f_sub) -> None:
    """1.60 - 6.60s: Chat Mental Ao Vivo (balões surgindo + dissolução em 'nunca aconteça?')."""
    d = ImageDraw.Draw(img, "RGBA")
    draw_grid_bg(d, PAL["areia"], (38, 56, 75, 16), t)

    lt = t - 1.60
    # Dissolução suave quando fala "que talvez nunca aconteça?" (a partir de 4.35s)
    fade_ghost = clamp01((t - 4.45) / 0.90)

    # Header de "SALA DE ENSAIO MENTAL"
    hp = ease_out_cubic(lt / 0.35)
    d.rounded_rectangle((W // 2 - 260, 210, W // 2 + 260, 268), radius=29, fill=(*PAL["azul"], int(240 * hp)))
    d.text((W // 2, 239), "CONVERSA NA CABEÇA", font=f_sub, fill=(*PAL["offwhite"], int(255 * hp)), anchor="mm")

    bubbles = [
        {"t0": 1.66, "side": "left",  "y": 470, "col": PAL["terracota"], "txt": "“E se eu responder assim...”", "w": 680},
        {"t0": 2.42, "side": "right", "y": 690, "col": PAL["azul"],      "txt": "“Mas e se ela disser isso?”",  "w": 680},
        {"t0": 3.05, "side": "left",  "y": 910, "col": PAL["salvia"],    "txt": "“Aí eu respondo perfeito!”",  "w": 680},
    ]

    for idx, b in enumerate(bubbles):
        if t < b["t0"]:
            continue
        p = ease_out_back((t - b["t0"]) / 0.42)
        float_y = int(math.sin(t * 2.8 + idx * 1.4) * 8) - int(fade_ghost * 45)
        bw = int(b["w"] * min(1.0, 0.72 + 0.28 * p))
        bh = 136
        if b["side"] == "left":
            bx = int(110 - (1.0 - p) * 180)
            ax = bx + 54
        else:
            bx = int(W - 110 - bw + (1.0 - p) * 180)
            ax = bx + bw - 54
        by = b["y"] + float_y

        # Quando chega em "nunca aconteça?", os balões ficam fantasmagóricos (translúcidos + contorno)
        fill_alpha = int(255 * (1.0 - fade_ghost * 0.72))
        outline_alpha = int(220 * fade_ghost)
        d.rounded_rectangle(
            (bx + 8, by + 12, bx + bw + 8, by + bh + 12),
            radius=36,
            fill=(22, 34, 48, int(45 * (1.0 - fade_ghost))),
        )
        d.rounded_rectangle(
            (bx, by, bx + bw, by + bh),
            radius=36,
            fill=(*b["col"], fill_alpha),
            outline=(*PAL["azul"], outline_alpha) if fade_ghost > 0.05 else None,
            width=4,
        )

        # Avatar minimalista + texto dentro do balão
        txt_col = (*PAL["azul_dark"], fill_alpha) if b["col"] == PAL["salvia"] else (*PAL["offwhite"], fill_alpha)
        d.ellipse((ax - 24, by + bh // 2 - 24, ax + 24, by + bh // 2 + 24), fill=(*PAL["offwhite"], int(210 * (1.0 - fade_ghost * 0.5))))
        tx = bx + 106 if b["side"] == "left" else bx + 36
        d.text((tx, by + bh // 2), b["txt"], font=f_card, fill=txt_col, anchor="lm")

    # Carimbo/Selo animado em "nunca aconteça?" (5.06s)
    if t >= 5.02:
        sp = ease_out_back((t - 5.02) / 0.38)
        sy = int(1170 - (1.0 - sp) * 60)
        d.rounded_rectangle((W // 2 - 300, sy - 54, W // 2 + 300, sy + 54), radius=26, fill=(*PAL["azul"], int(245 * clamp01(sp))), outline=(*PAL["terracota"], 255), width=5)
        d.text((W // 2, sy), "SÓ EXISTE NA MENTE", font=f_card, fill=(*PAL["offwhite"], 255), anchor="mm")


def draw_icon_shower(d: ImageDraw.ImageDraw, cx: int, cy: int, t: float, col: tuple) -> None:
    d.line([(cx - 42, cy - 34), (cx + 12, cy - 34)], fill=col, width=8)
    d.pieslice((cx - 18, cy - 38, cx + 44, cy + 16), 180, 360, fill=col)
    for k in range(3):
        prog = (t * 2.4 + k * 0.33) % 1.0
        gx = cx - 4 + k * 18
        gy = cy + 6 + int(prog * 34)
        d.ellipse((gx - 5, gy - 7, gx + 5, gy + 7), fill=(*PAL["terracota"], int(255 * (1.0 - prog))))


def draw_icon_dishes(d: ImageDraw.ImageDraw, cx: int, cy: int, t: float, col: tuple) -> None:
    d.ellipse((cx - 42, cy - 28, cx + 42, cy + 56), outline=col, width=8)
    d.ellipse((cx - 22, cy - 8, cx + 22, cy + 36), outline=col, width=4)
    for k in range(3):
        prog = (t * 1.9 + k * 0.33) % 1.0
        bx = cx - 22 + k * 22
        by = cy - 10 - int(prog * 36)
        r = 8 + (k % 2) * 4
        d.ellipse((bx - r, by - r, bx + r, by + r), outline=(*PAL["terracota"], int(255 * (1.0 - prog))), width=4)


def draw_icon_window(d: ImageDraw.ImageDraw, cx: int, cy: int, t: float, col: tuple) -> None:
    d.rounded_rectangle((cx - 38, cy - 42, cx + 38, cy + 42), radius=14, fill=(*PAL["azul_dark"], 255), outline=col, width=6)
    d.ellipse((cx - 16, cy - 22, cx + 16, cy + 10), fill=(*PAL["areia"], 255))
    d.ellipse((cx - 6, cy - 26, cx + 22, cy + 6), fill=(*PAL["azul_dark"], 255))
    twinkle = int(150 + 105 * math.sin(t * 7.0))
    d.ellipse((cx + 14, cy + 12, cx + 24, cy + 22), fill=(*PAL["terracota"], twinkle))


def draw_scene_3(img: Image.Image, t: float, f_card, f_sub) -> None:
    """6.60 - 12.10s: 3 Cards sincronizados exatamente com Banho / Louça / Janela."""
    d = ImageDraw.Draw(img, "RGBA")
    draw_grid_bg(d, PAL["azul"], (255, 255, 255, 13), t)

    lt = t - 6.60
    hp = ease_out_cubic(lt / 0.35)
    d.rounded_rectangle((W // 2 - 250, 210, W // 2 + 250, 268), radius=29, fill=(*PAL["terracota"], int(240 * hp)))
    d.text((W // 2, 239), "QUANDO ISSO ACONTECE", font=f_sub, fill=(*PAL["offwhite"], int(255 * hp)), anchor="mm")

    cards = [
        {"t0": 7.38, "y": 430, "bg": PAL["offwhite"], "title": "01 · NO BANHO",              "sub": "Mente no piloto automático", "icon": "shower"},
        {"t0": 8.20, "y": 720, "bg": PAL["areia"],    "title": "02 · LAVANDO A LOUÇA",       "sub": "Tarefas repetitivas do dia", "icon": "dishes"},
        {"t0": 9.95, "y": 1010,"bg": PAL["salvia"],   "title": "03 · ANTES DE DORMIR",       "sub": "Silêncio da noite à janela", "icon": "window"},
    ]

    for idx, c in enumerate(cards):
        if t < c["t0"]:
            continue
        p = ease_out_back((t - c["t0"]) / 0.42)
        active = (idx == 2) or (t < cards[idx + 1]["t0"])
        cx_off = int((1.0 - p) * (240 if idx % 2 == 0 else -240))
        x0, y0 = 90 + cx_off, c["y"]
        cw, ch = W - 180, 225

        # Sombra + cartão 2.5D
        d.rounded_rectangle((x0 + 10, y0 + 14, x0 + cw + 10, y0 + ch + 14), radius=34, fill=(10, 16, 24, 95))
        border_col = (*PAL["terracota"], 255) if active else (*PAL["offwhite"], 80)
        d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), radius=34, fill=(*c["bg"], 255), outline=border_col, width=6 if active else 2)

        # Ícone animado à esquerda
        icx, icy = x0 + 115, y0 + ch // 2
        d.ellipse((icx - 70, icy - 70, icx + 70, icy + 70), fill=(*PAL["offwhite"], 180))
        if c["icon"] == "shower":
            draw_icon_shower(d, icx, icy, t, PAL["azul"])
        elif c["icon"] == "dishes":
            draw_icon_dishes(d, icx, icy, t, PAL["azul"])
        else:
            draw_icon_window(d, icx, icy, t, PAL["offwhite"])

        # Textos do card
        d.text((x0 + 220, y0 + 82), c["title"], font=f_card, fill=(*PAL["azul_dark"], 255), anchor="lm")
        d.text((x0 + 220, y0 + 146), c["sub"], font=f_sub, fill=(*PAL["azul"], 210), anchor="lm")


def group_words(words: list, max_per_group: int = 4) -> list:
    groups, cur = [], []
    for i, w in enumerate(words):
        if w["start"] > DUR:
            break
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


def draw_captions(img: Image.Image, t: float, words: list, groups: list, font) -> None:
    active_grp, active_wi = None, -1
    for grp in groups:
        if words[grp[0]]["start"] - 0.05 <= t <= words[grp[-1]]["end"] + 0.22:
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
    gap = 20
    lines, cur, cur_w = [], [], 0
    for wi in active_grp:
        txt = words[wi]["text"]
        bbox = d.textbbox((0, 0), txt, font=font)
        tw = bbox[2] - bbox[0]
        if cur and cur_w + gap + tw > 860:
            lines.append((cur, cur_w))
            cur, cur_w = [(wi, txt, tw)], tw
        else:
            cur.append((wi, txt, tw))
            cur_w += (gap if len(cur) > 1 else 0) + tw
    if cur:
        lines.append((cur, cur_w))

    y_center = 1605
    line_h = 84
    box_w = max(lw for _, lw in lines) + 84
    box_h = len(lines) * line_h + 44
    bx0, by0 = W // 2 - box_w // 2, y_center - box_h // 2
    d.rounded_rectangle((bx0, by0, bx0 + box_w, by0 + box_h), radius=30, fill=(247, 244, 239, 242), outline=(199, 124, 97, 110), width=3)

    for li, (items, lw) in enumerate(lines):
        ly = y_center - ((len(lines) - 1) * line_h) // 2 + li * line_h
        x = W // 2 - lw // 2
        for wi, txt, tw in items:
            is_act = wi == active_wi
            if is_act:
                d.rounded_rectangle((x - 14, ly - 42, x + tw + 14, ly + 42), radius=16, fill=(*PAL["terracota"], 255))
                col = (*PAL["offwhite"], 255)
            else:
                col = (*PAL["azul"], 255) if t >= words[wi]["end"] else (*PAL["muted"], 235)
            d.text((x, ly), txt, font=font, fill=col, anchor="lm")
            x += tw + gap
    img.alpha_composite(overlay)


def main() -> int:
    OUT_MP4.parent.mkdir(parents=True, exist_ok=True)
    words = json.loads(WORDS_IN.read_text(encoding="utf-8"))
    groups = group_words(words, max_per_group=4)

    f_cap = ImageFont.truetype(FONT_BOLD, 56)
    f_card = ImageFont.truetype(FONT_BOLD, 38)
    f_sub = ImageFont.truetype(FONT_BOLD, 28)
    f_huge = ImageFont.truetype(FONT_BOLD, 220)

    total_frames = int(round(DUR * FPS))

    with tempfile.TemporaryDirectory(prefix="ep_motion_") as tmp:
        tmp_dir = Path(tmp)
        sfx_wav = tmp_dir / "sfx_bgm.wav"
        mix_wav = tmp_dir / "audio_mix.wav"
        raw_mp4 = tmp_dir / "video_raw.mp4"

        print("[1/4] Gerando trilha + SFX (pops e whooshes sincronizados)...", flush=True)
        generate_sfx_and_bgm(sfx_wav, DUR)

        print("[2/4] Mixando voz ElevenLabs (0-12.1s) + SFX em -14 LUFS...", flush=True)
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", str(AUDIO_IN.resolve()),
                "-i", str(sfx_wav),
                "-filter_complex",
                f"[0:a]atrim=0:{DUR},asetpts=PTS-STARTPTS,highpass=f=75,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=80[v];"
                "[1:a]volume=0.35[s];"
                "[v][s]amix=inputs=2:duration=first:dropout_transition=1,loudnorm=I=-14:TP=-1.5:LRA=9[aout]",
                "-map", "[aout]", "-ar", "44100", "-ac", "2", str(mix_wav),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

        print(f"[3/4] Renderizando {total_frames} frames Motion Dinâmico ({W}x{H} @ {FPS}fps)...", flush=True)
        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(raw_mp4),
            ],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

        for i in range(total_frames):
            t = i / FPS
            frame = Image.new("RGBA", (W, H), (*PAL["azul_dark"], 255))
            if t < 1.60:
                draw_scene_1(frame, t, f_huge, f_sub)
            elif t < 6.60:
                draw_scene_2(frame, t, f_card, f_sub)
            else:
                draw_scene_3(frame, t, f_card, f_sub)

            draw_captions(frame, t, words, groups, f_cap)
            ff.stdin.write(frame.convert("RGB").tobytes())

        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("FFmpeg falhou.")

        print("[4/4] Finalizando MP4 e folha de contato QA (8 quadros)...", flush=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_mp4), "-i", str(mix_wav),
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", str(OUT_MP4),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(OUT_MP4),
                "-vf", f"fps=8/{DUR:.2f},scale=360:-1,tile=4x2:padding=10:color=0x161B24",
                str(OUT_QA),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    print(f"[OK] MP4 dinâmico pronto: {OUT_MP4}")
    print(f"[OK] QA 8 quadros pronto: {OUT_QA}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
