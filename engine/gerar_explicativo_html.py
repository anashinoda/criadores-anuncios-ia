#!/usr/bin/env python3
"""
Sistema 3 (Parte 2) — Gerador de Vídeo Explicativo Animado (16:9 + 9:16)

Lê site_briefing.json + marca.json e gera um estúdio HTML5/Canvas auto-contido
que reproduz o vídeo explicativo animado em 60fps nos dois formatos (Horizontal
16:9 e Vertical 9:16), com trilha sonora procedural Web Audio API e botão de
gravação/exportação em WebM direto no navegador.
"""

import argparse
import json
from pathlib import Path


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Vídeo Explicativo — __BRAND__ (16:9 & 9:16)</title>
<style>
  :root {
    --bg: #080B14;
    --surface: #101626;
    --primary: __PRIMARY__;
    --accent: __ACCENT__;
    --text: #F8FAFC;
    --muted: #94A3B8;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: Inter, system-ui, -apple-system, sans-serif;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 24px 16px 40px;
    gap: 18px;
  }
  header {
    width: 100%;
    max-width: 1080px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    background: var(--surface);
    border: 1px solid rgba(255,255,255,0.08);
    padding: 14px 18px;
    border-radius: 14px;
  }
  .brand-pill {
    font-weight: 700;
    font-size: 15px;
    display: flex;
    align-items: center;
    gap: 10px;
  }
  .dot {
    width: 10px; height: 10px; border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 12px var(--accent);
  }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; }
  button {
    background: rgba(255,255,255,0.06);
    color: var(--text);
    border: 1px solid rgba(255,255,255,0.12);
    padding: 9px 14px;
    border-radius: 10px;
    font-weight: 600;
    font-size: 13px;
    cursor: pointer;
    transition: all .18s ease;
  }
  button:hover { background: rgba(255,255,255,0.12); }
  button.active {
    background: var(--primary);
    border-color: var(--primary);
    color: #fff;
  }
  button.export {
    background: var(--accent);
    border-color: var(--accent);
    color: #061019;
  }
  .stage-wrap {
    width: 100%;
    max-width: 1080px;
    display: flex;
    justify-content: center;
    align-items: center;
    background: #05070E;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 18px;
    padding: 18px;
    min-height: 520px;
  }
  canvas {
    max-width: 100%;
    max-height: 70vh;
    border-radius: 12px;
    box-shadow: 0 24px 70px rgba(0,0,0,0.65);
    background: #080B14;
  }
  .timeline {
    width: 100%;
    max-width: 1080px;
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 13px;
    color: var(--muted);
  }
  .bar {
    flex: 1;
    height: 8px;
    border-radius: 99px;
    background: rgba(255,255,255,0.08);
    overflow: hidden;
    cursor: pointer;
  }
  .bar-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, var(--primary), var(--accent));
  }
  .script-box {
    width: 100%;
    max-width: 1080px;
    background: var(--surface);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 16px 20px;
    font-size: 14px;
    line-height: 1.55;
    color: var(--muted);
  }
  .script-box strong { color: var(--text); }
</style>
</head>
<body>
<header>
  <div class="brand-pill">
    <span class="dot"></span>
    <span>Criadores Studio · Explicativo: __BRAND__</span>
  </div>
  <div class="controls">
    <button id="btn169" class="active" onclick="setRatio('16:9')">16:9 Horizontal</button>
    <button id="btn916" onclick="setRatio('9:16')">9:16 Vertical</button>
    <button id="btnPlay" onclick="togglePlay()">▶ Reproduzir</button>
    <button onclick="restart()">↺ Reiniciar</button>
    <button id="btnRec" class="export" onclick="exportVideo()">⬇ Exportar Vídeo (.webm)</button>
  </div>
</header>

<div class="stage-wrap">
  <canvas id="stage" width="1280" height="720"></canvas>
</div>

<div class="timeline">
  <span id="timeLabel">00:00 / 00:37</span>
  <div class="bar" id="seekBar"><div class="bar-fill" id="barFill"></div></div>
  <span id="sceneLabel">Cena 1/5</span>
</div>

<div class="script-box">
  <strong>Locução atual:</strong> <span id="narrationText">Clique em Reproduzir para assistir à animação completa.</span>
</div>

<script>
const BRIEFING = __BRIEFING_JSON__;
const PALETTE = {
  bg: "#080B14",
  surface: "#121A2F",
  primary: "__PRIMARY__",
  accent: "__ACCENT__",
  text: "#F8FAFC",
  muted: "#94A3B8"
};

