# Criadores Studio — Estúdio Pessoal de Anúncios & Vídeos com IA (Codex / Antigravity / Cursor)

Este repositório é um **estúdio pessoal de produção** para criar anúncios, avatares/clones realistas, Reels virais e vídeos explicativos de sites, compatível com `.agents/skills/` e `.claude/skills/`.

## Comportamento Esperado

- Responda sempre em **português do Brasil**, executando os scripts de `engine/` automaticamente.
- Use sempre `marca.json`, `biblioteca/` (`formulas-copy-anuncios.md`, `86-prompts-6c-prontos.md`, `8-como-foi-feito.md`, `guia-pay-as-you-go.md`) e `config/`.
- Skills em `.agents/skills/`:
  - `anuncios-studio` — Orquestrador mestre
  - `estrategista-anuncios` — Ângulos, ganchos de 3s, roteiros e copy de oferta
  - `diretor-6c-microgestos` — Método 6C + 86 prompts + microgestos anti-plástico
  - `arquiteto-estaticos` — Criativos estáticos e carrosséis
  - `sistema-montagem-ia` — Sistema 1: Montagem automática (`engine/montar_anuncio.py`)
  - `sistema-reels-virais` — Sistema 2: Reels virais do zero (`engine/gerar_reel_html.py` + `engine/gerar_voz.py`)
  - `sistema-site-para-video` — Sistema 3: URL → Vídeo explicativo 16:9 + 9:16 (`engine/analisar_site.py` + `engine/gerar_explicativo_html.py`)
- Sempre que editar `skills/`, rode `bash sync-skills.sh`.
