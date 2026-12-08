# 一词一境 · Word Image Card

An Agent Skill for generating original cognitive-linguistics English vocabulary specimen cards (**「一词一境 · 英语意象图谱」**) with **animated minimalist SVG image schemas**, verified Wiktionary etymology lineage, polysemy sense ladders, side-by-side boundary contrasts, mixed contextual practice, and offline-ready 3-tier pronunciation — exported as interactive HTML, 2x Retina PNG, seamless looping GIF/MP4, Obsidian Markdown, and Anki TSV.

<p align="center">
  <img src="assets/past-blueprint-diagram.gif" alt="Past animated image schema" width="420" />
</p>

<details>
<summary>查看完整静态长卡示例（Blueprint 主题 · Past）</summary>
<p align="center">
  <img src="assets/past-blueprint.png" alt="Past blueprint full card" width="420" />
</p>
</details>

## Features

- **Original Editorial Card Architecture**：分类细眉 + 词头「境核」条 + 动态意象图版（`FIG · SCHEMA`）+ `01 词源溯流` + `02 一境生义` + `03 边界对照`（双栏 + 易混提醒）+ `04 语境落子`（真混选辨析）+ 双语留白结语。
- **6 Built-in Themes**：`risograph`（孔版蓝橘，默认）、`blueprint`（建筑蓝图）、`matcha`（青苔抹茶）、`apricot`（奶油杏桃）、`obsidian`（深夜珊瑚）、`paper`（古籍朱砂）；HTML 支持一键实时切换主题。
- **Deterministic SVG Micro-Motion**：内置语义化 CSS 微动效库（`.anim-draw`, `.anim-spring-rod`, `.anim-grip-left/right`, `.anim-dash-flow-slow` 等），通过 Web Animations API 精确抽帧导出无缝循环 GIF / MP4。
- **Zero-Dependency 3-Tier Pronunciation**：
  1. **L1 离线内嵌 MP3**：生成时纯 Python 标准库自动抓取词典真人发音与清晰句段语音并 base64 内嵌（自动按 IPA 匹配英/美口音，可选 `--accent us|uk|auto` 或 `--no-audio`）。
  2. **L2 浏览器在线直连兜底**：无内嵌时自动回退在线词典/TTS 播放。
  3. **L3 离线智能选声兜底**：过滤低质/搞怪系统音色，优先挑选高质量英文语音。
- **Anti-Hallucination Etymology Verification**：`scripts/fetch_etymology.py` 自动从 Wiktionary 核验词源与同源词族。
- **Multi-Format Export**：单文件交互 HTML（朗读 / 看图反推 / 逐空揭晓 / 辨析自测）、2x Retina PNG、整卡或顶图循环 GIF / MP4、Obsidian Markdown 与 Anki `anki_cards.tsv`。

## Installation

### As an Agent Skill
```bash
git clone https://github.com/endlessc/word-image-card.git ~/.agents/skills/word-image-card
```
Or via Skills CLI:
```bash
npx skills add endlessc/word-image-card
```

### Dependencies
- **HTML & Etymology & Embedded Audio**: Python 3.9+ standard library only (zero external packages required).
- **PNG / GIF / MP4 export** *(optional)*:
  ```bash
  pip install playwright pillow
  playwright install chromium
  # Optional for MP4 & high-quality GIF palette encoding:
  brew install ffmpeg
  ```

## Quick Start

```bash
# 1. Verify etymology first
python3 scripts/fetch_etymology.py past pass pace

# 2. Render interactive HTML + Retina PNG + looping GIFs + Markdown + Anki
python3 scripts/render_card.py card.json \
  --out-dir ./output/word-cards \
  --theme blueprint \
  --png --gif --gif-scope both --markdown --anki
```

### Key CLI Flags
| Flag | Default | Description |
| :--- | :--- | :--- |
| `--theme` | `risograph` | `risograph`, `blueprint`, `matcha`, `apricot`, `obsidian`, `paper` |
| `--png` / `--gif` / `--mp4` | off | Export static 2x PNG, looping GIF, or H.264 MP4 |
| `--gif-scope` | `card` | `card` (full card), `diagram` (top animated plate), or `both` |
| `--accent` | `auto` | Pronunciation accent: `auto` (match IPA), `us`, or `uk` |
| `--no-audio` | off | Skip embedding offline MP3s into HTML |
| `--author` / `--source` | `一词一境` / `英语意象图谱` | Customize footer colophon |
| `--markdown` / `--anki` | off | Export Obsidian `.md` and append to `anki_cards.tsv` |

## Directory Structure

```text
word-image-card/
├── SKILL.md                    # Agent skill entry & workflow
├── references/
│   ├── pedagogy.md             # 「一词一境」原创结构与内容规范
│   ├── svg-grammar.md          # 三色极简图式与 CSS 语义微动效语法
│   └── examples.md             # 标准 JSON 词卡示例
├── resources/
│   └── card-template.html      # 6 主题交互卡片模板与三级语音引擎
├── scripts/
│   ├── fetch_etymology.py      # Wiktionary 词源核验脚本
│   └── render_card.py          # HTML / PNG / GIF / MP4 / MD / Anki 渲染器
└── assets/                     # Showcase previews
```
