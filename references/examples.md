# 「一词一境」标准 JSON 示例（Examples）

所有词卡数据均为标准 JSON（单张为一个对象，批量为一个数组），传给 `scripts/render_card.py` 即可生成交互 HTML、高清 PNG、无缝循环 GIF/MP4、Obsidian Markdown 与 Anki 复习卡片。

---

## 示例 1：空间与时间骨架词 — `Past`

```json
{
  "word": "Past",
  "category_tag": "SPACE & TIME · 空间与时间",
  "pos_tags": "PREP · ADV · ADJ · N",
  "ipa": "/pɑːst/",
  "gloss": "经过 · 越过 · 超过 · 过去",
  "core_image": "越过基准点继续前行，将它留在身后",
  "diagram_title": "跨过标尺，留它在身后",
  "scene_caption": "界碑立起一道无形刻度。虚线贴近边界便止步，实线箭头却径直越线前行，将标尺彻底留在行者身后。",
  "contrast_word": "by",
  "motion_duration": 3.6,
  "svg": "<svg viewBox=\"0 0 640 230\" width=\"100%\" xmlns=\"http://www.w3.org/2000/svg\"><line x1=\"72\" y1=\"164\" x2=\"568\" y2=\"164\" stroke=\"#1E1D1B\" stroke-width=\"2.1\" stroke-linecap=\"round\"/><line x1=\"292\" y1=\"46\" x2=\"292\" y2=\"102\" stroke=\"#5E5A52\" stroke-width=\"1.6\" stroke-dasharray=\"4 5\" stroke-linecap=\"round\"/><text x=\"292\" y=\"34\" text-anchor=\"middle\" class=\"svg-note\" font-size=\"16\">参考点</text><path d=\"M 274 164 L 274 124 A 18 18 0 0 1 310 124 L 310 164 Z\" fill=\"#F5F2E9\" stroke=\"#1E1D1B\" stroke-width=\"2.4\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/><circle cx=\"292\" cy=\"134\" r=\"4.5\" fill=\"#1E1D1B\"/><path class=\"anim-dash-flow-slow\" d=\"M 114 138 L 258 138\" stroke=\"#5E5A52\" stroke-width=\"1.9\" stroke-dasharray=\"6 5\" stroke-linecap=\"round\" fill=\"none\"/><path d=\"M 248 132 L 260 138 L 248 144\" stroke=\"#5E5A52\" stroke-width=\"1.9\" stroke-linecap=\"round\" stroke-linejoin=\"round\" fill=\"none\"/><line x1=\"264\" y1=\"129\" x2=\"264\" y2=\"147\" stroke=\"#5E5A52\" stroke-width=\"2\" stroke-linecap=\"round\"/><path class=\"anim-draw\" pathLength=\"100\" d=\"M 114 82 L 418 82\" stroke=\"#C93B2B\" stroke-width=\"2.8\" stroke-linecap=\"round\" fill=\"none\"/><path class=\"anim-tip\" d=\"M 405 74 L 420 82 L 405 90\" stroke=\"#C93B2B\" stroke-width=\"2.8\" stroke-linecap=\"round\" stroke-linejoin=\"round\" fill=\"none\"/><text x=\"358\" y=\"66\" text-anchor=\"middle\" class=\"svg-accent anim-accent-cue\" font-size=\"22\">past</text><g stroke=\"#1E1D1B\" stroke-width=\"2.4\" fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><circle cx=\"482\" cy=\"54\" r=\"16\"/><path d=\"M 479 70 L 472 118\"/><path d=\"M 477 83 L 456 102 L 448 115\"/><path d=\"M 477 83 L 498 100 L 511 96\"/><path d=\"M 472 118 L 452 159\"/><path d=\"M 472 118 L 495 159\"/><ellipse cx=\"447\" cy=\"161\" rx=\"6\" ry=\"2.6\"/><ellipse cx=\"500\" cy=\"161\" rx=\"6\" ry=\"2.6\"/></g><text x=\"188\" y=\"200\" text-anchor=\"middle\" class=\"svg-note\" font-size=\"17\">by（贴旁 / 截至）</text><text x=\"476\" y=\"200\" text-anchor=\"middle\" class=\"svg-note\" font-size=\"17\">越过，甩在身后</text></svg>",
  "etymology": {
    "lineage": "拉丁语 *passus*（迈出一步）→ 古法语 *passer* → 过去分词 *passed* → 独立定型 *past*",
    "cognates": "同源词族：*pace* 步伐 · *passport* 护照 · *passenger* 乘客"
  },
  "senses": [
    { "domain": "空间", "expr": "walk past the café", "note": "擦门而过不停脚，径直走远" },
    { "domain": "时刻", "expr": "half past seven", "note": "指针已越过七点刻度半格" },
    { "domain": "界限", "expr": "past repair", "note": "跨出还能挽回的那道边界" },
    { "domain": "回望", "expr": "in the past", "note": "越过「此刻」、留在身后的日子" }
  ],
  "contrast": {
    "target_tag": "越线留后",
    "target_desc": "跨过基准点继续向前，标出越线后的状态（*past midnight* 已过午夜）。",
    "other_word": "by",
    "other_tag": "贴旁 / 截至",
    "other_desc": "停在参考点旁或到此为止，尚未越线（*by midnight* 午夜之前）。",
    "pitfall": "*passed* 是动词「经过」（*He passed the shop*）；句中已有动词时才用 *past*（*He walked past the shop*）。"
  },
  "practice_choices": "选填：past / by / passed",
  "practice": [
    { "scene": "擦肩", "sentence": "She walked straight ___ the café.", "answer": "past" },
    { "scene": "截稿", "sentence": "Send the draft ___ Friday noon.", "answer": "by" },
    { "scene": "驶过", "sentence": "The train ___ the town at dawn.", "answer": "passed" }
  ],
  "closing_en": "Cross the mark, and leave it all behind.",
  "closing_zh": "跨过那道刻度继续前行，留在身后的，便是过去。",
  "quiz": [
    {
      "sentence": "It's already ___ my bedtime — I need some sleep.",
      "options": ["past", "by"],
      "answer": "past",
      "why": "当前时间已经越过了该睡的点，用 past。"
    },
    {
      "sentence": "Can you finish the slides ___ 5 p.m.?",
      "options": ["past", "by"],
      "answer": "by",
      "why": "「最晚截至下午五点」停在截止线内、未越线，用 by。"
    },
    {
      "sentence": "Three years ___ before they met again.",
      "options": ["past", "passed"],
      "answer": "passed",
      "why": "句中缺少谓语动词「流逝」，必须用动词过去式 passed。"
    }
  ]
}
```

