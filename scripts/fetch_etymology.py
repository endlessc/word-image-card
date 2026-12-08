#!/usr/bin/env python3
"""Fetch verified etymology & IPA using a single Wiktionary API call per word.

Usage:
  python3 fetch_etymology.py hold
  python3 fetch_etymology.py hold through resilient
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.parse
import urllib.request


USER_AGENT = "WordImageCardSkill/1.0 (https://github.com/local/word-image-card; educational)"

LANG_NAMES = {
    "en": "English",
    "enm": "Middle English",
    "ang": "Old English",
    "non": "Old Norse",
    "de": "German",
    "nl": "Dutch",
    "la": "Latin",
    "fro": "Old French",
    "fr": "French",
    "grc": "Ancient Greek",
    "gem-pro": "Proto-Germanic",
    "gmw-pro": "Proto-West Germanic",
    "ine-pro": "PIE",
    "it": "Italian",
    "es": "Spanish",
    "da": "Danish",
    "sv": "Swedish",
    "got": "Gothic",
}


def fetch_json(url: str, timeout: int = 10) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def clean_wikitext(raw: str) -> str:
    """Convert common Wiktionary etymology templates into readable plain text."""
    text = raw
    # Remove HTML comments and refs
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S | re.I)
    text = re.sub(r"<ref[^/]*/>", "", text, flags=re.I)

    # Drop verbose tree/column helpers
    text = re.sub(r"\{\{(?:etymon|root|col-top|col-bottom|rel-top|rel-bottom|PIE root)[^}]*\}\}", "", text)

    def _fmt_tpl(match: re.Match[str]) -> str:
        inner = match.group(1)
        parts = [p.strip() for p in inner.split("|")]
        if not parts:
            return ""
        name = parts[0].lower()
        positional = [p for p in parts[1:] if "=" not in p]
        named = dict(p.split("=", 1) for p in parts[1:] if "=" in p)

        if name in ("inh", "inh+", "der", "der+", "bor", "bor+", "lbor", "ubor", "cog", "ncog", "m", "m+", "l"):
            # inh/der/bor have [target_lang, src_lang, term, alt, gloss]; cog/m/l have [lang, term, alt, gloss]
            offset = 1 if name in ("inh", "inh+", "der", "der+", "bor", "bor+", "lbor", "ubor") else 0
            lang_code = positional[offset] if len(positional) > offset else ""
            term = positional[offset + 1] if len(positional) > offset + 1 else ""
            gloss = named.get("t") or named.get("gloss") or (positional[offset + 3] if len(positional) > offset + 3 else "")
            lang_label = LANG_NAMES.get(lang_code, lang_code)
            pieces = [p for p in (lang_label if name != "m" else "", term) if p]
            out = " ".join(pieces)
            if gloss:
                out += f" (“{gloss}”)"
            return out

        if name in ("doublet", "piecewise doublet"):
            words = [p for p in positional[1:] if p]
            return "Doublet of " + ", ".join(words) if words else ""

        if name in ("af", "affix", "suf", "suffix", "pre", "prefix", "com", "compound"):
            parts_clean = [p for p in positional[1:] if p]
            return " + ".join(parts_clean)

        if name in ("gloss", "q", "qual", "qualifier"):
            return f"({', '.join(positional)})" if positional else ""

        if name == "w":
            return positional[-1] if positional else ""

        return ""

    # Apply template replacement iteratively for simple nesting
    for _ in range(3):
        next_text = re.sub(r"\{\{([^{}]+)\}\}", _fmt_tpl, text)
        if next_text == text:
            break
        text = next_text

    # Wiki links [[target|label]] or [[word]]
    text = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = text.replace("'''", "").replace("''", "")

    # Collapse whitespace & drop empty bullet lines
    lines = []
    for line in text.splitlines():
        s = re.sub(r"\s+", " ", line).strip()
        if not s or s in ("*", ":", ";", "."):
            continue
        if s.startswith("*") and len(s) < 5:
            continue
        lines.append(s)
    return "\n".join(lines)


def extract_english_block(wikitext: str) -> str:
    m = re.search(r"(?:^|\n)==\s*English\s*==\n(.*?)(?=\n==[^=]|$)", wikitext, flags=re.S)
    return m.group(1) if m else ""


def extract_ipa(en_block: str) -> list[str]:
    ipas: list[str] = []
    for m in re.finditer(r"\{\{IPA\|en\|([^}]+)\}\}", en_block):
        for part in m.group(1).split("|"):
            part = part.strip()
            if part.startswith("/") and part.endswith("/") and part not in ipas:
                ipas.append(part)
            if len(ipas) >= 3:
                return ipas
    return ipas


def extract_etymologies(en_block: str) -> list[str]:
    entries: list[str] = []
    pattern = re.compile(r"(?:^|\n)={3,4}\s*Etymology[^\n=]*={3,4}\n(.*?)(?=\n={3,4}[^=]|$)", re.S)
    for m in pattern.finditer(en_block):
        cleaned = clean_wikitext(m.group(1))
        # Keep only prose lines + up to 4 cognate lines
        prose_lines = [ln for ln in cleaned.splitlines() if not ln.startswith("*")]
        cog_lines = [ln.lstrip("* ").strip() for ln in cleaned.splitlines() if ln.startswith("*")][:4]
        block = " ".join(prose_lines[:3]).strip()
        if cog_lines:
            block = (block + "\nCognates: " + ", ".join(cog_lines)).strip()
        if block:
            entries.append(block[:700])
        if len(entries) >= 2:
            break
    return entries


def lookup_word(word: str) -> dict:
    slug = urllib.parse.quote(word.strip().lower())
    url = f"https://en.wiktionary.org/w/api.php?action=parse&page={slug}&prop=wikitext&format=json"
    try:
        data = fetch_json(url)
    except Exception as e:
        return {"word": word, "ok": False, "error": str(e)}

    if "error" in data:
        return {"word": word, "ok": False, "error": data["error"].get("info", "Not found")}

    wt = data.get("parse", {}).get("wikitext", {}).get("*", "")
    en_block = extract_english_block(wt)
    if not en_block:
        return {"word": word, "ok": False, "error": "No English section on Wiktionary"}

    return {
        "word": word,
        "ok": True,
        "url": f"https://en.wiktionary.org/wiki/{slug}#English",
        "ipa": extract_ipa(en_block),
        "etymologies": extract_etymologies(en_block),
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 fetch_etymology.py <word1> [word2 ...]", file=sys.stderr)
        return 1

    words = sys.argv[1:]
    for i, word in enumerate(words):
        if i > 0:
            time.sleep(0.5)
        res = lookup_word(word)
        print(f"=== {res['word']} ===")
        if not res["ok"]:
            print(f"Lookup failed ({res['error']}). Do not guess obscure etymology.\n")
            continue
        print(f"Source: {res['url']}")
        print(f"IPA: {', '.join(res['ipa']) if res['ipa'] else '(not listed)'}")
        if res["etymologies"]:
            for idx, entry in enumerate(res["etymologies"], 1):
                print(f"[Etymology {idx}] {entry}\n")
        else:
            print("No explicit Etymology section listed.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
