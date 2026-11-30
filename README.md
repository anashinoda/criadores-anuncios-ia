# Criadores Studio — Anúncios com IA (Sistema Completo)

Estúdio completo, **100% original e executável**, para criar anúncios que vendem com IA — sem mensalidades em intermediários, sem precisar aparecer na câmera toda semana e com **3 sistemas automatizados conectáveis ao Claude Code, Codex, Antigravity e Cursor**.

## O que vem neste repositório

### 1. Os 3 Agentes de Criação de Anúncios (Método 3 Passos)
| Skill | Comando | Função |
| :--- | :--- | :--- |
| **Orquestrador Mestre** | `/anuncios-studio` | Coordena o fluxo completo do produto ao MP4 final e escolhe entre os 8 formatos |
| **O Estrategista** | `/estrategista-anuncios` | Analisa oferta e cliente ideal → gera 3–5 ângulos de venda → ganchos de 3s → roteiro validado |
| **Diretor 6C + Microgestos** | `/diretor-6c-microgestos` | Aplica o método 6C + biblioteca de 60+ microgestos realistas (estilo celular, sem "cara de plástico") para Avatar, Clone, Podcast e DualCast |
| **Arquiteto de Estáticos** | `/arquiteto-estaticos` | Projeta anúncios estáticos e carrosséis para Meta Ads (Feed 4:5, 1:1 e Stories 9:16) com prompts e hierarquia de conversão |

### 2. Os 3 Sistemas Automatizados para sua IA
| Sistema | Skill | Motor Real (`engine/`) | O que faz |
| :--- | :--- | :--- | :--- |
| **Sistema 1 — Montagem com IA** | `/sistema-montagem-ia` | `engine/montar_anuncio.py` | Recebe vídeo bruto → corta silêncios → aplica ritmo de câmera (1.0x/1.08x) → legendas dinâmicas na cor da marca → normalização -14 LUFS → MP4 9:16 e 16:9 |
| **Sistema 2 — Reels Virais do Zero** | `/sistema-reels-virais` | Integrável ao `criadores-studio` / `criadores-ia` | De 1 ideia em frase única → roteiro → voz neural PT-BR → storyboard em 20+ estilos visuais → animação + som |
| **Sistema 3 — Site → Vídeo Explicativo** | `/sistema-site-para-video` | `engine/analisar_site.py` + `engine/gerar_explicativo_html.py` | Recebe uma URL → analisa proposta, paleta e diferenciais → gera roteiro de 30–40s + vídeo explicativo animado pronto em **16:9 e 9:16** |

### 3. Catálogos & Bibliotecas (`config/`)
- `config/formatos-anuncio.json` — Os 8 formatos oficiais (UGC Realista, Seu Clone, Voz em Off, Animados, Podcast, DualCast, Trends e Estáticos).
- `config/microgestos-biblioteca.json` — 60+ direções de microgestos, iluminação natural, câmera na mão e falhas intencionais para realismo de celular.
- `config/modelos-pay-as-you-go.json` — Guia transparente de modelos via saldo/API direta (pague só pelo que gerar, sem intermediários com assinatura).

### 4. Copywriting Completo & Landing Pages (`copy/` e `site/`)
- `copy/pagina-vendas-principal.md` — Copy completa de alta conversão (100% original, adaptada para **Criadores Studio**, sem promessas enganosas e respeitando o CDC).
- `copy/pagina-sistema-montagem.md`, `copy/pagina-sistema-reels.md`, `copy/pagina-sistema-site-video.md` — Copys dedicadas para cada sistema.
- `copy/anuncios-meta-hooks.md` — 12 roteiros de anúncios prontos para rodar na Meta Ads.
- `site/index.html` + 3 páginas dedicadas (`sistema-montagem.html`, `sistema-reels.html`, `sistema-site-video.html`) prontas para publicar na Vercel, Netlify ou Cloudflare Pages.

## Instalação Rápida

```bash
# 1. Sincronizar skills para Claude Code (.claude/skills) e Codex/Antigravity (.agents/skills)
bash sync-skills.sh

# 2. Verificar dependências locais (Python 3, FFmpeg, edge-tts opcional)
python3 engine/setup.py
```

## Compatibilidade
- **Claude Code**: lê `.claude/skills/` e `CLAUDE.md`
- **Codex / Antigravity / Cursor**: lê `.agents/skills/` e `AGENTS.md`
