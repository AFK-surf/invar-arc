# Wave 6A parity: the 22 Arc v2 AI components

Overview: [`shots/w6a-light.png`](../../shots/w6a-light.png), [`shots/w6a-dark.png`](../../shots/w6a-dark.png) (all 22
Arc v2 AI components at rest, default `.Blue` accent, 2× scale). All metrics below were rendered from commit
`1f111eb78fbba63b976cbcccc637bfc9cf31cb64` (`1f111eb`), where every AI component is routed single-source through `arc_showcase::preview_for_slug(slug)`.

> **Catalogue note:** Eight v1-only slugs from the earlier 30-component Wave 6A sheet (`reasoning-block`, `ghost-text`,
> `speech-player`, `meeting-summary`, `reply-draft`, `agent-handoff`, `smart-form-fill`, and `tldr-toggle`) are no
> longer part of the Arc v2 222-component catalogue (`catalog/components.json`) and are not rendered by `v2-components-all`.

## Method

- **Reference:** Live `https://uiarc.dev/components/<slug>` v2 `.Blue` captures (light and dark, 2×) under
  `components/<slug>/<theme>/rest.png`.
- **Invar:** `ARC_SHOTS_SET=v2-components-all` ([`packages/arc_shots/src/v2_components_all.pion`](../../packages/arc_shots/src/v2_components_all.pion))
  renders each component from `arc_showcase::preview_for_slug(slug)` at the exact reference canvas dimensions with
  `.Blue` accent at 2× native scale (Metal on macOS).
- **Compare (`1f111eb`):** Whole-canvas half-size grayscale `|diff| > 24/255` alongside non-background
  `content_diff24` (half-size RGB `|diff| > 24` inside union non-background bbox (`bg_tol=6`, `blank_pct=0.3%` with
  tiny-icon exemption `ref_ink < 2.0% && cand_ink >= 0.2%`)). All 22/22 AI component pairs are exact pixel-dimension
  matches with **0 blank renders**.

## Metrics (`1f111eb`, 22 Arc v2 AI components, `.Blue`)

| Component | Light `diff24` (`content`) | Dark `diff24` (`content`) |
| --- | ---: | ---: |
| `agent-status` | **0.71%** (0.73%) | **0.69%** (0.71%) |
| `tool-call` | **1.82%** (1.83%) | **1.73%** (1.75%) |
| `agent-plan` | **7.20%** (7.30%) | **7.06%** (7.14%) |
| `agent-timeline` | **6.21%** (6.84%) | **4.91%** (6.32%) |
| `context-window` | **7.24%** (8.37%) | **6.80%** (7.72%) |
| `source-cards` | **7.89%** (7.90%) | **7.59%** (7.61%) |
| `model-card` | **7.23%** (7.52%) | **7.25%** (7.54%) |
| `ai-workflow` | **7.48%** (7.76%) | **7.20%** (7.75%) |
| `code-suggestion` | **11.01%** (16.64%) | **8.71%** (10.40%) |
| `response-feedback` | **4.33%** (4.33%) | **4.29%** (4.29%) |
| `generation-stats` | **1.73%** (1.78%) | **1.66%** (1.72%) |
| `dictation-button` | **1.82%** (1.85%) | **1.77%** (1.82%) |
| `image-generation` | **3.36%** (3.63%) | **2.93%** (3.57%) |
| `pii-redaction` | **6.56%** (6.65%) | **6.57%** (6.66%) |
| `provider-keys` | **3.91%** (4.20%) | **3.73%** (3.89%) |
| `llm-cost-calculator` | **8.46%** (8.87%) | **8.31%** (8.88%) |
| `ai-translate` | **5.75%** (5.81%) | **5.63%** (5.70%) |
| `connector-setup` | **4.79%** (4.92%) | **4.53%** (4.71%) |
| `enrich-column` | **5.69%** (5.76%) | **5.54%** (5.61%) |
| `ticket-router` | **5.20%** (5.26%) | **5.01%** (5.08%) |
| `ask-your-data` | **3.58%** (3.63%) | **3.39%** (3.47%) |
| `agent-cursor` | **11.31%** (11.89%) | **10.83%** (11.27%) |

See [`docs/parity/v2-components.md`](v2-components.md) for the full 222/222 light and dark `.Blue` summary statistics.

## Highlights

- **`ai-workflow`**: Uses v2 defaults (`title="Support triage"`, `description="On new email"`, `auto_play=false`), soft
  accent `Urgent` branch pill, hover-only `×`, and `"5 steps, test runs are simulated"` footer (`7.48%` L / `7.20%` D).
- **`image-generation`**: Uses v2 resting empty dotted canvas (`auto_generate=false`) with `[Villa] [Drive] [Island]`
  prompts and soft accent active chips (`3.36%` L / `2.93%` D).
- **`connector-setup`**: Resting `2 of 8 connected` state without forced syncing callback, soft accent count pill, and
  62 pt rows (`4.79%` L / `4.53%` D).
- **`ask-your-data`**: Persistent `Generated SQL` bar, `9 pt` send radius, and vertical `↳` suggestion rows
  (`3.58%` L / `3.39%` D).
- **`tool-call`**, **`provider-keys`**, **`pii-redaction`**, **`generation-stats`**, **`dictation-button`**: Single-source
  showcase previews render at `1.66%–6.57%` matching live v2 `.Blue` captures.

## Kept differences

| Component | Difference | Why it stays |
| --- | --- | --- |
| all | Brand and product marks (Gmail, Slack, GitHub, Stripe, model makers) use generic glyphs or letter discs | No third-party brand artwork bundled |
| all | Model and assistant names are fictional (`Atlas 5`, `Nimbus 6`, `Orbit 4`, `Delta 4`) | Public-repository hygiene |
| all | Sample email addresses and consoles use RFC 2606 reserved domains (`example.com`, `.example`) | Public-repository hygiene |
| all | People avatars use procedural Catmull-Rom portrait spheres via `arc_parts::portrait_avatar` (fitted colour grids from `avatar_gen.pion`, clipped under a shared glass layer; distinct from the 37 bundled Apache-2.0 WebP photos in `assets/photos/NOTICE.md`) | Procedural glass portraits avoid bundling personal headshots |
| `tool-call`, `source-cards`, `context-window`, `enrich-column`, `ticket-router`, `ask-your-data`, `agent-cursor` | Card-corner controls and inner boxes follow Invar's concentric-corner and first-line alignment rules | Shared UI craft gate |
| several | Icon-only buttons keep a 36 pt minimum hit target where the reference draws 28–32 pt | Arc's minimum target size |
| `ai-workflow` | Uses a vertical rail builder matching the specification rather than curved node-graph edges | Specification wins over the initial brief |
| `agent-cursor` | Cursors move on straight eased paths without continuous idle drift; simulation offset differs slightly at frame 20 | Keeps idle cards free of per-frame work |
| `connector-setup`, `enrich-column`, `ticket-router`, `ask-your-data` | Simulated runs advance on deterministic local timers that differ by a few frames from live browser captures | Component stand-in timing |
| `code-suggestion` | Live reference capture is caught mid-generation (`Reading fetch-invoice.ts`, `+0 -0`, `Stop` button); candidate renders the settled suggestion state with `arc_tokens` syntax/diff tints | Phase mismatch in reference capture |
| `model-card` | Benchmark bars display sample scores (`80.9% / 76.3% / 72.0%` on SWE-bench) | Shows filled benchmark bars at rest |
