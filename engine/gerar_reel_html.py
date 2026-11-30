#!/usr/bin/env python3
"""
Sistema 2 — Motor de Reels Virais Animados 1080x1920 (Criadores Studio)

Lê um JSON de roteiro (cenas + estilo visual) e gera um estúdio HTML5/Canvas
vertical 9:16 com 6 temas visuais integrados (kinetic, flat-dark, dossie,
terminal, paper, palito), SFX procedural Web Audio API e exportação .webm.
"""

import argparse
import json
from pathlib import Path


THEMES = {
    "kinetic": {"bg": "#080B14", "card": "#101626", "primary": "#6C5CE7", "accent": "#00F5D4", "text": "#F8FAFC", "muted": "#94A3B8"},
    "flat-dark": {"bg": "#0B1020", "card": "#151F38", "primary": "#38BDF8", "accent": "#FACC15", "text": "#F8FAFC", "muted": "#94A3B8"},
    "dossie": {"bg": "#09080A", "card": "#161318", "primary": "#C0392B", "accent": "#E89B3C", "text": "#F4EFE6", "muted": "#A89F91"},
    "terminal": {"bg": "#040A05", "card": "#09150B", "primary": "#22C55E", "accent": "#4ADE80", "text": "#DCFCE7", "muted": "#86EFAC"},
    "paper": {"bg": "#F4EFE6", "card": "#FFFDF8", "primary": "#1E293B", "accent": "#E11D48", "text": "#111827", "muted": "#4B5563"},
    "palito": {"bg": "#FAF7F2", "card": "#FFFFFF", "primary": "#18181B", "accent": "#F97316", "text": "#18181B", "muted": "#52525B"},
}


TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Reel Animado — __TITLE__</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: #070910; color: #F8FAFC; font-family: Inter, system-ui, sans-serif; display: flex; flex-direction: column; align-items: center; padding: 20px; gap: 14px; }
  .bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; justify-content: center; }
  button, select { background: #141B2D; color: #F8FAFC; border: 1px solid rgba(255,255,255,.12); padding: 9px 14px; border-radius: 10px; font-weight: 700; font-size: 13px; cursor: pointer; }
  button.primary { background: #00F5D4; color: #051118; border-color: #00F5D4; }
  canvas { height: 78vh; width: auto; aspect-ratio: 9/16; border-radius: 16px; box-shadow: 0 24px 60px rgba(0,0,0,.6); }
  .meta { font-size: 13px; color: #94A3B8; max-width: 480px; text-align: center; }
</style>
</head>
<body>
<div class="bar">
  <select id="styleSel" onchange="changeStyle(this.value)">
    <option value="kinetic">Estilo: Kinetic Typography</option>
    <option value="flat-dark">Estilo: Flat Vector Dark</option>
    <option value="dossie">Estilo: Dossiê Forense</option>
    <option value="terminal">Estilo: Retro Terminal</option>
    <option value="paper">Estilo: Paper Cutout</option>
    <option value="palito">Estilo: Boneco Palito</option>
  </select>
  <button onclick="togglePlay()" id="btnPlay">▶ Reproduzir</button>
  <button onclick="restart()">↺ Reiniciar</button>
  <button class="primary" onclick="exportReel()" id="btnRec">⬇ Exportar Reel (.webm)</button>
</div>
<canvas id="c" width="720" height="1280"></canvas>
<div class="meta" id="narr">Clique em Reproduzir para testar seu Reel animado 9:16.</div>

<script>
const CONFIG = __CONFIG_JSON__;
const THEMES = __THEMES_JSON__;
let currentStyle = CONFIG.estilo && THEMES[CONFIG.estilo] ? CONFIG.estilo : "kinetic";
document.getElementById("styleSel").value = currentStyle;

const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d");
const totalDur = CONFIG.cenas.reduce((s, x) => s + (x.duracao_s || 4), 0);
let playing = false, elapsed = 0, lastTs = null, lastIdx = -1, actx = null;

function changeStyle(s) { currentStyle = s; draw(elapsed); }
function easeOut(x) { return 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3); }
function beep(f) {
  try {
    if (!actx) actx = new (window.AudioContext || window.webkitAudioContext)();
    const o = actx.createOscillator(), g = actx.createGain();
    o.type = currentStyle === "terminal" ? "square" : "sine";
    o.frequency.setValueAtTime(f, actx.currentTime);
    o.frequency.exponentialRampToValueAtTime(f * 1.35, actx.currentTime + 0.12);
    g.gain.setValueAtTime(0.05, actx.currentTime);
    g.gain.exponentialRampToValueAtTime(0.001, actx.currentTime + 0.18);
    o.connect(g); g.connect(actx.destination); o.start(); o.stop(actx.currentTime + 0.2);
  } catch (e) {}
}

function getScene(t) {
  let acc = 0;
  for (let i = 0; i < CONFIG.cenas.length; i++) {
    const d = CONFIG.cenas[i].duracao_s || 4;
    if (t < acc + d || i === CONFIG.cenas.length - 1) return { idx: i, c: CONFIG.cenas[i], local: Math.max(0, t - acc), dur: d };
    acc += d;
  }
}

function wrap(text, x, y, maxW, lh) {
  const words = (text || "").split(" ");
  let line = "", lines = [];
  for (const w of words) {
    const test = line ? line + " " + w : w;
    if (ctx.measureText(test).width > maxW && line) { lines.push(line); line = w; }
    else line = test;
  }
  if (line) lines.push(line);
  lines.forEach((ln, i) => ctx.fillText(ln, x, y + i * lh));
  return lines.length;
}

function drawStickman(cx, cy, t, col) {
  const bob = Math.sin(t * 7) * 6;
  ctx.strokeStyle = col; ctx.lineWidth = 7; ctx.lineCap = "round";
  ctx.beginPath(); ctx.arc(cx, cy - 95 + bob, 32, 0, Math.PI * 2); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(cx, cy - 62 + bob); ctx.lineTo(cx, cy + 35 + bob); ctx.stroke();
  const arm = Math.sin(t * 5) * 26;
  ctx.beginPath(); ctx.moveTo(cx, cy - 38 + bob); ctx.lineTo(cx - 56, cy - 5 + arm); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(cx, cy - 38 + bob); ctx.lineTo(cx + 58, cy - 20 - arm); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(cx, cy + 35 + bob); ctx.lineTo(cx - 34, cy + 115); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(cx, cy + 35 + bob); ctx.lineTo(cx + 34, cy + 115); ctx.stroke();
}

function draw(t) {
  const W = canvas.width, H = canvas.height;
  const th = THEMES[currentStyle];
  const { idx, c, local } = getScene(t);
  const p = easeOut(local / 0.55);

  if (idx !== lastIdx && playing) { lastIdx = idx; beep(340 + idx * 65); }

  ctx.fillStyle = th.bg;
  ctx.fillRect(0, 0, W, H);

  if (currentStyle === "terminal") {
    ctx.fillStyle = "rgba(34,197,94,0.05)";
    for (let y = 0; y < H; y += 6) ctx.fillRect(0, y, W, 2);
  } else if (currentStyle === "dossie") {
    const g = ctx.createRadialGradient(W/2, H*0.35, 30, W/2, H*0.45, 520);
    g.addColorStop(0, "rgba(232,155,60,0.16)"); g.addColorStop(1, "transparent");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  } else if (currentStyle === "kinetic" || currentStyle === "flat-dark") {
    const g = ctx.createRadialGradient(W*(0.5 + 0.2*Math.sin(t)), H*0.3, 20, W/2, H*0.35, 420);
    g.addColorStop(0, th.primary + "44"); g.addColorStop(1, "transparent");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }

  // Safe zone top badge
  ctx.save();
  ctx.globalAlpha = p;
  const badge = (c.tag || `CENA ${idx + 1}`).toUpperCase();
  ctx.font = "800 20px Inter, sans-serif";
  ctx.textAlign = "center";
  ctx.fillStyle = th.accent;
  ctx.fillText(badge, W/2, 230 + (1 - p) * 24);

  if (currentStyle === "palito") {
    drawStickman(W/2, 460, t, th.primary);
  }

  // Main headline
  const baseY = currentStyle === "palito" ? 670 : 440;
  ctx.fillStyle = th.text;
  ctx.font = currentStyle === "terminal" ? "700 46px monospace" : "900 54px Montserrat, Inter, sans-serif";
  const lines = wrap(c.titulo || "", W/2, baseY + (1 - p) * 32, W * 0.82, 64);

  if (c.destaque) {
    ctx.fillStyle = th.accent;
    ctx.font = "800 32px Inter, sans-serif";
    wrap(c.destaque, W/2, baseY + lines * 64 + 34 + (1 - p) * 20, W * 0.8, 42);
  }

  // Caption block in safe zone (~74% H)
  if (c.narracao) {
    ctx.fillStyle = currentStyle === "paper" || currentStyle === "palito" ? "rgba(0,0,0,0.08)" : "rgba(255,255,255,0.08)";
    ctx.beginPath(); ctx.roundRect(64, 920, W - 128, 136, 20); ctx.fill();
    ctx.fillStyle = th.text;
    ctx.font = "700 26px Inter, sans-serif";
    wrap(c.narracao, W/2, 975, W - 180, 36);
  }
  ctx.restore();

  // Progress bar
  ctx.fillStyle = "rgba(128,128,128,0.22)"; ctx.fillRect(0, H - 8, W, 8);
  ctx.fillStyle = th.accent; ctx.fillRect(0, H - 8, W * (t / totalDur), 8);
  document.getElementById("narr").textContent = `Cena ${idx + 1}/${CONFIG.cenas.length} · ${c.narracao || ""}`;
}

function tick(ts) {
  if (!playing) return;
  if (lastTs === null) lastTs = ts;
  elapsed += (ts - lastTs) / 1000;
  lastTs = ts;
  if (elapsed >= totalDur) {
    elapsed = totalDur; playing = false;
    document.getElementById("btnPlay").textContent = "▶ Reproduzir";
    draw(elapsed); return;
  }
  draw(elapsed);
  requestAnimationFrame(tick);
}

function togglePlay() {
  if (elapsed >= totalDur) elapsed = 0;
  playing = !playing;
  document.getElementById("btnPlay").textContent = playing ? "⏸ Pausar" : "▶ Reproduzir";
  if (playing) { lastTs = null; requestAnimationFrame(tick); }
}

function restart() { elapsed = 0; lastIdx = -1; playing = true; lastTs = null; document.getElementById("btnPlay").textContent = "⏸ Pausar"; requestAnimationFrame(tick); }

function exportReel() {
  const btn = document.getElementById("btnRec");
  btn.textContent = "⏺ Gravando..."; btn.disabled = true;
  const rec = new MediaRecorder(canvas.captureStream(30), { mimeType: "video/webm;codecs=vp9" });
  const chunks = [];
  rec.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
  rec.onstop = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob(chunks, { type: "video/webm" }));
    a.download = `reel_${currentStyle}_9x16.webm`; a.click();
    btn.textContent = "⬇ Exportar Reel (.webm)"; btn.disabled = false;
  };
  elapsed = 0; lastIdx = -1; playing = true; lastTs = null;
  rec.start(); requestAnimationFrame(tick);
  setTimeout(() => { if (rec.state !== "inactive") rec.stop(); }, (totalDur + 0.4) * 1000);
}

draw(0);
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Gera Reel animado 9:16 HTML5/Canvas a partir de um JSON.")
    parser.add_argument("--config", required=True, help="Caminho para reel_config.json")
    parser.add_argument("--saida", required=True, help="Caminho do HTML de saída")
    args = parser.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    html = (
        TEMPLATE.replace("__TITLE__", cfg.get("titulo", "Reel Criadores Studio"))
        .replace("__CONFIG_JSON__", json.dumps(cfg, ensure_ascii=False))
        .replace("__THEMES_JSON__", json.dumps(THEMES, ensure_ascii=False))
    )
    out = Path(args.saida)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"[OK] Reel animado 9:16 gerado em: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
