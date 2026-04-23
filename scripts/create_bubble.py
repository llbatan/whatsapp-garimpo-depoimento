#!/usr/bin/env python3
"""
create_bubble.py — Gera arte de balão de WhatsApp estilo dark mode.

Uso:
    python3 create_bubble.py --name "Laura" --text "mensagem aqui" --time "14:21" --output saida.png
"""

import argparse
import os
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillow não instalado. Execute: pip3 install Pillow")
    sys.exit(1)

# ── Paleta WhatsApp Dark Mode ─────────────────────────────────────────────────
BG_COLOR     = "#111B21"
BUBBLE_COLOR = "#202C33"
TEXT_COLOR   = "#FFFFFF"
TIME_COLOR   = "#8696A0"
AVATAR_TXT   = "#FFFFFF"

# Paleta de cores para nomes — igual ao WhatsApp real (atribui por participante)
# Baseado nas cores reais do WhatsApp dark mode para nomes em grupos
NAME_COLORS = [
    "#00A884",  # teal/verde    (padrão WhatsApp)
    "#53BDEB",  # azul claro
    "#CF9FFF",  # lilás/roxo
    "#FC5C65",  # vermelho/coral
    "#FFA500",  # laranja/âmbar
    "#2ECC71",  # verde limão
    "#FFD700",  # amarelo/dourado
    "#FF6EB4",  # rosa/pink
]

def name_color(name: str) -> str:
    """Retorna a cor do nome de forma determinística — mesmo nome, sempre mesma cor."""
    return NAME_COLORS[hash(name) % len(NAME_COLORS)]