const canvas = document.getElementById("stage");
const ctx = canvas.getContext("2d");
const barFill = document.getElementById("barFill");
const timeLabel = document.getElementById("timeLabel");
const sceneLabel = document.getElementById("sceneLabel");
const narrationText = document.getElementById("narrationText");

let ratio = "16:9";
let playing = false;
let elapsed = 0;
let lastTs = null;
let lastSceneIdx = -1;
let audioCtx = null;

const totalDuration = BRIEFING.cenas.reduce((acc, c) => acc + c.duracao_s, 0);

function setRatio(r) {
  ratio = r;
  canvas.width = r === "16:9" ? 1280 : 720;
  canvas.height = r === "16:9" ? 720 : 1280;
  document.getElementById("btn169").classList.toggle("active", r === "16:9");
  document.getElementById("btn916").classList.toggle("active", r === "9:16");
  renderFrame(elapsed);
}

function playSfx(freq = 520) {
  try {
    if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    osc.type = "sine";
    osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
    osc.frequency.exponentialRampToValueAtTime(freq * 1.45, audioCtx.currentTime + 0.14);
    gain.gain.setValueAtTime(0.06, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.22);
    osc.connect(gain);
    gain.connect(audioCtx.destination);
    osc.start();
    osc.stop(audioCtx.currentTime + 0.24);
  } catch (e) {}
}

function easeOutCubic(x) { return 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3); }

function wrapText(text, x, y, maxW, lineH, align = "center") {
  ctx.textAlign = align;
  const words = (text || "").split(" ");
  let line = "";
  const lines = [];
  for (const w of words) {
    const test = line ? line + " " + w : w;
    if (ctx.measureText(test).width > maxW && line) {
      lines.push(line);
      line = w;
    } else {
      line = test;
    }
  }
  if (line) lines.push(line);
  lines.forEach((ln, i) => ctx.fillText(ln, x, y + i * lineH));
  return lines.length;
}

function getSceneAt(t) {
  let acc = 0;
  for (let i = 0; i < BRIEFING.cenas.length; i++) {
    const c = BRIEFING.cenas[i];
    if (t < acc + c.duracao_s || i === BRIEFING.cenas.length - 1) {
      return { idx: i, cena: c, local: Math.min(c.duracao_s, Math.max(0, t - acc)) };
    }
    acc += c.duracao_s;
  }
}

function drawRoundedRect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  ctx.closePath();
}