---

## 示例 2：拉丁词根派生词 — `Resilient`

```json
{
  "word": "Resilient",
  "category_tag": "LATIN ROOT · 词根力学",
  "pos_tags": "ADJ",
  "ipa": "/rɪˈzɪliənt/",
  "gloss": "有韧性的 · 能迅速复原的 · 有弹性的",
  "core_image": "允许被外力压弯，但总能借势弹回原位",
  "diagram_title": "受力弯曲，再借势回弹",
  "scene_caption": "细杆承压弯成虚线弧度，外力撤去瞬间顺着回弹轨迹跃回立直；一旁的硬块则只靠僵硬顶住。",
  "contrast_word": "tough",
  "motion_duration": 3.6,
  "svg": "<svg viewBox=\"0 0 640 230\" width=\"100%\" xmlns=\"http://www.w3.org/2000/svg\"><line x1=\"74\" y1=\"168\" x2=\"566\" y2=\"168\" stroke=\"#1E1D1B\" stroke-width=\"2.1\" stroke-linecap=\"round\"/><path class=\"anim-bend-ghost\" d=\"M 190 168 Q 196 112 248 90\" stroke=\"#5E5A52\" stroke-width=\"2.3\" stroke-dasharray=\"6 5\" stroke-linecap=\"round\" fill=\"none\"/><g class=\"anim-spring-rod\"><path d=\"M 190 168 Q 184 110 190 54\" stroke=\"#C93B2B\" stroke-width=\"2.9\" stroke-linecap=\"round\" fill=\"none\"/><circle cx=\"190\" cy=\"50\" r=\"7\" fill=\"#C93B2B\"/></g><path class=\"anim-spring-arc\" pathLength=\"100\" d=\"M 244 82 Q 234 58 210 54\" stroke=\"#C93B2B\" stroke-width=\"2.5\" stroke-linecap=\"round\" fill=\"none\"/><path class=\"anim-tip\" d=\"M 221 48 L 208 54 L 220 62\" stroke=\"#C93B2B\" stroke-width=\"2.5\" stroke-linecap=\"round\" stroke-linejoin=\"round\" fill=\"none\"/><text x=\"272\" y=\"66\" class=\"svg-accent anim-accent-cue\" font-size=\"21\">resilient</text><text x=\"264\" y=\"114\" class=\"svg-note\" font-size=\"16.5\">被压弯</text><g class=\"anim-thud\" stroke=\"#5E5A52\" stroke-width=\"2.3\" fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><rect x=\"434\" y=\"84\" width=\"68\" height=\"84\" rx=\"3\"/></g><g class=\"anim-press-down\" stroke=\"#5E5A52\" stroke-width=\"2.2\" fill=\"none\" stroke-linecap=\"round\" stroke-linejoin=\"round\"><path d=\"M 468 46 L 468 74\"/><path d=\"M 461 65 L 468 76 L 475 65\"/></g><text x=\"468\" y=\"202\" text-anchor=\"middle\" class=\"svg-note\" font-size=\"17.5\">tough（硬扛不变形）</text><text x=\"190\" y=\"202\" text-anchor=\"middle\" class=\"svg-note\" font-size=\"17.5\">会弯，但弹得回</text></svg>",
  "etymology": {
    "lineage": "拉丁语前缀 *re-*（向后、回）+ 词根 *salīre*（跃起）→ *resiliēns*（弹回的）",
    "cognates": "同源词族：*salient* 突出的 · *somersault* 翻跟头"
  },
  "senses": [
    { "domain": "材质", "expr": "resilient foam", "note": "压下去能迅速恢复蓬松原状" },
    { "domain": "心态", "expr": "a resilient spirit", "note": "并非不受伤，而是跌倒后能迅速复原" },
    { "domain": "系统", "expr": "a resilient economy", "note": "遭遇外部冲击后具备自我修复力" }
  ],
  "contrast": {
    "target_tag": "柔性回弹",
    "target_desc": "会弯、会受挫，但能很快弹回原位，强调受击后的恢复力。",
    "other_word": "tough",
    "other_tag": "硬质抗压",
    "other_desc": "像硬石或老牛肉一样结实耐造，靠硬扛不变形（*tough steak*）。",
    "pitfall": "形容食物老、嚼不动或局势棘手只能用 *tough*，不能说 *resilient steak*。"
  },
  "practice_choices": "选填：resilient / tough",
  "practice": [
    { "scene": "复原", "sentence": "She bounced back fast — truly ___.", "answer": "resilient" },
    { "scene": "牛排", "sentence": "The steak was a bit too ___ to chew.", "answer": "tough" },
    { "scene": "经济", "sentence": "The local market proved remarkably ___.", "answer": "resilient" }
  ],
  "closing_en": "Bend under the weight, then spring back into shape.",
  "closing_zh": "真正的强不是硬扛不弯，而是弯下去后依然弹得回来。"
}
```
