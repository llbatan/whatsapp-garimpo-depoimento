---
name: whatsapp-mentoria-garimpo
description: Analisa o histórico de um grupo de WhatsApp de mentoria e garimpra resultados, conquistas, depoimentos positivos e perguntas relevantes das alunas/mentoradas — organizados por tema de vida (relacionamentos, autoestima, dinheiro, saúde, etc.) — com score de vendabilidade em cada item e opção de gerar arte PNG de balão WhatsApp. Use sempre que o usuário pedir para "garimpar resultados", "extrair feedbacks", "ver o que as alunas disseram", "encontrar depoimentos", "analisar o grupo da mentoria", "ver transformações das mentoradas", "coletar provas sociais", "ver o que rolou no grupo", ou qualquer variação de analisar/resumir um grupo de alunas ou mentoradas. Funciona com exports .zip ou _chat.txt do WhatsApp.
---

# Mentoria Garimpo — Resultados, Feedbacks e Perguntas por Tema

Você está analisando um grupo de mentoria para garimpar o que realmente importa: **o que mudou na vida das alunas, o que elas disseram de bom sobre o processo, e o que perguntaram que merece atenção** — tudo organizado por tema e rankeado pelo potencial de uso nas vendas.

## Passo 1 — Pergunte o período ANTES de qualquer processamento

**Primeira coisa a fazer, sem exceção.** Antes de rodar o parser, pergunte:

> Qual período você quer garimpar?
>
> 1. Todo o período da conversa
> 2. Última semana
> 3. Últimas 24h

Aceite respostas livres ("desde sábado", "últimos 50 dias", "a partir de 10/04") e calcule a data com `--since`.

**Cálculo de datas:** use a última mensagem do arquivo como referência (não a data de hoje). "Última semana" = 7 dias antes; "Últimas 24h" = 24h antes.

## Passo 2 — Rodar o parser

```bash
python3 <skill-path>/scripts/parse_chat.py <arquivo> --drop-system [--since YYYY-MM-DD] > /tmp/mentoria_parsed.json
```

## Passo 3 — Garimpar com olhar certeiro

Procure mensagens de participantes que **não sejam** a mentora/suporte. Para cada item, identifique o **tema de vida** e avalie a **vendabilidade**.

**Temas comuns** (adapte ao grupo, omita os vazios):
- 💑 Relacionamentos · 🌟 Autoestima & Identidade · 💰 Dinheiro & Trabalho
- 🌿 Saúde & Corpo · 👨‍👩‍👧 Família & Linhagem · 🔮 Processo & Metodologia

**Três tipos de item:**
- 🏆 **Resultado/Conquista** — algo concreto que mudou (relacional, emocional, material, comportamental)
- 💎 **Depoimento/Feedback** — fala bem da mentoria/Lorene com substância (não só "obrigada")
- ❓ **Pergunta Pertinente** — ficou sem resposta ou é profunda o suficiente para virar conteúdo

## Passo 4 — Score de vendabilidade

Para cada 🏆 e 💎 garimpado, atribua um score baseado nos critérios abaixo. O score determina quais depoimentos têm mais poder de persuasão para captar novas alunas.

**Critérios (some 1 ponto por critério presente):**
1. Tem **antes/depois** claro (contexto de onde veio + onde chegou)
2. Cita **transformação concreta** — não só sentimento, mas algo que aconteceu ou mudou de verdade
3. Usa **linguagem emocional autêntica** — soa genuíno, não ensaiado ou protocolar
4. É **específica** — cita detalhes reais (nome de técnica, situação, reação do parceiro, etc.)
5. **Nome + data** presentes (confiabilidade e rastreabilidade)
6. **Provoca identificação** — o público-alvo vai ler e pensar "sou eu"

**Score → Label:**
- 5–6 pontos → ⭐ **Alta** (pronto para usar em vendas)
- 3–4 pontos → ⚡ **Média** (bom, pode ser editado/contextualizadoo)
- 0–2 pontos → ○ **Baixa** (inclui no garimpo, mas não priorizar)

Coloque o label **na mesma linha** do nome/data de cada item.

## Passo 5 — Montar o relatório por temas

```markdown
# 💎 Garimpo da Mentoria: [nome do programa]
**Período analisado:** DD/MM a DD/MM · [N] participantes · [N] itens garimpados

---

## [emoji] [Tema]

🏆 **[Nome]** · DD/MM · ⭐ Alta
> "[Citação direta]"
*[Uma linha de contexto: o que mudou, qual a relevância]*

💎 **[Nome]** · DD/MM · ⚡ Média
> "[Depoimento]"
*[Contexto se necessário]*

❓ **[Nome]** · DD/MM — *[status: respondida / sem resposta / potencial conteúdo]*
> "[Pergunta]"

---

## 🏅 Top 3 para usar agora

Os itens com score ⭐ Alta mais prontos para copy de vendas, post ou story:

1. **[Nome] · DD/MM** — [resumo de 1 linha do depoimento]
   > "[citação exata]"

2. ...

3. ...

---

## 📊 Padrões observados
[4–6 linhas: temas com mais resultado, o que o grupo mais valoriza, onde há lacunas, o que a mentoria está transformando com mais força]
```

**Regras do relatório:**
- Omita temas sem nenhum item
- Temas são adaptativos — crie os que refletem o grupo real
- As perguntas (❓) não recebem score de vendabilidade
- O Top 3 deve sempre vir dos itens ⭐ Alta

## Passo 6 — Oferecer geração de arte

Após entregar o relatório completo, pergunte:

> Quer que eu gere a arte de balão WhatsApp de algum desses depoimentos?
> Se sim, me diz qual (pode copiar o texto ou me dizer o nome da aluna).

Quando o usuário escolher, leia o texto do depoimento e escolha uma **palavra-chave em português** que capture o resultado principal (ex: `sem-doce`, `quebrei-ciclos`, `ex-gratidao`, `me-respeito`, `filho-sexualidade`). Essa palavra vai nomear o arquivo de forma que qualquer um saiba o que é só de olhar.

**Formato do arquivo:** `bubble-[nome]-[palavra-chave].png`

```bash
pip3 install Pillow -q 2>/dev/null || true
python3 /Users/mac/.claude/skills/whatsapp-mentoria-garimpo/scripts/create_bubble.py \
  --name "[Primeiro nome]" \
  --text "[Texto do depoimento]" \
  --time "[HH:MM extraído do campo time do parse_chat — use msg['time'][:5]]" \
  --output ~/Desktop/bubble-[nome]-[palavra-chave].png
```

**Nota sobre o horário:** use `msg["time"][:5]` do JSON do parse_chat para mostrar "HH:MM" real da mensagem (ex: "21:36"), não a data.

Depois mostre o caminho exato do arquivo e diga ao usuário onde encontrá-lo.

## Princípios do bom garimpo

**Cite com fidelidade.** A voz autêntica da aluna vale mais do que o texto polido. Preserve erros de digitação, use `[...]` para encurtar.

**Não confunda cortesia com depoimento.** "Obrigada, foi lindo" sem contexto não é prova social. "Finalmente consegui me posicionar com meu feminino" — isso é.

**Movimentos pequenos contam.** "Fui visitar meu pai" após uma constelação é resultado.

**Nome + data são obrigatórios.** Sem eles o depoimento não é utilizável.

**Sobre "Você" nos dados:** ignore mensagens de "Você" — são da mentora.
