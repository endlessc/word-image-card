# 极简意象图 SVG 视觉语法规范（SVG Visual Grammar）

顶部意象图是整张词卡的灵魂。为了让每一张卡片像出自同一本独立出版物，且 100% 零乱码、零错位，严格遵循本规范手写干净的内联 `<svg>`。

## 1. 画布与安全区
- 固定属性：`viewBox="0 0 640 230"`，`width="100%"`，`xmlns="http://www.w3.org/2000/svg"`（画布透明，直接透出卡片暖纸色背景 `#F5F2E9`）。
- 安全绘制区：`x ∈ [45, 595]`，`y ∈ [20, 210]`。
  - **绝对禁止**任何路径或文字贴近边缘或超出 `viewBox`。
  - 任何 `<text>` 节点都应留出至少 `20px` 边距，且与线条之间保持至少 `12px` 间隙。

## 2. 极克制三色系统（禁止引入第 4 种色相）
| 语义角色 | 色值 | 用途 |
| :--- | :--- | :--- |
| **墨黑 Ink** | `#1E1D1B` | 火柴人、已存在的实线物体、实心物体、主要文字标注 |
| **朱红 Accent** | `#C93B2B` | **唯一强调色**：目标单词的核心动作箭头、红等号、红实心点、红圈锁定、目标词标签 |
| **暖灰 Muted** | `#5E5A52` | 参照词标签及括号中文释义、次要辅助虚线（如 `become`、`look for`、`think` 的过程线） |

## 3. 统一的视觉符号语法（Visual Semantics）
全系列卡片共用同一套“图画语言”，看三张以后学习者就会形成条件反射：
- **虚线轮廓 / 虚线箭头** (`stroke-dasharray="5 5"`): 表示「还不存在 / 还未到手 / 仍在寻找或思考的过程中」。
- **实线轮廓 / 实心填充**: 表示「已经存在 / 已经到手 / 已经定型」。
- **朱红元素**: 精准标记**目标单词本身**（动作发生的箭头、连接两端的等号、锁定的红圈、落定的红点）。
- **参照词锚点**: 放在下方或右侧次要位置，格式为 `contrast (极简中文)`，例如 `make (造出新东西)`、`give (递出去)`、`think (还在转)`。

## 4. 笔触与字体规范
- **统一线帽**：所有 `<path>`, `<line>`, `<polyline>`, `<circle>`, `<rect>` 均设 `stroke-linecap="round" stroke-linejoin="round"`。
- **线宽层级**：
  - 火柴人 / 主物体：`stroke-width="2.4"`
  - 核心朱红动作箭头 / 红圈：`stroke-width="2.8"`
  - 次要参照虚线箭头：`stroke-width="1.9"`
- **轻盈 V 形箭头（推荐，优于笨重 `<marker>` 三角）**：
  - 水平向右箭头终点 `(x, y)`：画两条斜短线 `<path d="M {x-10} {y-6} L {x} {y} L {x-10} {y+6}" fill="none" stroke="#C93B2B" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>`
  - 水平向左箭头终点 `(x, y)`：`M {x+10} {y-6} L {x} {y} L {x+10} {y+6}`
- **图内字体**（按 `viewBox="0 0 640 230"` 缩放至手机屏约 `0.6x`，字号宁大勿小）：
  - 主标注 `class="svg-label"`：`font-size="20"`，颜色 `#1E1D1B`
  - 朱红强调 `class="svg-accent"`：`font-size="21"`，颜色 `#C93B2B`
  - 参照词与括号说明 `class="svg-note"`：`font-size="17"`，颜色 `#5A564F`

## 5. 标准火柴人原语模板（直接复用并微调姿态）

为了避免手写坐标把人物画变形，以脚底大致在 `y=172`、头顶在 `y=48` 为标准身高（总高约 `124px`）：

