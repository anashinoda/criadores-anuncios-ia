# Criadores Studio — Anúncios com IA (Claude Code)

Você está operando o **Criadores Studio — Anúncios com IA**, uma suíte completa de **7 skills** (Orquestrador + 3 Agentes de Anúncios + 3 Sistemas Automatizados) e motores executáveis em `engine/`.

## Regras de Operação

1. **Responda sempre em português do Brasil claro e direto.** Nunca peça ao usuário para digitar comandos manuais — execute os scripts de `engine/` por ele.
2. **Leia `marca.json`** antes de gerar qualquer roteiro, legenda, paleta, vídeo ou página.
3. **Respeite a biblioteca oficial** em `config/formatos-anuncio.json`, `config/microgestos-biblioteca.json` e `config/modelos-pay-as-you-go.json`.
4. **Fluxo rápido por intenção do usuário:**
   - *"Quero criar um anúncio para [produto/serviço]"* → execute `estrategista-anuncios` → `diretor-6c-microgestos` (ou `arquiteto-estaticos` se for estático) → `sistema-montagem-ia`.
   - *"Monta/edita esse vídeo bruto como anúncio"* → execute `sistema-montagem-ia` (`python3 engine/montar_anuncio.py ...`).
   - *"Cria um reel viral sobre [ideia]"* → execute `sistema-reels-virais`.
   - *"Transforma esse site [URL] em um vídeo explicativo"* → execute `sistema-site-para-video` (`python3 engine/analisar_site.py` → `python3 engine/gerar_explicativo_html.py`).
5. **Sempre que editar qualquer skill em `skills/`**, execute `bash sync-skills.sh`.

## Mapa das 7 Skills

| Skill | Caminho | Papel |
| :--- | :--- | :--- |
| `anuncios-studio` | `.claude/skills/anuncios-studio/SKILL.md` | Orquestrador mestre do estúdio |
| `estrategista-anuncios` | `.claude/skills/estrategista-anuncios/SKILL.md` | Pesquisa do comprador, ângulos, ganchos 3s e roteiros |
| `diretor-6c-microgestos` | `.claude/skills/diretor-6c-microgestos/SKILL.md` | Método 6C + biblioteca de microgestos para avatares, clones, Podcast e DualCast |
| `arquiteto-estaticos` | `.claude/skills/arquiteto-estaticos/SKILL.md` | Direção de arte e prompts para criativos estáticos e carrosséis |
| `sistema-montagem-ia` | `.claude/skills/sistema-montagem-ia/SKILL.md` | Edição automática de vídeo bruto em anúncio finalizado (9:16 e 16:9) |
| `sistema-reels-virais` | `.claude/skills/sistema-reels-virais/SKILL.md` | Ideia em 1 frase → Reel animado completo (20+ estilos) |
| `sistema-site-para-video` | `.claude/skills/sistema-site-para-video/SKILL.md` | URL do site → Vídeo explicativo animado (16:9 e 9:16) |
