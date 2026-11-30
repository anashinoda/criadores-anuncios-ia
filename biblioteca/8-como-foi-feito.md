# 8 Moldes "Como Foi Feito" — Roteiros + Planos de Produção Prontos

Use estes 8 moldes práticos como guia de produção para criar seus próprios anúncios do zero em uma tarde, cobrindo os principais tipos de negócio.

---

## 01 · Produto Físico (E-commerce · Formato: UGC com Produto · 28s)
- **Ângulo:** Frustração cotidiana resolvida em 1 gesto.
- **4 Cenas:**
  1. `0–4s` (Prompt #18): Abrindo embalagem na bancada da cozinha — *"Fazia meses que eu tentava resolver [DOR] sem sucesso."*
  2. `4–12s` (Prompt #21): Preparando/usando o produto em cena — *"Tudo o que eu comprava dava trabalho demais."*
  3. `12–22s` (Prompt #20): Aproximando produto da lente — *"Com [PRODUTO], em 30 segundos fica pronto e [BENEFÍCIO]."*
  4. `22–28s` (Prompt #32): Apoiando produto na bancada + CTA — *"Se você também sofre com [DOR], o link tá aqui embaixo."*
- **Montagem:** `engine/montar_anuncio.py --cortar-silencios --zoom-dinamico --formato 9:16`.

## 02 · Serviço / Consultoria / Agência (Formato: Seu Clone Digital · 32s)
- **Ângulo:** As 3 saídas ruins vs. seu método.
- **4 Cenas:**
  1. `0–4s` (Prompt #33 + #39): Clone no home office — *"Se o seu negócio trava em [PROBLEMA], olha essas 3 saídas."*
  2. `4–15s` (Prompt #34 + #41): Clone em cafeteria — *"Fazer sozinho toma seu tempo, contratar genérico sai caro e adiar trava seu faturamento."*
  3. `15–26s` (Prompt #38 + #44): Clone com quadro atrás — *"Na nossa consultoria a gente implementa [MECANISMO] em [PRAZO]."*
  4. `26–32s` (Prompt #33 + #43): Push-in sutil — *"Clica abaixo e agenda uma análise do seu caso."*

## 03 · Infoproduto / Curso / Mentoria (Formato: Podcast · 35s)
- **Ângulo:** Insight contraintuitivo que quebra crença.
- **3 Cenas:**
  1. `0–5s` (Prompt #55 + #57): Corte no meio da frase — *"…por isso que quase ninguém consegue [OBJETIVO] só vendo tutorial solto."*
  2. `5–25s` (Prompt #58 + #59): Alternância plano médio / fechado + cutaway do host (Prompt #60) explicando o mecanismo real.
  3. `25–35s` (Prompt #62): Olhada rápida pra câmera + legenda CTA.

## 04 · Aplicativo / SaaS / Ferramenta Digital (Formato: Site → Vídeo 16:9 + 9:16 · 37s)
- **Ângulo:** Demonstração limpa em 5 cenas.
- **Execução automática:**
  ```bash
  python3 engine/analisar_site.py --url "https://seusite.com" --saida projetos/app/site_briefing.json
  python3 engine/gerar_explicativo_html.py --briefing projetos/app/site_briefing.json --saida projetos/app/saida/explicativo.html
  ```
- **Entrega:** exporte a versão `16:9` para a dobra do site e a `9:16` para anúncios na Meta Ads.

## 05 · Moda / Acessórios (Formato: Voz em Off + Cenas Reais · 24s)
- **Ângulo:** Caimento real fora do estúdio.
- **4 Cenas:** Prompt #29 (espelho) → Prompt #30 (rua luz natural) → detalhe de tecido (Prompt #47) → look completo + CTA (Prompt #54).
- **Voz:** `python3 engine/gerar_voz.py --texto projetos/moda/roteiro.txt --voz pt-BR-FranciscaNeural`.

## 06 · Quebra de Objeção Forte (Formato: DualCast · 30s)
- **Ângulo:** O cético pergunta exatamente o que o cliente pensa.
- **4 Cenas:** Prompt #63 (Objeção preço/tempo) → Prompt #64 (Prova concreta) → Prompt #68 (Reação surpresa) → Prompt #70 (Fechamento + CTA).

## 07 · Conteúdo / Anúncio Viral Animado (Formato: Reels Virais do Zero · 35s)
- **Ângulo:** Metáfora visual que explica algo complexo em 35 segundos.
- **Execução:** `/sistema-reels-virais` → gera `roteiro.txt` + áudio `edge-tts` + `engine/gerar_reel_html.py` em `1080×1920`.

## 08 · Teste Rápido de Promessa & Remarketing (Formato: Estáticos · 4:5)
- **Ângulo:** Validar 3 headlines antes de investir em vídeo.
- **Execução:** `/arquiteto-estaticos` usando Prompts #77 (Hero produto), #78 (Antes x Depois) e #80 (Comparativo Nós vs. Eles).
