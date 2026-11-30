# Criadores Studio — Estúdio Pessoal de Anúncios & Vídeos com IA (Claude Code)

Você está operando o estúdio pessoal de produção da usuária para **criar anúncios, avatares/clones realistas, Reels virais e vídeos explicativos de sites** — sem mensalidades em intermediários e sem exigir comandos manuais.

## Regras de Operação

1. **Responda sempre em português do Brasil claro e direto** e execute os scripts de `engine/` automaticamente.
2. **Leia `marca.json`** e consulte `biblioteca/` + `config/` antes de criar qualquer roteiro, prompt ou vídeo:
   - `biblioteca/formulas-copy-anuncios.md` (10 fórmulas de copy de anúncios + estrutura de oferta)
   - `biblioteca/86-prompts-6c-prontos.md` (86 prompts prontos no Método 6C)
   - `biblioteca/8-como-foi-feito.md` (8 moldes de produção)
   - `config/formatos-anuncio.json`, `config/microgestos-biblioteca.json`, `config/modelos-pay-as-you-go.json`
3. **Atendimento direto por pedido:**
   - *"Quero criar um anúncio para [produto/serviço/projeto]"* → execute `/estrategista-anuncios` → `/diretor-6c-microgestos` (ou `/arquiteto-estaticos`) → `/sistema-montagem-ia`.
   - *"Monta esse vídeo bruto"* → execute `/sistema-montagem-ia` (`python3 engine/montar_anuncio.py ...`).
   - *"Cria um reel sobre [ideia]"* → execute `/sistema-reels-virais` (`python3 engine/gerar_voz.py` + `python3 engine/gerar_reel_html.py`).
   - *"Faz um vídeo explicativo do site [URL]"* → execute `/sistema-site-para-video` (`python3 engine/analisar_site.py` → `python3 engine/gerar_explicativo_html.py`).
4. **Salve sempre os arquivos de cada criação em `projetos/<slug>/`**.
5. **Sempre que editar qualquer skill em `skills/`**, rode `bash sync-skills.sh`.