### A. 站立火柴人（中心 `x=160`）
```xml
<g stroke="#1E1D1B" stroke-width="2.1" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <!-- 头 -->
  <circle cx="160" cy="64" r="16"/>
  <!-- 躯干 -->
  <path d="M 160 80 L 160 128"/>
  <!-- 手臂（自然下垂 / 或改成伸向右侧） -->
  <path d="M 160 92 L 144 118"/>
  <path d="M 160 92 L 176 118"/>
  <!-- 双腿 -->
  <path d="M 160 128 L 147 166"/>
  <path d="M 160 128 L 173 166"/>
  <!-- 小圆脚（极具亲和力的细节） -->
  <ellipse cx="144" cy="168" rx="5" ry="2.6"/>
  <ellipse cx="176" cy="168" rx="5" ry="2.6"/>
</g>
```

### B. 向前伸手动作（中心 `x=150`，右手伸向 `x=208`）
```xml
<g stroke="#1E1D1B" stroke-width="2.1" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="150" cy="64" r="16"/>
  <path d="M 150 80 L 146 126"/>
  <!-- 后摆左臂 -->
  <path d="M 149 92 L 128 112 L 136 125"/>
  <!-- 前伸右臂 -->
  <path d="M 149 92 L 204 92"/>
  <!-- 迈步双腿 -->
  <path d="M 146 126 L 128 166"/>
  <path d="M 146 126 L 166 165"/>
  <ellipse cx="124" cy="168" rx="5.5" ry="2.6" transform="rotate(-10 124 168)"/>
  <ellipse cx="170" cy="167" rx="5.5" ry="2.6"/>
</g>
```

### C. 托举 / 双手捧物（人物在右侧 `x=455`，面向左）
```xml
<g stroke="#1E1D1B" stroke-width="2.1" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <circle cx="455" cy="64" r="16"/>
  <path d="M 455 80 L 458 128"/>
  <!-- 向左托举手臂 -->
  <path d="M 455 94 L 418 102"/>
  <path d="M 455 102 L 420 112"/>
  <!-- 双腿 -->
  <path d="M 458 128 L 444 166"/>
  <path d="M 458 128 L 474 166"/>
  <ellipse cx="440" cy="168" rx="5.5" ry="2.6"/>
  <ellipse cx="478" cy="168" rx="5.5" ry="2.6"/>
</g>
```

## 6. 构图模式速查（6 种最稳布局）

1. **左人 → 右物**（适用 `do`, `say`, `want`, `put`, `push`）：人在 `x=140..190`，红色动作箭头在 `x=215..385`，目标物/方框/气泡在 `x=405..520`，参照词放在底部居中 `y=206`。
2. **左虚 → 右实人**（适用 `get`, `make`, `become`, `grow`）：左侧虚线物体在 `x=150..215`，红色箭头在 `x=245..375`，右侧人物持实心物在 `x=410..485`，参照词在底部居中 `y=206`。
3. **右物 → 左人**（适用 `take`, `fetch`, `receive`, `absorb`）：人在左侧 `x=140..185`，物体在右侧桌上 `x=430..520`，红色弧线箭头从右指向左 `M 445 86 Q 320 62 206 90`，反向参照箭头放在下方 `y=158`。
4. **对称等式 / 位置关系**（适用 `be`, `match`, `balance`, `equal`）：左侧元素 `x=160`，中间红色符号（`=` / 支点）`x=315`，右侧方框 `x=420..520`。
5. **双头脑对比 / 双态并置**（适用 `know vs think`, `trust vs doubt`, `calm vs anxious`）：左侧放大清晰主态（带朱红核心），右侧略小次态（带虚线/动态）。
6. **障碍 / 容器 / 路径穿越**（适用介词 `over`, `through`, `across`, `under`, `by`, `against`, `off`）：中间画极简障碍物（墙、盒子、圆环、地平线），用**朱红曲线/直线轨迹箭头**画出路径，辅以虚线对照介词轨迹。

## 7. 语义化 SVG 微动效体系（克制、物理直觉、无缝循环）

动效的核心是**用 1～2 个克制的物理微动作演活核心词义**，绝不做花哨闪烁。模板内置了与 `--cycle`（默认 `3.6s`）严格对齐的纯 CSS 语义类名——**直接往 SVG 元素上挂 `class` 即可生效**，同时保证：
- 静态 `--png` 导出自动停在 100% 清晰终态；
- `--gif` / `--mp4` 导出通过 Web Animations API 按毫秒精确抽帧，零卡顿、无缝循环（因此**不要使用 SMIL `<animate>`**，统一使用 CSS 类名）。

