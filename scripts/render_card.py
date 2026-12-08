#!/usr/bin/env python3
"""Render 一词一境 cognitive-linguistics English word cards (HTML + PNG + Animated GIF/MP4 + Markdown + Anki TSV).

Usage:
  python3 render_card.py card.json --out-dir ./output/word-cards --png
  python3 render_card.py deck.json --out-dir ./output/word-cards --theme blueprint --png --gif --gif-scope both --markdown --anki
"""

from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
TEMPLATE_PATH = SKILL_DIR / "resources" / "card-template.html"

THEMES: dict[str, str] = {
    "paper": "#F5F2E9",
    "risograph": "#FAF8F3",
    "matcha": "#F5F7F1",
    "apricot": "#FFF9F2",
    "blueprint": "#13233B",
    "obsidian": "#17171A",
}

SVG_COLOR_MAP: dict[str, str] = {
    "#1e1d1b": "var(--svg-ink)",
    "#1d1c1a": "var(--svg-ink)",
    "#111111": "var(--svg-ink)",
    "#000000": "var(--svg-ink)",
    "black": "var(--svg-ink)",
    "#c93b2b": "var(--svg-accent)",
    "#c83e2b": "var(--svg-accent)",
    "#5e5a52": "var(--svg-muted)",
    "#5a564f": "var(--svg-muted)",
    "#6e6a63": "var(--svg-muted)",
    "#f5f2e9": "var(--svg-bg)",
    "#f7f5ee": "var(--svg-bg)",
}


def tokenize_svg_colors(svg: str) -> str:
    """Replace canonical 3-color SVG hex values with theme-aware CSS variables."""
    def _repl(match: re.Match[str]) -> str:
        attr, quote, val = match.group(1), match.group(2), match.group(3)
        mapped = SVG_COLOR_MAP.get(val.strip().lower())
        if mapped:
            return f"{attr}={quote}{mapped}{quote}"
        return match.group(0)

    return re.sub(r'\b(stroke|fill)=(["\'])([^"\']+)\2', _repl, svg, flags=re.I)


