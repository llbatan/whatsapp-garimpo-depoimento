# 🔍 whatsapp-mentoria-garimpo

A **Claude Code skill** that analyzes WhatsApp group exports from coaching/mentorship programs and surfaces the best testimonials, results, and insights — ranked by sales potential, organized by life theme.

![WhatsApp](https://img.shields.io/badge/input-WhatsApp%20Export-25D366?style=flat-square&logo=whatsapp)
![Python](https://img.shields.io/badge/requires-Python%203%20%2B%20Pillow-3776AB?style=flat-square&logo=python)
![Claude Skill](https://img.shields.io/badge/Claude-Skill-orange?style=flat-square)

## What it does

Point Claude at a WhatsApp group `.zip` or `_chat.txt` export and it will:

1. **Parse the full conversation** using the bundled `parse_chat.py` script
2. **Filter by time period** — full history, last 7 days, last 24h, or a custom date range
3. **Identify and classify** every meaningful student message into:
   - 🏆 **Results/Achievements** — concrete changes in relationships, self-esteem, money, health, family
   - 💎 **Testimonials/Feedback** — genuine praise for the program with substance
   - ❓ **Relevant Questions** — unanswered questions or deep insights worth turning into content
4. **Score each item** on a 0–6 "salesability" scale based on before/after clarity, emotional authenticity, specificity, and social identification potential
5. **Generate a structured report** organized by life theme (relationships, self-esteem, money, health, family, methodology)
6. **Optionally generate WhatsApp bubble art** for any testimonial directly from the report

## Example report output

```
# 💎 Garimpo da Mentoria: Soul Feminina
Período: 21/01 a 20/04 · 34 participantes · 47 itens garimpados

## 💑 Relacionamentos

🏆 Karina · 15/03 · ⭐ Alta
> "Finalmente consegui me posicionar com meu ex sem entrar em colapso"
*Após 2 meses de processo, conseguiu encerrar o ciclo com firmeza e sem culpa*

💎 Andreia · 02/04 · ⭐ Alta
> "3 semanas sem comer doce. Isso nunca tinha acontecido na minha vida"
*Resultado físico direto após constelação sobre compulsão alimentar emocional*
```

## Trigger phrases

Use this skill when you say things like:

- "garimpa resultados do grupo"
- "extrai feedbacks das alunas"
- "o que as alunas disseram de bom?"
- "encontra depoimentos do grupo"
- "analisa o grupo da mentoria"
- "vê transformações das mentoradas"
- "coleta provas sociais"
- "o que rolou no grupo?"

Works with `.zip` exports (WhatsApp format) or raw `_chat.txt` files.

## Salesability scoring

Each testimonial gets scored 0–6 based on:

| Criterion | Points |
|-----------|--------|
| Clear before/after | +1 |
| Concrete transformation (not just feeling) | +1 |
| Authentic emotional language | +1 |
| Specific details (technique, situation, reaction) | +1 |
| Name + date present | +1 |
| Triggers identification in target audience | +1 |

**⭐ Alta (5–6):** ready to use in sales copy  
**⚡ Média (3–4):** good, can be edited  
**○ Baixa (0–2):** log but don't prioritize

## Bundled scripts

### `parse_chat.py`

Parses WhatsApp export files into structured JSON:

```bash
python3 scripts/parse_chat.py path/to/_chat.txt --drop-system [--since YYYY-MM-DD] [--until YYYY-MM-DD]
```

Output fields per message: `date`, `time`, `author`, `text`, `edited`, `media`.

### `create_bubble.py`

Generates dark-mode WhatsApp bubble PNG images from any testimonial:

```bash
python3 scripts/create_bubble.py \
  --name "Karina" \
  --text "Finalmente quebrei os ciclos que me prendiam." \
  --time "21:36" \
  --output ~/Desktop/bubble-karina-quebrei-ciclos.png
```

Features:
- WhatsApp dark mode color palette
- 8-color name system (deterministic, same as WhatsApp)
- Auto-sizing bubble
- Avatar with sender initial

## Requirements

- **Claude Code** (claude.ai/code)
- **Python 3** with **Pillow** (`pip3 install Pillow`)

Pillow is installed automatically if missing.

## Installation

```bash
git clone https://github.com/llbatan/whatsapp-mentoria-garimpo ~/.claude/skills/whatsapp-mentoria-garimpo
```

## Usage

Export your WhatsApp group (Android or iOS), then:

> "@/Downloads/_chat.txt /whatsapp-mentoria-garimpo me garimpa essa conversa — últimos 90 dias"

Claude will ask your preferred time period, parse the file, and deliver a complete report with scored testimonials, organized by theme, with a Top 3 ready for immediate use.

## License

MIT — use freely, attribution appreciated.

---

*Built for coaches, mentors, and course creators who want to turn months of group conversations into powerful social proof — automatically.*
