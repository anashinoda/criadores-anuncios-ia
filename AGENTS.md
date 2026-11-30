# Criadores Studio — Anúncios com IA (Codex / Antigravity / Cursor Protocol)

Este repositório contém o ecossistema completo **Criadores Studio — Anúncios com IA**, compatível com **Codex/Antigravity** (`.agents/skills/`) e **Claude Code** (`.claude/skills/`).

## Comportamento Esperado

- Responda sempre em **português do Brasil**, executando os scripts de `engine/` automaticamente.
- Leia `marca.json` e os catálogos em `config/` antes de criar roteiros, prompts, vídeos ou peças.
- Skills disponíveis em `.agents/skills/`:
  - `anuncios-studio` — Orquestrador mestre
  - `estrategista-anuncios` — Ângulos, ganchos de 3s e roteiros
  - `diretor-6c-microgestos` — Método 6C + microgestos realistas (Avatar, Clone, Podcast, DualCast)
  - `arquiteto-estaticos` — Criativos estáticos e carrosséis de alta conversão
  - `sistema-montagem-ia` — Sistema 1: Montagem automática de anúncios (`engine/montar_anuncio.py`)
  - `sistema-reels-virais` — Sistema 2: Reels virais do zero em 20+ estilos
  - `sistema-site-para-video` — Sistema 3: URL do site → vídeo explicativo 16:9 e 9:16 (`engine/analisar_site.py` + `engine/gerar_explicativo_html.py`)
- Sempre que editar qualquer arquivo em `skills/`, rode `bash sync-skills.sh`.
