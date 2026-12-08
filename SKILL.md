---
name: word-image-card
description: Generate original "一词一境" cognitive-linguistics English vocabulary cards featuring animated minimalist SVG image schemas, verified etymology lineage, polysemy sense ladders, side-by-side boundary contrasts, mixed contextual practice, and bilingual closings, exported as interactive HTML, high-res PNG, looping GIF/MP4, and optional Markdown/Anki notes. Use when the user wants to learn, break down, compare, or make visual/animated cards for English words, verbs, prepositions, or articles (e.g., "拆词", "一词一境", "意象学单词", "做单词卡", "动图单词卡", "用画面讲清 xxx", "区分 do 和 make").
---

# 一词一境 · Word Image Card

Turn any English word (or a batch extracted from an article) into an original specimen card: **editorial eyebrow + headword & core thesis + animated minimalist SVG plate + etymology lineage strip + polysemy sense ladder + side-by-side boundary contrast + mixed contextual practice + bilingual closing couplet**.

## Quick Start

```bash
# 1. Verify etymology first (anti-hallucination)
python3 scripts/fetch_etymology.py past pass

# 2. Render JSON card(s) to animated interactive HTML + PNG + looping GIF/MP4 (+ Markdown / Anki)
python3 scripts/render_card.py card.json --out-dir ./output/word-cards --theme risograph --png --gif --markdown --anki
```

*(Themes: `risograph` [default], `matcha`, `apricot`, `blueprint`, `obsidian`, `paper`. Also supports `--name-suffix`, `--gif-scope card|diagram|both`, `--mp4`, `--qa-strip`, `--fps 18`, `--duration 3.6`. Run scripts using this skill directory's absolute path when invoked from another CWD.)*

## Workflow

1. **Confirm scope & route by word type**
   - Single word, confusing pair (e.g., `past` vs `by`), or vocabulary extracted from pasted text (default: pick 3–5 highest-leverage core words).
   - Consult [references/pedagogy.md](references/pedagogy.md) to pick the right strategy:
     - Core verbs / prepositions / adverbs → spatial trajectory or force-dynamics schema
     - Abstract nouns / adjectives → physical origin restoration + sense ladder
     - Latin/Greek derived words → root-part assembly + contrast
     - Concrete single-meaning nouns → inform user briefly; focus on visual feature + etymology instead of forcing a stick-figure metaphor.

2. **Verify etymology (never invent folk etymology)**
   - Run `scripts/fetch_etymology.py <word1> [word2 ...]` to check Old English / Old Norse / Latin origins and genuine cognates.
   - If offline or unavailable, stick only to high-confidence standard etymology without guessing.

3. **Draft original「一词一境」card JSON & animated minimalist SVG**
   - Follow [references/pedagogy.md](references/pedagogy.md) for the original structured layout (`category_tag`, `pos_tags`, `core_image`, `scene_caption`, `etymology`, `senses`, `contrast`, `practice`, `closing_en/zh`) and anti-template originality rules (never hardcode color names in prose so all 6 themes match seamlessly).
   - Follow [references/svg-grammar.md](references/svg-grammar.md) for the canonical 3-color SVG source palette (auto-tokenized per theme), dashed-vs-solid visual grammar, stick-figure primitives, and **semantic CSS motion classes** (`.anim-draw`, `.anim-spring-rod`, `.anim-grip-left/right`, `.anim-dash-flow-slow`, etc. — never use SMIL `<animate>`).
   - Match the exact JSON schema shown in [references/examples.md](references/examples.md).

4. **Render deliverables**
   - Write JSON to a working file and invoke `scripts/render_card.py`:
     - Always generate standalone `.html` (includes looping SVG micro-animation, theme switcher, pause/replay, 3-tier pronunciation with auto-embedded MP3 + online dictionary fallback + filtered Web Speech fallback, flashcard blur mode, and interactive contrast quiz; pass `--no-audio` to omit embedded MP3s or `--accent us|uk|auto` to choose pronunciation accent).
     - Add `--png` to export crisp `880px`-wide static Retina PNG cards (auto-freezes motion at the clean peak state).
     - Add `--gif` (or `--mp4`) to export seamless looping motion cards (`--gif-scope card|diagram|both`; add `--qa-strip` when inspecting animation keyframes).
     - Add `--markdown` (Obsidian-ready `.md`) or `--anki` (`anki_cards.tsv`) when requested.
     - Optional customization: `--author "一词一境"` and `--source "英语意象图谱"`.

5. **Visual QA (mandatory before delivering PNGs / GIFs)**
   - Inspect every generated `.png` (and `.qa-strip.png` 4-frame keyframe sheet when exporting GIF/MP4) with `read_file` to verify:
     - No SVG text clipping, overlaps, detached limbs, or awkward mid-motion collisions.
     - Balanced whitespace, clean multi-column contrast layout, no awkward orphan words, and crisp Chinese/English typography.
   - Delete temporary `.qa-strip.png` files after verification, or tweak coordinates/wording and re-render if anything looks off.

6. **Deliver clearly**
   - Provide clickable `file://` links to the generated GIF/PNG/HTML files, plus a concise summary of the core mental image and contrast boundary.