| 语义类名 | 视觉效果 | 必备属性 / 注意事项 | 适用场景 |
| :--- | :--- | :--- | :--- |
| `anim-draw` | 路径从头画到尾并停顿展示 | 必须加 `pathLength="100"`（仅用于实线） | `do`, `say`, `get`, `make`, `take`, `want`, `over` |
| `anim-draw-1` / `anim-mid-pass` / `anim-draw-3` | 三段接力：入 → 虚线穿越内部 → 穿出 | `draw-1` 与 `draw-3` 加 `pathLength="100"`；`mid-pass` 用于中间虚线段（`stroke-dasharray="7 7"`） | `through`, `penetrate`, `pass` |
| `anim-tip` / `anim-tip-late` | 箭头尖端在路径到达瞬间弹显 | 配合 `anim-draw`（用 `anim-tip`）或 `anim-draw-3`（用 `anim-tip-late`） | 所有带箭头的主路径 |
| `anim-dash-flow` / `anim-dash-flow-slow` | 虚线轻柔定向流动 | 建议 `stroke-dasharray="6 5"`（周期 `11`，与 `-33/-22` 完美整除无缝循环） | `across`, `look for`, `think`, `become`, 重力虚线 |
| `anim-grip-left` / `anim-grip-right` / `anim-tug-down` | 物体欲往下滑，左右红弧向内兜住稳住 | 左右红弧分别挂 `left/right`，被托物体挂 `tug-down` | `hold`, `grasp`, `contain`, `retain` |
| `anim-spring-rod` / `anim-bend-ghost` / `anim-press-down` / `anim-spring-arc` | 受力压弯 → 弹性回弹过冲 → 稳稳立直 | `anim-spring-rod` 挂在包含竖杆和顶点的 `<g>` 上（确保有宽高让底部原点生效）；`anim-spring-arc` 加 `pathLength="100"` | `resilient`, `bounce`, `recover`, `yield` |
| `anim-thud` | 硬物受压轻微一顿、纹丝不动 | 配合参照词（如 `tough` 石块）形成强烈对比 | `tough`, `rigid`, `firm` |
| `anim-lock` | 红圈/红点从外略缩并清脆锁定落位 | 适合圆形/标靶/实心点 | `find`, `know`, `focus`, `pinpoint` |
| `anim-materialize` | 实心物体在红箭落点后由虚显实 | 配合 `anim-draw` | `get`, `make`, `become`, `create` |
| `anim-float` | 极轻柔的 3px 漂浮呼吸感 | 适合气泡、思绪、云朵 | `say`, `dream`, `drift` |
| `anim-accent-cue` | 红色目标词标签随核心瞬间微微提亮 | 挂在红色 `<text class="svg-accent anim-accent-cue">` 上 | 通用点睛 |

### 动效克制铁律
- **一卡一主戏**：只让代表目标词的核心物理动作动起来（最多配 1 处参照词轻对比），火柴人躯干与纸面文字始终沉静不动。
- **留足定格时间**：所有预设都在后 `25%~30%` 周期静默停留，让眼睛舒服看清完整意象。

## 8. 出图前自检（必须逐项核对）
- [ ] 是否只用了 `#1E1D1B`、`#C93B2B`、`#5E5A52` 三色（加透明/纸底填充 `#F5F2E9`）？
- [ ] 是否有清晰的“虚线 vs 实线”或“红箭 vs 灰箭”视觉对比？
- [ ] 图内是否画出了参照词锚点？
- [ ] 是否给核心物理动作挂上了语义化动效类（且 `anim-draw*` / `anim-spring-arc` 均带 `pathLength="100"`）？
- [ ] 所有元素坐标是否都在 `x ∈ [45, 595]`、`y ∈ [20, 210]` 且没有任何文字压线？
- [ ] 渲染完成后，**务必用 `read_file` 检查 `.png`（及 `--qa-strip` 生成的四帧动效缩略图）**，确认静止与运动各阶段均无错位或裁切。