def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def load_font(size, bold=False):
    candidates = (
        [
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold else
        [
            "/System/Library/Fonts/Helvetica.ttc",
            "/Library/Fonts/Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (IOError, OSError):
            continue
    # fallback sem escala — melhor do que travar
    return ImageFont.load_default()

def wrap(text, font, max_w, draw):
    """Quebra texto preservando parágrafos (\n) e depois palavras."""
    result = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            result.append("")
            continue
        current = []
        for word in words:
            trial = " ".join(current + [word])
            w = draw.textbbox((0, 0), trial, font=font)[2]
            if w <= max_w:
                current.append(word)
            else:
                if current:
                    result.append(" ".join(current))
                current = [word]
        if current:
            result.append(" ".join(current))
    return result or [""]

def rounded_rect(draw, xy, r, fill):
    x1, y1, x2, y2 = xy
    draw.rectangle([x1 + r, y1, x2 - r, y2], fill=fill)
    draw.rectangle([x1, y1 + r, x2, y2 - r], fill=fill)
    for cx, cy in [(x1, y1), (x2 - 2*r, y1), (x1, y2 - 2*r), (x2 - 2*r, y2 - 2*r)]:
        draw.ellipse([cx, cy, cx + 2*r, cy + 2*r], fill=fill)

def create_bubble(name, text, time_str, output_path):
    # ── Constantes de layout ──────────────────────────────────────────────────
    PAD_OUT     = 24    # margem externa da imagem
    AV_SIZE     = 44    # diâmetro do avatar
    AV_GAP      = 10    # espaço avatar → balão
    BMAX_W      = 500   # largura máxima do balão
    BP_H        = 16    # padding horizontal interno do balão
    BP_V        = 12    # padding vertical interno do balão
    RADIUS      = 14    # raio dos cantos do balão
    LINE_SP     = 5     # espaço extra entre linhas

    # ── Fontes ────────────────────────────────────────────────────────────────
    fn_name   = load_font(15, bold=True)
    fn_text   = load_font(17)
    fn_time   = load_font(12)
    fn_avatar = load_font(20, bold=True)

    # ── Medições (imagem temporária) ─────────────────────────────────────────
    tmp = Image.new("RGB", (2000, 2000))
    d   = ImageDraw.Draw(tmp)

    text_max_w = BMAX_W - BP_H * 2
    lines = wrap(text, fn_text, text_max_w, d)

    def tw(t, font):  # text width
        return d.textbbox((0, 0), t, font=font)[2]
    def th(t, font):  # text height
        b = d.textbbox((0, 0), t, font=font)
        return b[3] - b[1]

    name_w  = tw(name,     fn_name)
    name_h  = th(name,     fn_name)
    time_w  = tw(time_str, fn_time)
    time_h  = th(time_str, fn_time)

    line_h   = max((th(l, fn_text) for l in lines), default=20)
    text_h   = len(lines) * line_h + max(0, len(lines) - 1) * LINE_SP
    max_lw   = max((tw(l, fn_text) for l in lines), default=0)

    # Largura do balão: cabe o nome, o texto e o horário
    bubble_w = min(BMAX_W, max(name_w, max_lw, time_w) + BP_H * 2)
    bubble_w = max(bubble_w, 220)

    # Altura do balão
    bubble_h = BP_V + name_h + 8 + text_h + 8 + time_h + BP_V

    # ── Dimensões da imagem ───────────────────────────────────────────────────
    img_w = PAD_OUT + AV_SIZE + AV_GAP + bubble_w + PAD_OUT
    img_h = PAD_OUT + max(AV_SIZE, bubble_h) + PAD_OUT

    img  = Image.new("RGB", (img_w, img_h), hex_rgb(BG_COLOR))
    draw = ImageDraw.Draw(img)

    # ── Posições ──────────────────────────────────────────────────────────────
    av_x = PAD_OUT
    av_y = img_h - PAD_OUT - AV_SIZE       # avatar fica na base

    bx  = PAD_OUT + AV_SIZE + AV_GAP       # balão esquerda
    by  = PAD_OUT                           # balão topo
    bx2 = bx + bubble_w
    by2 = by + bubble_h

    # Cor do nome derivada do nome (determinística, como o WhatsApp faz)
    _name_color = name_color(name)

    # ── Desenhar balão ────────────────────────────────────────────────────────
    rounded_rect(draw, (bx, by, bx2, by2), RADIUS, hex_rgb(BUBBLE_COLOR))

    # Cauda do balão (triângulo pequeno apontando para o avatar)
    tx, ty = bx, av_y + 6
    draw.polygon([(tx, ty), (tx - 9, ty + 11), (tx, ty + 20)],
                 fill=hex_rgb(BUBBLE_COLOR))

    # ── Desenhar avatar ───────────────────────────────────────────────────────
    draw.ellipse([av_x, av_y, av_x + AV_SIZE, av_y + AV_SIZE],
                 fill=hex_rgb(_name_color))
    initial = name[0].upper()
    iw = draw.textbbox((0, 0), initial, font=fn_avatar)[2]
    ih = draw.textbbox((0, 0), initial, font=fn_avatar)[3] - \
         draw.textbbox((0, 0), initial, font=fn_avatar)[1]
    draw.text(
        (av_x + (AV_SIZE - iw) // 2, av_y + (AV_SIZE - ih) // 2 - 2),
        initial, font=fn_avatar, fill=hex_rgb(AVATAR_TXT)
    )

    # ── Conteúdo do balão ─────────────────────────────────────────────────────
    cx = bx + BP_H
    cy = by + BP_V

    # Nome (cor derivada do nome, como o WhatsApp faz)
    draw.text((cx, cy), name, font=fn_name, fill=hex_rgb(_name_color))
    cy += name_h + 8

    # Texto (linhas)
    for line in lines:
        draw.text((cx, cy), line, font=fn_text, fill=hex_rgb(TEXT_COLOR))
        cy += line_h + LINE_SP

    # Horário (canto inferior direito)
    draw.text(
        (bx2 - BP_H - time_w, by2 - BP_V - time_h),
        time_str, font=fn_time, fill=hex_rgb(TIME_COLOR)
    )

    img.save(output_path, "PNG")
    print(f"✅ Arte salva em: {output_path}")
    return output_path


def main():
    p = argparse.ArgumentParser(description="Balão WhatsApp dark mode em PNG")
    p.add_argument("--name",   required=True, help="Primeiro nome da aluna")
    p.add_argument("--text",   required=True, help="Texto da mensagem")
    p.add_argument("--time",   default="",    help="Horário ex: 14:21")
    p.add_argument("--output", default=str(Path.home() / "Desktop" / "bubble.png"), help="Arquivo PNG de saída")
    args = p.parse_args()
    create_bubble(args.name, args.text, args.time, args.output)

if __name__ == "__main__":
    main()
