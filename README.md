# Criadores Studio — Seu Estúdio Pessoal de Anúncios & Vídeos com IA

Suíte pessoal **pronta para usar** no Claude Code, Codex, Antigravity e Cursor para você **criar seus próprios anúncios, avatares/clones realistas, Reels virais e vídeos explicativos de sites** — sem pagar mensalidades caras em plataformas intermediárias.

## Como usar no dia a dia (basta pedir em português)

| O que você quer criar | O que dizer para a IA | Skill / Motor acionado |
| :--- | :--- | :--- |
| **Anúncio completo do zero** (produto, serviço ou oferta sua) | *"Cria um anúncio para [meu produto/serviço]"* | `/estrategista-anuncios` → `/diretor-6c-microgestos` → `/sistema-montagem-ia` |
| **Montar um vídeo bruto** (gravado no celular, avatar ou clone) | *"Monta esse vídeo bruto como anúncio"* | `/sistema-montagem-ia` (`engine/montar_anuncio.py`) |
| **Criar um Reel animado do zero** em 1 frase | *"Cria um reel sobre [ideia] no estilo [estilo]"* | `/sistema-reels-virais` (`engine/gerar_reel_html.py` + `engine/gerar_voz.py`) |
| **Transformar um site em vídeo explicativo** (16:9 + 9:16) | *"Transforma o site [URL] em vídeo explicativo"* | `/sistema-site-para-video` (`engine/analisar_site.py` + `engine/gerar_explicativo_html.py`) |
| **Criar anúncios estáticos / carrosséis** para Feed e Stories | *"Cria 3 anúncios estáticos para [meu produto]"* | `/arquiteto-estaticos` |
| **Gerar só narração PT-BR + legendas** gratuitas | *"Gera narração desse roteiro"* | `engine/gerar_voz.py` (`edge-tts`) |

## O que tem dentro do seu Estúdio

### 1. Biblioteca Pessoal de Criação (`biblioteca/`)
- `biblioteca/formulas-copy-anuncios.md` — **10 fórmulas de copy de anúncios em vídeo + estrutura de página de oferta** para aplicar em qualquer projeto seu.
- `biblioteca/86-prompts-6c-prontos.md` — **86 prompts prontos (Método 6C + Microgestos)** para UGC, Clone, Voz em Off, Podcast, DualCast, Trends e Estáticos.
- `biblioteca/guia-pay-as-you-go.md` — Como gerar imagens, vídeos e clones direto nas fontes (fal.ai, Replicate, Google AI Studio, edge-tts) pagando só pelo que usar.
- `biblioteca/8-como-foi-feito.md` — 8 moldes passo a passo (Produto Físico, Serviço, Infoproduto, App/SaaS, Moda, DualCast, Reel Viral e Estático).

### 2. Painel Local de Trabalho (`studio/index.html`)
Abra `studio/index.html` no navegador para filtrar e copiar qualquer um dos **86 prompts 6C**, consultar as **10 fórmulas de copy** e gerar o comando exato para colar na sua IA com 1 clique.

### 3. Catálogos & Motores Executáveis (`config/` e `engine/`)
- `config/formatos-anuncio.json` — Os 8 formatos oficiais.
- `config/microgestos-biblioteca.json` — 60+ microgestos anti-plástico.
- `config/modelos-pay-as-you-go.json` — Stack econômico por saldo.
- `engine/montar_anuncio.py` — Cortes de silêncio, zoom dinâmico, legendas da marca e `-14 LUFS`.
- `engine/gerar_reel_html.py` — Gerador de Reels animados `9:16` com 6 estilos + exportação `.webm`.
- `engine/analisar_site.py` + `engine/gerar_explicativo_html.py` — URL → Vídeo Explicativo `16:9` e `9:16`.
- `engine/gerar_voz.py` — Narração neural PT-BR gratuita + `.srt`.

## Setup Inicial

```bash
bash sync-skills.sh
python3 engine/setup.py
```
