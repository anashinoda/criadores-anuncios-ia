# Guia Prático Pay-as-you-go — Crie Anúncios com IA Sem Pagar Mensalidades Caras

Em vez de assinar plataformas intermediárias (HeyGen, Higgsfield, Arcads, Synthesia, Magnific) que cobram mensalidade fixa todo mês e revendem os mesmos modelos com margem alta, use o fluxo direto por **saldo pré-pago (pay-as-you-go)**.

> **Regra de ouro:** passou 1 mês sem gerar vídeo? Você gasta **R$ 0**.

---

## O Fluxo Econômico em 4 Camadas

### Camada 1 — Imagem-Base (Keyframe) · Custo: ~US$ 0,01 a US$ 0,05 por imagem
**Nunca vá direto para geração de vídeo sem aprovar o primeiro frame.**
1. Gere o personagem + cenário + produto (ou seu clone com fotos de referência) usando um roteador pay-as-you-go como **fal.ai**, **Replicate**, **Wavespeed** ou **Google AI Studio**.
2. Modelos fortes para estética de celular real:
   - **Flux (Kontext / Pro / Dev)** — excelente para textura de pele real e consistência de personagem/produto.
   - **Imagen / Nano Banana** — ótimo para luz natural e edição precisa de objetos.
3. Só avance para a Camada 2 quando: mãos, rosto, rótulo do produto e iluminação estiverem 100% aprovados.

### Camada 2 — Clipes de Vídeo (5 a 10s) · Custo: ~US$ 0,15 a US$ 0,45 por clipe
1. Coloque um saldo pequeno inicial (ex.: **US$ 5 a US$ 10**) na sua conta pay-as-you-go.
2. **Não use o modelo mais caro em todas as cenas:**
   - Para cenas faladas de câmera (UGC / Clone / Podcast): use modelos com ótimo custo-benefício de *image-to-video* ou *audio-driven avatar* via API direta.
   - Reserve modelos mais caros apenas para cenas complexas de interação física com produto.
3. **Orçamento realista por anúncio pronto (4 a 6 clipes):** considerando 2 tentativas por cena (descarte normal), um anúncio completo costuma custar entre **US$ 1,50 e US$ 4,00** em créditos — sem assinatura mensal.

### Camada 3 — Voz e Narração · Custo: R$ 0 (ou ~US$ 5–11/mês se clonar sua voz)
- **Narração PT-BR gratuita (já integrada aqui):** rode `python3 engine/gerar_voz.py` com **edge-tts** (`pt-BR-AntonioNeural`, `pt-BR-FranciscaNeural`, `pt-BR-ThalitaNeural`). Sai MP3 + legendas `.srt` prontas sem pagar nada.
- **Clonagem da sua própria voz (opcional):** quando quiser seu clone falando com a sua voz real, grave 2–5 minutos limpos em ambiente silencioso e use uma ferramenta de voz (ex.: ElevenLabs Starter) apenas nos meses em que estiver produzindo.

### Camada 4 — Montagem, Reels Animados e Explicativos de Site · Custo: R$ 0 extra
Tudo roda localmente com a sua IA (Claude Code, Codex/Antigravity ou Cursor) usando os motores já prontos neste repositório:
- **Sistema 1 (Montagem):** `python3 engine/montar_anuncio.py` (cortes de silêncio, zoom `1.0x/1.08x`, legendas da marca, `-14 LUFS`).
- **Sistema 2 (Reels Virais):** `python3 engine/gerar_reel_html.py` (ou integrado ao seu `criadores-studio` / `criadores-ia`).
- **Sistema 3 (Site → Vídeo 16:9 + 9:16):** `python3 engine/analisar_site.py` + `python3 engine/gerar_explicativo_html.py`.

---

## Checklist Anti-Desperdício de Créditos
1. Escreva e valide o roteiro primeiro com `/estrategista-anuncios` (frases curtas de 5–8s por bloco).
2. Aplique o Método 6C com `/diretor-6c-microgestos` antes de abrir qualquer gerador.
3. Aprove todos os keyframes estáticos primeiro (barato!).
4. Gere clipes curtos (5–8s) — vídeos longos de uma vez degradam rosto e desperdiçam saldo.
5. Nunca peça texto pequeno na tela para a IA de vídeo: aplique legendas e cards na montagem (`engine/montar_anuncio.py`).