function renderFrame(t) {
  const W = canvas.width, H = canvas.height;
  const isV = ratio === "9:16";
  const { idx, cena, local } = getSceneAt(t);
  const p = easeOutCubic(local / 0.75);

  if (idx !== lastSceneIdx && playing) {
    lastSceneIdx = idx;
    playSfx(360 + idx * 75);
  }

  // Background gradient + animated glow
  const grad = ctx.createLinearGradient(0, 0, W, H);
  grad.addColorStop(0, "#070A12");
  grad.addColorStop(1, "#0E162B");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, H);

  // Subtle grid
  ctx.strokeStyle = "rgba(255,255,255,0.035)";
  ctx.lineWidth = 1;
  const step = isV ? 52 : 64;
  for (let gx = 0; gx < W; gx += step) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke(); }
  for (let gy = 0; gy < H; gy += step) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke(); }

  // Floating orb
  const orbX = W * (0.5 + 0.16 * Math.sin(t * 0.7));
  const orbY = H * (0.35 + 0.08 * Math.cos(t * 0.6));
  const rad = ctx.createRadialGradient(orbX, orbY, 10, orbX, orbY, isV ? 360 : 460);
  rad.addColorStop(0, PALETTE.primary + "55");
  rad.addColorStop(0.55, PALETTE.accent + "18");
  rad.addColorStop(1, "transparent");
  ctx.fillStyle = rad;
  ctx.fillRect(0, 0, W, H);

  // Top browser chrome pill
  ctx.save();
  ctx.globalAlpha = 0.92;
  const pillW = isV ? 360 : 380;
  drawRoundedRect(W/2 - pillW/2, isV ? 88 : 42, pillW, 40, 20);
  ctx.fillStyle = "rgba(255,255,255,0.07)";
  ctx.fill();
  ctx.strokeStyle = "rgba(255,255,255,0.12)";
  ctx.stroke();
  ctx.fillStyle = PALETTE.accent;
  ctx.beginPath(); ctx.arc(W/2 - pillW/2 + 22, (isV ? 88 : 42) + 20, 5, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#E2E8F0";
  ctx.font = "600 16px Inter, system-ui, sans-serif";
  ctx.textAlign = "center";
  ctx.fillText(BRIEFING.dominio, W/2 + 8, (isV ? 88 : 42) + 25);
  ctx.restore();

  // Main scene rendering
  ctx.save();
  ctx.globalAlpha = p;
  const slideY = (1 - p) * 34;

  if (cena.tipo === "pilares") {
    ctx.fillStyle = PALETTE.accent;
    ctx.font = `700 ${isV ? 22 : 20}px Inter, sans-serif`;
    ctx.textAlign = "center";
    ctx.fillText("COMO FUNCIONA", W/2, (isV ? 250 : 165) + slideY);

    ctx.fillStyle = PALETTE.text;
    ctx.font = `800 ${isV ? 44 : 48}px Montserrat, Inter, sans-serif`;
    wrapText(cena.titulo, W/2, (isV ? 315 : 225) + slideY, W * 0.84, isV ? 52 : 56);

    const itens = cena.itens || [];
    itens.forEach((item, i) => {
      const ip = easeOutCubic((local - i * 0.45) / 0.55);
      ctx.save();
      ctx.globalAlpha = ip;
      const cardW = isV ? W * 0.82 : 340;
      const cardH = isV ? 155 : 220;
      const cx = isV ? W/2 - cardW/2 : (W - (cardW * 3 + 48)) / 2 + i * (cardW + 24);
      const cy = isV ? 420 + i * 185 + (1 - ip) * 28 : 300 + (1 - ip) * 28;
      drawRoundedRect(cx, cy, cardW, cardH, 20);
      ctx.fillStyle = "rgba(16, 22, 38, 0.9)";
      ctx.fill();
      ctx.strokeStyle = i === 1 ? PALETTE.accent : "rgba(255,255,255,0.12)";
      ctx.lineWidth = i === 1 ? 2.5 : 1.5;
      ctx.stroke();

      ctx.fillStyle = PALETTE.accent;
      ctx.font = "800 22px Inter, sans-serif";
      ctx.textAlign = "left";
      ctx.fillText(`0${i + 1}`, cx + 24, cy + 44);

      ctx.fillStyle = PALETTE.text;
      ctx.font = `700 ${isV ? 26 : 24}px Inter, sans-serif`;
      wrapText(item, cx + 24, cy + 92, cardW - 48, 34, "left");
      ctx.restore();
    });
  } else if (cena.tipo === "cta") {
    ctx.fillStyle = PALETTE.text;
    ctx.font = `800 ${isV ? 54 : 62}px Montserrat, Inter, sans-serif`;
    wrapText(BRIEFING.marca, W/2, H * 0.36 + slideY, W * 0.84, isV ? 64 : 72);

    const btnW = isV ? 420 : 440;
    const btnH = 78;
    const pulse = 1 + 0.025 * Math.sin(t * 5);
    ctx.save();
    ctx.translate(W/2, H * 0.54 + slideY);
    ctx.scale(pulse, pulse);
    drawRoundedRect(-btnW/2, -btnH/2, btnW, btnH, 40);
    ctx.fillStyle = PALETTE.accent;
    ctx.fill();
    ctx.fillStyle = "#061019";
    ctx.font = "800 26px Inter, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(cena.titulo + " →", 0, 9);
    ctx.restore();

    ctx.fillStyle = PALETTE.muted;
    ctx.font = "600 24px Inter, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(cena.subtitulo, W/2, H * 0.68 + slideY);
  } else {
    ctx.fillStyle = PALETTE.accent;
    ctx.font = `700 ${isV ? 22 : 20}px Inter, sans-serif`;
    ctx.textAlign = "center";
    ctx.fillText(`0${cena.numero} · ${cena.tipo.toUpperCase()}`, W/2, H * 0.33 + slideY);

    ctx.fillStyle = PALETTE.text;
    ctx.font = `800 ${isV ? 50 : 58}px Montserrat, Inter, sans-serif`;
    const nLines = wrapText(cena.titulo, W/2, H * 0.42 + slideY, W * 0.82, isV ? 60 : 68);

    ctx.fillStyle = PALETTE.muted;
    ctx.font = `500 ${isV ? 28 : 26}px Inter, sans-serif`;
    wrapText(cena.subtitulo || "", W/2, H * 0.44 + nLines * (isV ? 60 : 68) + 24 + slideY, W * 0.78, isV ? 38 : 36);
  }
  ctx.restore();

  // Bottom progress bar inside video
  ctx.fillStyle = "rgba(255,255,255,0.1)";
  ctx.fillRect(0, H - 6, W, 6);
  ctx.fillStyle = PALETTE.accent;
  ctx.fillRect(0, H - 6, W * (t / totalDuration), 6);

  // UI sync
  const pct = Math.min(100, (t / totalDuration) * 100);
  barFill.style.width = pct + "%";
  const fmt = s => `00:${String(Math.floor(s)).padStart(2, "0")}`;
  timeLabel.textContent = `${fmt(t)} / ${fmt(totalDuration)}`;
  sceneLabel.textContent = `Cena ${idx + 1}/${BRIEFING.cenas.length}`;
  narrationText.textContent = cena.narracao || "";
}