def slugify(word: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", word.strip().lower()).strip("-")
    return slug or "word"


def format_inline(text: str) -> str:
    """Escape raw HTML, then convert ==highlight== and *italic* safely."""
    escaped = html.escape(text, quote=False)
    escaped = re.sub(r"==(.+?)==", r'<span class="hl">\1</span>', escaped)
    escaped = re.sub(r"\*([^\*\n]+?)\*", r"<em>\1</em>", escaped)
    return escaped


def escape_js_string(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("'", "\\'")
        .replace("\n", " ")
        .replace("\r", " ")
    )


def is_v2_card(card: dict[str, Any]) -> bool:
    return bool(card.get("senses") or card.get("etymology") or card.get("contrast"))


def validate_card(card: dict[str, Any], idx: int) -> list[str]:
    warnings: list[str] = []
    for base_field in ("word", "ipa", "gloss", "svg"):
        if not card.get(base_field):
            raise ValueError(f"Card #{idx + 1} missing required field: {base_field}")

    if not (card.get("core_image") or card.get("formula")):
        raise ValueError(f"Card #{idx + 1} ({card['word']}): missing core_image (or legacy formula)")

    if not (card.get("closing_en") or card.get("one_liner_en")):
        raise ValueError(f"Card #{idx + 1} ({card['word']}): missing closing_en (or legacy one_liner_en)")

    if not (card.get("closing_zh") or card.get("one_liner_zh")):
        raise ValueError(f"Card #{idx + 1} ({card['word']}): missing closing_zh (or legacy one_liner_zh)")

    practice_items = card.get("practice") or card.get("fill_blanks")
    if not isinstance(practice_items, list) or len(practice_items) < 1:
        raise ValueError(f"Card #{idx + 1} ({card['word']}): practice (or legacy fill_blanks) must be a non-empty list")

    if not is_v2_card(card):
        paras = card.get("explanation_paragraphs")
        if not isinstance(paras, list) or len(paras) < 1:
            raise ValueError(
                f"Card #{idx + 1} ({card['word']}): provide structured senses/etymology/contrast or legacy explanation_paragraphs"
            )

    svg = str(card["svg"]).strip()
    if not svg.startswith("<svg") or "</svg>" not in svg:
        raise ValueError(f"Card #{idx + 1} ({card['word']}): svg must contain a valid <svg>...</svg> element")

    if "viewBox" not in svg:
        warnings.append(f"{card['word']}: SVG missing viewBox attribute (recommended: viewBox=\"0 0 640 230\")")

    return warnings


def build_body_sections_html(card: dict[str, Any]) -> tuple[str, str]:
    """Build structured sections (01 溯源, 02 一境生义, 03 边界对照) or fallback to legacy prose."""
    sections: list[str] = []
    num = 1

    if is_v2_card(card):
        etym = card.get("etymology")
        if isinstance(etym, dict) and etym.get("lineage"):
            lineage_html = format_inline(str(etym["lineage"]).strip())
            cognates_raw = str(etym.get("cognates") or "").strip()
            cognates_html = (
                f'<div class="etym-cognates">{format_inline(cognates_raw)}</div>' if cognates_raw else ""
            )
            sections.append(
                f'<section class="section">\n'
                f'          <div class="section-head">\n'
                f'            <div class="section-label"><span class="section-num">{num:02d}</span>词源溯流</div>\n'
                f'          </div>\n'
                f'          <div class="etym-card">\n'
                f'            <div class="etym-lineage">{lineage_html}</div>\n'
                f'            {cognates_html}\n'
                f'          </div>\n'
                f'        </section>'
            )
            num += 1

        senses = card.get("senses")
        if isinstance(senses, list) and senses:
            rows = []
            for s in senses:
                domain = html.escape(str(s.get("domain", "")).strip())
                expr = html.escape(str(s.get("expr", "")).strip())
                note = format_inline(str(s.get("note", "")).strip())
                rows.append(
                    f'<li class="sense-item">'
                    f'<span class="sense-domain">{domain}</span>'
                    f'<span class="sense-body">'
                    f'<span class="sense-expr">{expr}</span>'
                    f'<span class="sense-sep">—</span>'
                    f'<span class="sense-note">{note}</span>'
                    f'</span>'
                    f'</li>'
                )
            sections.append(
                f'<section class="section">\n'
                f'          <div class="section-head">\n'
                f'            <div class="section-label"><span class="section-num">{num:02d}</span>一境生义</div>\n'
                f'          </div>\n'
                f'          <ul class="sense-list">\n'
                f'            {" ".join(rows)}\n'
                f'          </ul>\n'
                f'        </section>'
            )
            num += 1

        contrast = card.get("contrast")
        if isinstance(contrast, dict) and contrast.get("other_word"):
            target_word = html.escape(card["word"].strip().lower())
            target_tag = html.escape(str(contrast.get("target_tag", "")).strip())
            target_desc = format_inline(str(contrast.get("target_desc", "")).strip())
            other_word = html.escape(str(contrast.get("other_word", "")).strip())
            other_tag = html.escape(str(contrast.get("other_tag", "")).strip())
            other_desc = format_inline(str(contrast.get("other_desc", "")).strip())
            pitfall_raw = str(contrast.get("pitfall") or "").strip()
            pitfall_html = (
                f'<div class="pitfall-strip"><strong>易混提醒</strong>{format_inline(pitfall_raw)}</div>'
                if pitfall_raw
                else ""
            )
            sections.append(
                f'<section class="section">\n'
                f'          <div class="section-head">\n'
                f'            <div class="section-label"><span class="section-num">{num:02d}</span>边界对照</div>\n'
                f'            <span class="section-sub">{target_word} vs {other_word}</span>\n'
                f'          </div>\n'
                f'          <div class="contrast-grid">\n'
                f'            <div class="contrast-box is-target">\n'
                f'              <div class="contrast-head"><span class="contrast-word">{target_word}</span><span class="contrast-tag">{target_tag}</span></div>\n'
                f'              <div class="contrast-desc">{target_desc}</div>\n'
                f'            </div>\n'
                f'            <div class="contrast-box">\n'
                f'              <div class="contrast-head"><span class="contrast-word">{other_word}</span><span class="contrast-tag">{other_tag}</span></div>\n'
                f'              <div class="contrast-desc">{other_desc}</div>\n'
                f'            </div>\n'
                f'          </div>\n'
                f'          {pitfall_html}\n'
                f'        </section>'
            )
            num += 1

        return "\n\n        ".join(sections), f"{num:02d}"

    # Legacy v1 fallback
    paras = card.get("explanation_paragraphs") or []
    paras_html = "\n            ".join(f"<p>{format_inline(str(p))}</p>" for p in paras)
    sections.append(
        f'<section class="section">\n'
        f'          <div class="section-head">\n'
        f'            <div class="section-label"><span class="section-num">01</span>词脉解义</div>\n'
        f'          </div>\n'
        f'          <div class="prose">\n'
        f'            {paras_html}\n'
        f'          </div>\n'
        f'        </section>'
    )
    return "\n\n        ".join(sections), "02"


def build_practice_html(card: dict[str, Any]) -> tuple[str, str, str]:
    word_lower = card["word"].strip().lower()
    entries = card.get("practice") or card.get("fill_blanks") or []
    items = []
    answers: list[str] = []
    for entry in entries:
        scene = html.escape(str(entry.get("scene", "")).strip())
        raw_sent = str(entry.get("sentence", "")).strip()
        answer = str(entry.get("answer", word_lower)).strip()
        answers.append(answer)
        full_spoken = raw_sent.replace("___", answer)
        sent_html = html.escape(raw_sent).replace(
            "___",
            f'<span class="blank-slot" data-answer="{html.escape(answer, quote=True)}" data-revealed="0" onclick="toggleBlank(this)" title="点击显示/隐藏答案">&nbsp;&nbsp;&nbsp;&nbsp;</span>',
        )
        items.append(
            f'<li>'
            f'<span class="blank-text"><span class="blank-scene">[{scene}]</span>'
            f'<span class="blank-sentence">{sent_html}</span></span>'
            f'<button class="mini-speak" type="button" title="朗读例句" '
            f'onclick="speakText(\'{escape_js_string(full_spoken)}\')">🔊</button>'
            f'</li>'
        )

    choices_raw = str(card.get("practice_choices") or "").strip()
    choices_html = f'<span class="section-sub">{html.escape(choices_raw)}</span>' if choices_raw else ""

    if card.get("blank_hint"):
        hint = html.escape(str(card["blank_hint"]).strip())
    elif len(set(a.lower() for a in answers)) > 1:
        numbered = " · ".join(f"{i + 1}. {a}" for i, a in enumerate(answers))
        hint = html.escape(f"参考答案：{numbered}")
    else:
        hint = html.escape(f"点击空格查看答案（本组均为 {word_lower}）")

    return "\n            ".join(items), choices_html, hint


def build_quiz_html(card: dict[str, Any]) -> tuple[str, str]:
    quiz = card.get("quiz") or []
    if not isinstance(quiz, list) or not quiz:
        return "", ""

    contrast = card.get("contrast_word") or (
        card.get("contrast", {}).get("other_word", "") if isinstance(card.get("contrast"), dict) else ""
    )
    title = f"边界自测：{card['word'].lower()} vs {contrast}" if contrast else "语境自测"
    blocks = []
    for q in quiz:
        sent = html.escape(str(q.get("sentence", "")))
        options = q.get("options") or []
        answer = str(q.get("answer", "")).strip().lower()
        why = html.escape(str(q.get("why", "")))
        opt_btns = []
        for opt in options:
            opt_str = str(opt)
            is_correct = "true" if opt_str.strip().lower() == answer else "false"
            opt_btns.append(
                f'<button class="quiz-opt" type="button" onclick="checkQuiz(this, {is_correct})">'
                f'{html.escape(opt_str)}</button>'
            )
        blocks.append(
            f'<div class="quiz-item">'
            f'<div class="quiz-q">{sent}</div>'
            f'<div class="quiz-options">{"".join(opt_btns)}</div>'
            f'<div class="quiz-feedback"><strong>解析：</strong>{why}</div>'
            f'</div>'
        )

    panel_html = (
        f'<section class="quiz-panel" id="quizPanel">'
        f'<div class="quiz-title">✍️ {html.escape(title)}</div>'
        f'{"".join(blocks)}'
        f'</section>'
    )
    btn_html = '<button class="tool-btn" id="btnQuiz" type="button" onclick="toggleQuiz()">✍️ 自测</button>'
    return panel_html, btn_html


def detect_audio_lang(card: dict[str, Any], accent: str) -> str:
    acc = (accent or "auto").strip().lower()
    if acc == "uk":
        return "en-GB"
    if acc == "us":
        return "en-US"
    ipa = str(card.get("ipa") or "")
    uk_markers = ("ɑː", "əʊ", "ɒ", "ɪə", "eə", "ʊə", "ɔː")
    return "en-GB" if any(m in ipa for m in uk_markers) else "en-US"


def is_valid_mp3(data: bytes) -> bool:
    if not data or len(data) < 800:
        return False
    if data[:3] == b"ID3":
        return True
    return data[0] == 0xFF and (data[1] & 0xE0) == 0xE0


def fetch_url_mp3(url: str, timeout: float = 6.0) -> bytes | None:
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if getattr(resp, "status", 200) != 200:
                return None
            data = resp.read()
            return data if is_valid_mp3(data) else None
    except Exception:
        return None


def fetch_edge_tts_mp3(text: str, lang: str, state: dict[str, Any]) -> bytes | None:
    edge_bin = state.get("edge_bin")
    if not edge_bin or not state.get("edge_ok", False):
        return None
    voice = "en-GB-SoniaNeural" if lang == "en-GB" else "en-US-JennyNeural"
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(prefix="wic_tts_", suffix=".mp3", delete=False) as tf:
            tmp_path = Path(tf.name)
        res = subprocess.run(
            [edge_bin, "--voice", voice, "--text", text, "--write-media", str(tmp_path)],
            timeout=10,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if res.returncode == 0 and tmp_path.exists():
            data = tmp_path.read_bytes()
            if is_valid_mp3(data):
                return data
        state["edge_ok"] = False
        return None
    except Exception:
        state["edge_ok"] = False
        return None
    finally:
        if tmp_path and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass


def fetch_phrase_mp3(text: str, is_single_word: bool, lang: str, state: dict[str, Any]) -> bytes | None:
    clean = text.strip()
    if not clean:
        return None
    want_uk = lang == "en-GB"
    encoded = urllib.parse.quote(clean)
    bare = urllib.parse.quote(re.sub(r"[.!?,;]+$", "", clean))

    if is_single_word:
        # 1. Real-human dictionary recording (works globally & in China, zero deps)
        data = fetch_url_mp3(f"https://dict.youdao.com/dictvoice?audio={bare}&type={1 if want_uk else 2}")
        if data:
            return data
        # 2. Optional edge-tts neural voice if healthy on host
        data = fetch_edge_tts_mp3(clean, lang, state)
        if data:
            return data
    else:
        # 1. Optional edge-tts neural voice if healthy on host
        data = fetch_edge_tts_mp3(clean, lang, state)
        if data:
            return data

    # 3. Clean online TTS fallbacks (global Google TTS + China-direct Baidu TTS)
    for url in (
        f"https://translate.googleapis.com/translate_tts?client=gtx&ie=UTF-8&tl={lang}&q={encoded}",
        f"https://fanyi.baidu.com/gettts?lan={'uk' if want_uk else 'en'}&text={encoded}&spd=3&source=web",
    ):
        data = fetch_url_mp3(url)
        if data:
            return data
    return None


def collect_card_audio(card: dict[str, Any], lang: str, state: dict[str, Any]) -> dict[str, str]:
    """Fetch and base64-encode clean MP3 pronunciation for word, practice sentences, and closing line."""
    phrases: list[tuple[str, bool]] = []
    seen: set[str] = set()

    def _add(txt: str, is_word: bool) -> None:
        t = (txt or "").strip()
        if t and t not in seen:
            seen.add(t)
            phrases.append((t, is_word))

    word = str(card["word"]).strip()
    word_lower = word.lower()
    _add(word, not bool(re.search(r"\s", word)))

    closing_en = str(card.get("closing_en") or card.get("one_liner_en") or "").strip()
    if closing_en:
        _add(closing_en, False)

    for entry in (card.get("practice") or card.get("fill_blanks") or []):
        raw_sent = str(entry.get("sentence", "")).strip()
        ans = str(entry.get("answer", word_lower)).strip()
        full_sent = raw_sent.replace("___", ans)
        if full_sent:
            _add(full_sent, False)

    audio_map: dict[str, str] = {}
    if not phrases:
        return audio_map

    # Probe edge-tts once sequentially before fanning out if available, so 403 disables immediately
    if state.get("edge_bin") and state.get("edge_ok") and not state.get("edge_probed"):
        state["edge_probed"] = True
        first_sent = next((p for p, is_w in phrases if not is_w), None)
        if first_sent:
            probe = fetch_edge_tts_mp3(first_sent, lang, state)
            if probe:
                audio_map[first_sent] = "data:audio/mpeg;base64," + base64.b64encode(probe).decode("ascii")

    remaining = [(p, is_w) for p, is_w in phrases if p not in audio_map]
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(fetch_phrase_mp3, p, is_w, lang, state): p for p, is_w in remaining}
        for fut, phrase in futures.items():
            try:
                mp3 = fut.result()
                if mp3:
                    audio_map[phrase] = "data:audio/mpeg;base64," + base64.b64encode(mp3).decode("ascii")
            except Exception:
                pass
    return audio_map


def render_html(
    card: dict[str, Any],
    template: str,
    author: str,
    source_text: str,
    theme: str = "risograph",
    body_class: str = "",
    motion_cycle: float = 3.6,
    audio_lang: str = "en-US",
    embedded_audio: dict[str, str] | None = None,
) -> str:
    body_sections_html, practice_num = build_body_sections_html(card)
    fill_blanks_html, practice_choices_html, blank_hint = build_practice_html(card)
    quiz_html, quiz_btn_html = build_quiz_html(card)

    if author.strip():
        initial = html.escape(author.strip()[0].upper())
        author_html = f'<span class="author-badge">{initial}</span><span>{html.escape(author.strip())}</span>'
    else:
        author_html = '<span>一词一境</span>'

    cycle = float(card.get("motion_duration") or motion_cycle)
    chosen_theme = str(card.get("theme") or theme).strip().lower()
    if chosen_theme not in THEMES:
        chosen_theme = "risograph"

    category_tag = str(card.get("category_tag") or "IMAGE SCHEMA · 英语意象图式").strip()
    pos_tags = str(card.get("pos_tags") or "CORE WORD").strip()
    core_image = str(card.get("core_image") or card.get("formula") or "").strip()
    diagram_title = str(card.get("diagram_title") or core_image).strip()
    scene_raw = str(card.get("scene_caption") or card.get("raw_scene") or "").strip()
    scene_caption_html = f'<p class="scene-caption">{format_inline(scene_raw)}</p>' if scene_raw else ""

    gloss_raw = str(card["gloss"]).strip()
    if "·" not in gloss_raw and "；" in gloss_raw:
        gloss_display = " · ".join(g.strip() for g in gloss_raw.split("；") if g.strip())
    else:
        gloss_display = gloss_raw

    closing_en = str(card.get("closing_en") or card.get("one_liner_en") or "").strip()
    closing_zh = str(card.get("closing_zh") or card.get("one_liner_zh") or "").strip()

    replacements = {
        "{{THEME}}": chosen_theme,
        "{{BODY_CLASS}}": body_class,
        "{{MOTION_CYCLE}}": f"{cycle:g}",
        "{{CATEGORY_TAG}}": html.escape(category_tag),
        "{{POS_TAGS}}": html.escape(pos_tags),
        "{{WORD}}": html.escape(card["word"].strip()),
        "{{WORD_JS}}": escape_js_string(card["word"].strip()),
        "{{IPA}}": html.escape(card["ipa"].strip()),
        "{{GLOSS}}": html.escape(gloss_display),
        "{{CORE_IMAGE}}": html.escape(core_image),
        "{{DIAGRAM_TITLE}}": html.escape(diagram_title),
        "{{SVG_CONTENT}}": tokenize_svg_colors(str(card["svg"]).strip()),
        "{{SCENE_CAPTION_HTML}}": scene_caption_html,
        "{{BODY_SECTIONS_HTML}}": body_sections_html,
        "{{PRACTICE_NUM}}": practice_num,
        "{{PRACTICE_CHOICES_HTML}}": practice_choices_html,
        "{{FILL_BLANKS_HTML}}": fill_blanks_html,
        "{{BLANK_HINT}}": blank_hint,
        "{{ONE_LINER_EN}}": html.escape(closing_en),
        "{{ONE_LINER_EN_JS}}": escape_js_string(closing_en),
        "{{ONE_LINER_ZH}}": html.escape(closing_zh),
        "{{AUDIO_LANG}}": html.escape(audio_lang),
        "{{EMBEDDED_AUDIO_JSON}}": json.dumps(embedded_audio or {}, ensure_ascii=False),
        "{{QUIZ_HTML}}": quiz_html,
        "{{QUIZ_BTN_HTML}}": quiz_btn_html,
        "{{AUTHOR_HTML}}": author_html,
        "{{SOURCE_TEXT}}": html.escape(source_text),
    }

    output = template
    for key, val in replacements.items():
        output = output.replace(key, val)
    return output


def write_markdown(card: dict[str, Any], out_dir: Path, media_name: str | None, slug: str) -> Path:
    md_path = out_dir / f"{slug}.md"
    contrast_word = str(
        card.get("contrast_word")
        or (card.get("contrast", {}).get("other_word", "") if isinstance(card.get("contrast"), dict) else "")
    ).strip()
    contrast_link = f"[[{contrast_word}]]" if contrast_word else "—"
    core_image = str(card.get("core_image") or card.get("formula") or "").strip()
    scene = str(card.get("scene_caption") or card.get("raw_scene") or "").strip()
    closing_en = str(card.get("closing_en") or card.get("one_liner_en") or "").strip()
    closing_zh = str(card.get("closing_zh") or card.get("one_liner_zh") or "").strip()
    img_line = f"![[{media_name}]]\n\n" if media_name else ""

    body_parts: list[str] = []
    if scene:
        body_parts.append(f"## 图景定格\n\n{scene}")

    if is_v2_card(card):
        etym = card.get("etymology")
        if isinstance(etym, dict) and etym.get("lineage"):
            etym_lines = [str(etym["lineage"]).strip()]
            if etym.get("cognates"):
                etym_lines.append(str(etym["cognates"]).strip())
            body_parts.append("## 词源溯流\n\n" + "\n\n".join(etym_lines))

        senses = card.get("senses")
        if isinstance(senses, list) and senses:
            sense_lines = [
                f"- **{s.get('domain', '')}**｜*{s.get('expr', '')}* — {s.get('note', '')}" for s in senses
            ]
            body_parts.append("## 一境生义\n\n" + "\n".join(sense_lines))

        c = card.get("contrast")
        if isinstance(c, dict) and c.get("other_word"):
            c_lines = [
                f"- **{card['word'].lower()}**（{c.get('target_tag', '')}）：{c.get('target_desc', '')}",
                f"- **{c.get('other_word', '')}**（{c.get('other_tag', '')}）：{c.get('other_desc', '')}",
            ]
            if c.get("pitfall"):
                c_lines.append(f"- **易混提醒**：{c['pitfall']}")
            body_parts.append("## 边界对照\n\n" + "\n".join(c_lines))
    else:
        paras_md = "\n\n".join(
            re.sub(r"==(.+?)==", r"<u>\1</u>", str(p)) for p in (card.get("explanation_paragraphs") or [])
        )
        body_parts.append(f"## 词脉解义\n\n{paras_md}")

    entries = card.get("practice") or card.get("fill_blanks") or []
    blanks_md = "\n".join(
        f"- [{b.get('scene', '')}] *{b.get('sentence', '')}* → `{b.get('answer', card['word'].lower())}`"
        for b in entries
    )
    body_parts.append(f"## 语境落子\n\n{blanks_md}")
    body_parts.append(f"## 留白一句\n\n- {closing_en}\n- {closing_zh}")

    content = (
        f"---\n"
        f"word: {card['word']}\n"
        f"ipa: \"{card['ipa']}\"\n"
        f"contrast: \"{contrast_word}\"\n"
        f"tags:\n"
        f"  - english/yiciyijing\n"
        f"---\n\n"
        f"# {card['word']}\n\n"
        f"> **境核**：{core_image}  \n"
        f"> `{card['ipa']}` {card['gloss']} ｜ 对照：{contrast_link}\n\n"
        f"{img_line}"
        + "\n\n".join(body_parts)
        + "\n"
    )
    md_path.write_text(content, encoding="utf-8")
    return md_path


def append_anki_rows(cards: list[dict[str, Any]], out_dir: Path) -> Path:
    tsv_path = out_dir / "anki_cards.tsv"
    existing_words: set[str] = set()
    if tsv_path.exists():
        for line in tsv_path.read_text(encoding="utf-8").splitlines():
            if "\t" in line:
                existing_words.add(line.split("\t", 1)[0].strip().lower())

    lines_to_add = []
    for card in cards:
        key = card["word"].strip().lower()
        if key in existing_words:
            continue
        svg_one_line = re.sub(r"\s+", " ", str(card["svg"]).strip())
        core_image = str(card.get("core_image") or card.get("formula") or "").strip()
        scene = str(card.get("scene_caption") or card.get("raw_scene") or "").strip()
        closing_en = str(card.get("closing_en") or card.get("one_liner_en") or "").strip()
        closing_zh = str(card.get("closing_zh") or card.get("one_liner_zh") or "").strip()
        entries = card.get("practice") or card.get("fill_blanks") or []
        blanks_html = "<br>".join(
            f"[{html.escape(str(b.get('scene', '')))}] {html.escape(str(b.get('sentence', '')))}"
            for b in entries
        )
        front = f'<div style="max-width:420px;margin:auto;">{svg_one_line}<p><b>{html.escape(core_image)}</b></p><p>{blanks_html}</p></div>'
        back = (
            f'<div><h2>{html.escape(card["word"])} <small>{html.escape(card["ipa"])}</small></h2>'
            f'<p>{html.escape(card["gloss"])}</p>'
            f'<p>{format_inline(scene)}</p>'
            f'<p><b>{html.escape(closing_en)}</b><br>{html.escape(closing_zh)}</p></div>'
        )
        front_clean = front.replace("\t", " ").replace("\n", " ")
        back_clean = back.replace("\t", " ").replace("\n", " ")
        contrast_word = str(
            card.get("contrast_word")
            or (card.get("contrast", {}).get("other_word", "none") if isinstance(card.get("contrast"), dict) else "none")
        )
        tags = f"yiciyijing contrast-{slugify(contrast_word)}"
        lines_to_add.append(f"{card['word'].strip()}\t{front_clean}\t{back_clean}\t{tags}")
        existing_words.add(key)

    if lines_to_add:
        with tsv_path.open("a", encoding="utf-8") as f:
            for row in lines_to_add:
                f.write(row + "\n")
    elif not tsv_path.exists():
        tsv_path.write_text("", encoding="utf-8")
    return tsv_path


def find_browser_executable() -> str | None:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/usr/bin/google-chrome",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def encode_gif_from_frames(frames_dir: Path, gif_path: Path, fps: int) -> None:
    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin:
        palette_path = frames_dir / "palette.png"
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-framerate",
                str(fps),
                "-i",
                str(frames_dir / "frame_%04d.png"),
                "-vf",
                "palettegen=max_colors=96:stats_mode=diff",
                str(palette_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                ffmpeg_bin,
                "-y",
                "-framerate",
                str(fps),
                "-i",
                str(frames_dir / "frame_%04d.png"),
                "-i",
                str(palette_path),
                "-lavfi",
                "paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
                "-loop",
                "0",
                str(gif_path),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return

    from PIL import Image

    frame_files = sorted(frames_dir.glob("frame_*.png"))
    imgs = [Image.open(fp).convert("RGB").quantize(colors=96, method=Image.Quantize.MEDIANCUT) for fp in frame_files]
    duration_ms = max(20, int(round(1000 / fps)))
    imgs[0].save(
        gif_path,
        save_all=True,
        append_images=imgs[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
    )


def encode_mp4_from_frames(frames_dir: Path, mp4_path: Path, fps: int, bg_hex: str = "#F5F2E9") -> None:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg is required for --mp4 export (install via `brew install ffmpeg`).")
    subprocess.run(
        [
            ffmpeg_bin,
            "-y",
            "-framerate",
            str(fps),
            "-i",
            str(frames_dir / "frame_%04d.png"),
            "-vf",
            f"pad=ceil(iw/2)*2:ceil(ih/2)*2:color={bg_hex}",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "18",
            "-movflags",
            "+faststart",
            str(mp4_path),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def run_browser_exports(
    png_jobs: list[tuple[Path, Path]],
    motion_jobs: list[dict[str, Any]],
    png_scale: float,
    motion_scale: float,
    fps: int,
) -> None:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright for Python is not installed. Install via `pip install playwright && playwright install chromium`, "
            "or omit --png/--gif/--mp4 to generate HTML only."
        ) from exc

    with sync_playwright() as p:
        launch_kwargs: dict[str, Any] = {"headless": True}
        if not os.path.exists(p.chromium.executable_path):
            fallback = find_browser_executable()
            if fallback:
                launch_kwargs["executable_path"] = fallback

        browser = p.chromium.launch(**launch_kwargs)
        try:
            if png_jobs:
                page = browser.new_page(
                    viewport={"width": 440, "height": 900},
                    device_scale_factor=png_scale,
                )
                for export_html_path, png_path in png_jobs:
                    page.goto(export_html_path.resolve().as_uri(), wait_until="load")
                    page.evaluate("document.fonts && document.fonts.ready")
                    page.locator("#wordCard").screenshot(path=str(png_path), type="png")
                page.close()

            if motion_jobs:
                mpage = browser.new_page(
                    viewport={"width": 440, "height": 1200},
                    device_scale_factor=motion_scale,
                )
                for job in motion_jobs:
                    mpage.goto(job["html_path"].resolve().as_uri(), wait_until="load")
                    mpage.evaluate("document.fonts && document.fonts.ready")
                    duration_s = float(job["duration"])
                    n_frames = max(2, int(round(duration_s * fps)))
                    selector = "#diagramBlock" if job["scope"] == "diagram" else "#wordCard"
                    locator = mpage.locator(selector)

                    with tempfile.TemporaryDirectory(prefix="wic_frames_") as tmpdir:
                        frames_dir = Path(tmpdir)
                        for idx in range(n_frames):
                            t_ms = (idx / n_frames) * (duration_s * 1000.0)
                            mpage.evaluate(
                                """(tMs) => {
                                    const anims = document.getAnimations();
                                    for (const a of anims) {
                                        a.pause();
                                        a.currentTime = tMs;
                                    }
                                }""",
                                t_ms,
                            )
                            locator.screenshot(
                                path=str(frames_dir / f"frame_{idx:04d}.png"),
                                type="png",
                                animations="allow",
                            )

                        if job.get("gif_path"):
                            encode_gif_from_frames(frames_dir, job["gif_path"], fps=fps)
                        if job.get("mp4_path"):
                            encode_mp4_from_frames(
                                frames_dir,
                                job["mp4_path"],
                                fps=fps,
                                bg_hex=job.get("bg_hex", "#F5F2E9"),
                            )
                        if job.get("filmstrip_path"):
                            build_filmstrip(frames_dir, job["filmstrip_path"], n_frames)
                mpage.close()
        finally:
            browser.close()


def build_filmstrip(frames_dir: Path, out_path: Path, n_frames: int) -> None:
    """Create a 4-frame QA contact sheet (start, early action, peak, rest) to inspect motion cleanly."""
    from PIL import Image

    picks = [
        int(n_frames * 0.14),
        int(n_frames * 0.32),
        int(n_frames * 0.52),
        int(n_frames * 0.78),
    ]
    imgs = [Image.open(frames_dir / f"frame_{min(i, n_frames - 1):04d}.png") for i in picks]
    w, h = imgs[0].size
    crop_h = min(h, int(w * 1.12))
    cropped = [im.crop((0, 0, w, crop_h)) for im in imgs]
    gap = 12
    sheet = Image.new("RGB", (w * 2 + gap, crop_h * 2 + gap), (225, 220, 208))
    positions = [(0, 0), (w + gap, 0), (0, crop_h + gap), (w + gap, crop_h + gap)]
    for im, pos in zip(cropped, positions):
        sheet.paste(im, pos)
    sheet.save(out_path)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render 一词一境 Word Image Cards to interactive HTML, Retina PNG, Animated GIF/MP4, Markdown, and Anki TSV."
    )
    parser.add_argument("input_json", help="Path to JSON file (single card object or array of cards), or '-' for stdin.")
    parser.add_argument("--out-dir", default="./output/word-cards", help="Output directory (default: ./output/word-cards)")
    parser.add_argument(
        "--theme",
        choices=list(THEMES.keys()),
        default="risograph",
        help="Visual color theme: paper, risograph (default), matcha, apricot, blueprint, obsidian.",
    )
    parser.add_argument("--name-suffix", default="", help="Optional filename suffix (e.g. -blueprint).")
    parser.add_argument("--png", action="store_true", help="Render static 2x Retina PNG long card(s).")
    parser.add_argument("--gif", action="store_true", help="Render seamless looping animated GIF(s).")
    parser.add_argument("--mp4", action="store_true", help="Render seamless looping H.264 MP4 video(s) via ffmpeg.")
    parser.add_argument(
        "--gif-scope",
        choices=["card", "diagram", "both"],
        default="card",
        help="What region to capture for --gif/--mp4: full card, top diagram strip, or both (default: card).",
    )
    parser.add_argument("--fps", type=int, default=18, help="Frames per second for GIF/MP4 export (default: 18).")
    parser.add_argument("--duration", type=float, default=3.6, help="Default animation cycle seconds (default: 3.6).")
    parser.add_argument("--scale", type=float, default=2.0, help="Device scale factor for static PNG export (default: 2.0).")
    parser.add_argument("--motion-scale", type=float, default=1.5, help="Device scale factor for GIF/MP4 export (default: 1.5 -> 660px wide).")
    parser.add_argument("--qa-strip", action="store_true", help="Also emit a 4-frame QA filmstrip PNG to verify animation keyframes.")
    parser.add_argument("--markdown", action="store_true", help="Also write Obsidian-compatible Markdown note(s).")
    parser.add_argument("--anki", action="store_true", help="Also append card(s) to anki_cards.tsv in out-dir.")
    parser.add_argument("--no-audio", action="store_true", help="Skip embedding offline MP3 pronunciation into HTML (falls back to online/browser audio).")
    parser.add_argument(
        "--accent",
        choices=["auto", "us", "uk"],
        default="auto",
        help="Pronunciation accent: auto (match card IPA), us, or uk (default: auto).",
    )
    parser.add_argument("--author", default="一词一境", help="Footer left brand/author label.")
    parser.add_argument("--source", default="英语意象图谱", help="Footer right subtitle label.")
    args = parser.parse_args()

    if not TEMPLATE_PATH.exists():
        print(f"Error: template not found at {TEMPLATE_PATH}", file=sys.stderr)
        return 1

    raw_text = sys.stdin.read() if args.input_json == "-" else Path(args.input_json).read_text(encoding="utf-8")
    data = json.loads(raw_text)
    cards = data if isinstance(data, list) else [data]

    for idx, card in enumerate(cards):
        warnings = validate_card(card, idx)
        for w in warnings:
            print(f"[WARN] {w}", file=sys.stderr)

    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    template = TEMPLATE_PATH.read_text(encoding="utf-8")

    png_jobs: list[tuple[Path, Path]] = []
    motion_jobs: list[dict[str, Any]] = []
    temp_files: list[Path] = []
    outputs: list[dict[str, str]] = []

    scopes = ["card", "diagram"] if args.gif_scope == "both" else [args.gif_scope]
    audio_state: dict[str, Any] = {
        "edge_bin": shutil.which("edge-tts"),
        "edge_ok": bool(shutil.which("edge-tts")),
        "edge_probed": False,
    }

    for card in cards:
        raw_suffix = args.name_suffix.strip()
        if raw_suffix and not raw_suffix.startswith(("-", "_")):
            raw_suffix = "-" + raw_suffix
        slug = slugify(card["word"]) + raw_suffix
        cycle = float(card.get("motion_duration") or args.duration)
        card_theme = str(card.get("theme") or args.theme).strip().lower()
        if card_theme not in THEMES:
            card_theme = args.theme
        bg_hex = THEMES[card_theme]
        audio_lang = detect_audio_lang(card, args.accent)
        embedded_audio = {} if args.no_audio else collect_card_audio(card, audio_lang, audio_state)

        html_path = out_dir / f"{slug}.html"
        html_content = render_html(
            card,
            template,
            args.author,
            args.source,
            theme=card_theme,
            body_class="",
            motion_cycle=cycle,
            audio_lang=audio_lang,
            embedded_audio=embedded_audio,
        )
        html_path.write_text(html_content, encoding="utf-8")

        item_out: dict[str, Any] = {
            "word": card["word"],
            "theme": card_theme,
            "html": str(html_path),
            "audio_lang": audio_lang,
            "audio_clips": len(embedded_audio),
        }
        preferred_md_media: str | None = None

        if args.png:
            png_path = out_dir / f"{slug}.png"
            export_html_path = out_dir / f".{slug}.static.html"
            export_html_path.write_text(
                render_html(
                    card, template, args.author, args.source, theme=card_theme, body_class="export-mode", motion_cycle=cycle
                ),
                encoding="utf-8",
            )
            png_jobs.append((export_html_path, png_path))
            temp_files.append(export_html_path)
            preferred_md_media = png_path.name
            item_out["png"] = str(png_path)

        if args.gif or args.mp4:
            motion_html_path = out_dir / f".{slug}.motion.html"
            motion_html_path.write_text(
                render_html(
                    card, template, args.author, args.source, theme=card_theme, body_class="export-motion", motion_cycle=cycle
                ),
                encoding="utf-8",
            )
            temp_files.append(motion_html_path)

            for scope in scopes:
                suffix = "-diagram" if scope == "diagram" else ""
                job: dict[str, Any] = {
                    "html_path": motion_html_path,
                    "scope": scope,
                    "duration": cycle,
                    "bg_hex": bg_hex,
                }
                if args.gif:
                    gpath = out_dir / f"{slug}{suffix}.gif"
                    job["gif_path"] = gpath
                    item_out[f"gif_{scope}" if len(scopes) > 1 else "gif"] = str(gpath)
                    if scope == "diagram" or preferred_md_media is None:
                        preferred_md_media = gpath.name
                if args.mp4:
                    mpath = out_dir / f"{slug}{suffix}.mp4"
                    job["mp4_path"] = mpath
                    item_out[f"mp4_{scope}" if len(scopes) > 1 else "mp4"] = str(mpath)
                if args.qa_strip and scope == scopes[0]:
                    spath = out_dir / f".{slug}.qa-strip.png"
                    job["filmstrip_path"] = spath
                    item_out["qa_strip"] = str(spath)
                motion_jobs.append(job)

        if args.markdown:
            md_path = write_markdown(card, out_dir, preferred_md_media, slug=slug)
            item_out["markdown"] = str(md_path)

        outputs.append(item_out)

    if png_jobs or motion_jobs:
        try:
            run_browser_exports(
                png_jobs=png_jobs,
                motion_jobs=motion_jobs,
                png_scale=args.scale,
                motion_scale=args.motion_scale,
                fps=args.fps,
            )
        finally:
            for tmp in temp_files:
                if tmp.exists():
                    tmp.unlink()

    if args.anki:
        tsv_path = append_anki_rows(cards, out_dir)
        print(f"ANKI_TSV: {tsv_path}")

    for item in outputs:
        print(json.dumps(item, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
