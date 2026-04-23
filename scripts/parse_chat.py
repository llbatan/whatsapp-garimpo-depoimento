#!/usr/bin/env python3
"""
Parser de exportação de grupo de WhatsApp.

Aceita .zip (formato oficial do export do WhatsApp) ou _chat.txt direto.
Produz JSON estruturado com mensagens, autores, datas, links e estatísticas
para que o modelo consiga raciocinar em cima de dados limpos sem precisar
parsear o arquivo bruto no contexto.

Uso:
    python parse_chat.py <caminho-zip-ou-txt> [--since YYYY-MM-DD] [--until YYYY-MM-DD]

Saída: JSON no stdout.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path
from typing import Optional

LINE_RE = re.compile(
    r"^\u200e?\[(\d{2})/(\d{2})/(\d{4}),\s(\d{2}):(\d{2}):(\d{2})\]\s([^:]+?):\s?(.*)$"
)
URL_RE = re.compile(r"https?://\S+")

SYSTEM_MARKERS = [
    "criou o grupo",
    "adicionou você",
    "mudou a imagem do grupo",
    "mudou o nome do grupo",
    "mudou a descrição do grupo",
    "agora é um admin",
    "fixou uma mensagem",
    "As mensagens e ligações são protegidas",
    "Mensagem apagada",
    "entrou usando",
    "saiu",
    "foi adicionado",
    "foi removido",
]

MEDIA_MARKERS = {
    "imagem ocultada": "image",
    "vídeo omitido": "video",
    "áudio ocultado": "audio",
    "figurinha omitida": "sticker",
    "documento omitido": "document",
    "GIF omitido": "gif",
    "sticker omitted": "sticker",
    "image omitted": "image",
    "video omitted": "video",
    "audio omitted": "audio",
    "document omitted": "document",
}


def read_chat(path: Path) -> str:
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as zf:
            txt_names = [n for n in zf.namelist() if n.endswith(".txt")]
            if not txt_names:
                raise SystemExit(f"Nenhum .txt encontrado em {path}")
            txt_names.sort(key=lambda n: (0 if "_chat" in n else 1, len(n)))
            with zf.open(txt_names[0]) as f:
                return f.read().decode("utf-8", errors="replace")
    return path.read_text(encoding="utf-8", errors="replace")


def parse(text: str):
    messages = []
    current = None
    for raw_line in text.splitlines():
        line = raw_line.lstrip("\ufeff")
        m = LINE_RE.match(line)
        if m:
            if current:
                messages.append(current)
            dd, mm, yyyy, hh, mi, ss, author, body = m.groups()
            body_clean = body.replace("\u200e", "").strip()
            current = {
                "datetime": f"{yyyy}-{mm}-{dd}T{hh}:{mi}:{ss}",
                "date": f"{yyyy}-{mm}-{dd}",
                "time": f"{hh}:{mi}:{ss}",
                "author": author.replace("\u200e", "").strip(),
                "text": body_clean,
            }
        else:
            if current is not None:
                current["text"] = (current["text"] + "\n" + line).strip()
    if current:
        messages.append(current)
    return messages


def classify(msg: dict) -> dict:
    text = msg["text"]
    msg["edited"] = "<Mensagem editada>" in text or "<This message was edited>" in text
    msg["is_system"] = any(marker in text for marker in SYSTEM_MARKERS)
    media_kinds = [kind for marker, kind in MEDIA_MARKERS.items() if marker in text]
    msg["media"] = media_kinds[0] if media_kinds else None
    msg["urls"] = URL_RE.findall(text)
    msg["is_text"] = not msg["is_system"] and not msg["media"]
    return msg


def in_range(msg: dict, since: Optional[str], until: Optional[str]) -> bool:
    d = msg["date"]
    if since and d < since:
        return False
    if until and d > until:
        return False
    return True


def stats(messages: list[dict]) -> dict:
    authors = Counter(m["author"] for m in messages if not m["is_system"])
    media_counts = Counter(m["media"] for m in messages if m["media"])
    dates = [m["date"] for m in messages]
    urls = [u for m in messages for u in m["urls"]]
    return {
        "total_messages": len(messages),
        "text_messages": sum(1 for m in messages if m["is_text"]),
        "system_messages": sum(1 for m in messages if m["is_system"]),
        "media_messages": sum(1 for m in messages if m["media"]),
        "edited_messages": sum(1 for m in messages if m["edited"]),
        "per_author": dict(authors.most_common()),
        "per_media_type": dict(media_counts),
        "date_range": {"first": min(dates) if dates else None, "last": max(dates) if dates else None},
        "unique_urls": sorted(set(urls)),
        "url_count": len(urls),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path", help="Caminho do .zip ou .txt exportado do WhatsApp")
    ap.add_argument("--since", help="Filtrar mensagens a partir de YYYY-MM-DD")
    ap.add_argument("--until", help="Filtrar mensagens até YYYY-MM-DD")
    ap.add_argument("--drop-system", action="store_true", help="Remove mensagens de sistema da saída")
    args = ap.parse_args()

    path = Path(args.path).expanduser()
    if not path.exists():
        raise SystemExit(f"Arquivo não encontrado: {path}")

    text = read_chat(path)
    messages = [classify(m) for m in parse(text)]
    messages = [m for m in messages if in_range(m, args.since, args.until)]
    if args.drop_system:
        messages = [m for m in messages if not m["is_system"]]

    out = {
        "source": str(path),
        "filters": {"since": args.since, "until": args.until, "drop_system": args.drop_system},
        "stats": stats(messages),
        "messages": messages,
    }
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