function tick(ts) {
  if (!playing) return;
  if (lastTs === null) lastTs = ts;
  const dt = (ts - lastTs) / 1000;
  lastTs = ts;
  elapsed += dt;
  if (elapsed >= totalDuration) {
    elapsed = totalDuration;
    playing = false;
    document.getElementById("btnPlay").textContent = "▶ Reproduzir";
    renderFrame(elapsed);
    return;
  }
  renderFrame(elapsed);
  requestAnimationFrame(tick);
}

function togglePlay() {
  if (elapsed >= totalDuration) elapsed = 0;
  playing = !playing;
  document.getElementById("btnPlay").textContent = playing ? "⏸ Pausar" : "▶ Reproduzir";
  if (playing) {
    lastTs = null;
    requestAnimationFrame(tick);
  }
}

function restart() {
  elapsed = 0;
  lastSceneIdx = -1;
  playing = true;
  document.getElementById("btnPlay").textContent = "⏸ Pausar";
  lastTs = null;
  requestAnimationFrame(tick);
}

document.getElementById("seekBar").addEventListener("click", (e) => {
  const rect = e.currentTarget.getBoundingClientRect();
  elapsed = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width)) * totalDuration;
  renderFrame(elapsed);
});

async function exportVideo() {
  const btn = document.getElementById("btnRec");
  btn.textContent = "⏺ Gravando...";
  btn.disabled = true;
  const stream = canvas.captureStream(30);
  const rec = new MediaRecorder(stream, { mimeType: "video/webm;codecs=vp9" });
  const chunks = [];
  rec.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
  rec.onstop = () => {
    const blob = new Blob(chunks, { type: "video/webm" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `${BRIEFING.dominio.replace(/[^a-z0-9]/gi, "_")}_${ratio.replace(":", "x")}.webm`;
    a.click();
    btn.textContent = "⬇ Exportar Vídeo (.webm)";
    btn.disabled = false;
  };
  elapsed = 0;
  lastSceneIdx = -1;
  playing = true;
  lastTs = null;
  rec.start();
  requestAnimationFrame(tick);
  setTimeout(() => { if (rec.state !== "inactive") rec.stop(); }, (totalDuration + 0.4) * 1000);
}

renderFrame(0);
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera estúdio HTML5 de vídeo explicativo 16:9 e 9:16.")
    parser.add_argument("--briefing", required=True, help="Caminho para site_briefing.json")
    parser.add_argument("--marca", default="marca.json", help="Caminho para marca.json")
    parser.add_argument("--saida", required=True, help="Caminho do HTML de saída")
    args = parser.parse_args()

    briefing = json.loads(Path(args.briefing).read_text(encoding="utf-8"))
    marca = {}
    if Path(args.marca).exists():
        marca = json.loads(Path(args.marca).read_text(encoding="utf-8"))

    cores_marca = marca.get("cores", {})
    cores_detectadas = briefing.get("cores_detectadas") or []
    primary = (
        cores_detectadas[0]
        if cores_detectadas
        else cores_marca.get("primaria", "#6C5CE7")
    )
    accent = cores_marca.get("destaque", "#00F5D4")

    html = (
        HTML_TEMPLATE.replace("__BRAND__", briefing.get("marca", "Sua Marca"))
        .replace("__PRIMARY__", primary)
        .replace("__ACCENT__", accent)
        .replace("__BRIEFING_JSON__", json.dumps(briefing, ensure_ascii=False))
    )

    out = Path(args.saida)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"[OK] Vídeo explicativo interativo (16:9 + 9:16) gerado em: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
