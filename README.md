# Agent skills

English · [繁體中文](README.zh-TW.md)

Agent skills I use and trust, in one place. Each lives in `skills/<name>/` with its own `SKILL.md`;
the folder name is the skill's name.

## My skills

Documented in English and Traditional Chinese; they answer in the language you write in.

| Skill | What it does | Origin |
| --- | --- | --- |
| [`brand-design-system`](skills/brand-design-system/) | Three distinct logo concepts, approved brand identity, offline HTML design system with the actual logo, UI foundations, components, JSON tokens and ZIP. | Mine |
| [`store-screenshots`](skills/store-screenshots/) | App Store / Google Play screenshot sets: benefits found in the code, a storyboard you approve before anything renders, exact store sizes from real app screens, a gate and a critique. Localized. | Redesigned from [adamlyttleapps](https://github.com/adamlyttleapps/claude-skill-aso-appstore-screenshots) with ideas from [taste-skill](https://github.com/leonxlnx/taste-skill), [shots](https://github.com/hypersocialinc/shots), [store-screenshots](https://github.com/LeeHueeng/store-screenshots) |
| [`humanizer-zh`](skills/humanizer-zh/) | Takes the AI flavour out of Chinese text for Taiwanese readers: 49 patterns, full-width punctuation, mainland-term glossary, plus a mechanical checker. | Built on [nagameTW/formosa-humanizer](https://github.com/nagameTW/formosa-humanizer), MIT |
| [`grill-me`](skills/grill-me/) | Stress-tests a plan before you build: asks about major and medium decisions as pick-an-option questions, follows up on what each answer changes, decides only the small stuff, writes an ADR when one is earned. | Adapted from Matt Pocock's [`grill-with-docs`](https://github.com/mattpocock/skills), MIT |
| [`peer-review`](skills/peer-review/) | Reviews a branch on two separate axes, Standards and Spec, with another model as the reviewer (Antigravity first, then Codex or Claude). Pulls the spec from GitHub issues or Azure DevOps work items. | Adapted from Matt Pocock's [`code-review`](https://github.com/mattpocock/skills), MIT |
| [`correct`](skills/correct/) | Finds the mistakes agents keep repeating in a repo and makes each impossible: architecture, types, a lint whose error names the fix, a test, an agent hook, docs last. Every new check is proven against a real past mistake. | Adapted from Lauren Tan's [`correct`](https://github.com/cursor/plugins/tree/main/pstack/skills/correct) (pstack), MIT |
| [`web-validate`](skills/web-validate/) | Checks a deployed page in a real browser and brings back screenshots, public or behind a login the agent can't do (SSO with passkeys, a password): you sign in once by hand, the agent works on a copy of that profile. A setup gate installs agent-browser and walks you through the first login. | Mine |
| [`pr-evidence`](skills/pr-evidence/) | Puts proof into a GitHub PR: picks GIF > before/after screenshots > logs by what the task changed, records iOS simulator, Android emulator or browser, makes a small GIF, and attaches it on the PR's branch under docs/pr/<n>/, kept in the repo as a record. | Mine |
| [`mobile-app-design`](skills/mobile-app-design/) | Designs a native iOS (SwiftUI) and Android (Compose) app as a whole: brief, screen map and flows, a visual identity of its own (steers clear of overused default looks, with a palette checker), tokens and components in DESIGN.md, every screen in every state, each platform's own idiom. | Mine |
| [`mobile-layout-stability`](skills/mobile-layout-stability/) | Finds and fixes layout shift across every screen of an iOS or Android app (skeleton vs content, late controls, jumping lists, lost scroll) and proves it with a loading-vs-loaded screenshot checker. | Mine |
| [`mobile-analytics`](skills/mobile-analytics/) | Tracking and dashboard standard for consumer iOS and Android apps on Firebase / GA4: one shared tracking plan (events, privacy, metric definitions), a fixed dashboard set from acquisition to retention and revenue, a from-zero Firebase / GA4 / BigQuery setup checklist, Sentry (or Crashlytics) crash reporting, and a checker that holds both codebases to the plan. | Adapted from [Accoil/product-tracking-skills](https://github.com/Accoil/product-tracking-skills), MIT |
| [`mobile-cert-pinning`](skills/mobile-cert-pinning/) | Certificate pinning for iOS and Android apps that call your own backend: pins every root your TLS provider may use (Cloudflare list included), one list for both platforms, a checker for drift, a debug-overrides trap and expiry, a daily live-chain check, and a wrong-pin test before shipping. Also audits existing apps. | Mine |
| [`aso-score`](skills/aso-score/) | Scores an App Store or Google Play listing like AppTweak's ASO Score: red/yellow/green per element, Texts / Visuals / Details sub-scores and the overall score (within about 3 points of AppTweak), the three fixes worth the most with the score recomputed after each, and keyword-field checks. | Mine |
| [`app-store-release`](skills/app-store-release/) | One iOS release flow on GitHub Actions: merge into main ships TestFlight, a `vX.Y` tag submits for review. Commit-count build numbers, store text in the repo written through the App Store Connect API, pre-submit checks that stop before any write, and a read-only rehearsal that is safe even while a version is in review. | Mine |
| [`api-latency`](skills/api-latency/) | Keeps every request a person waits for under one second: finds where the time goes (distance × queries in a row, rarely data size), backend and app rules that fix it, and a round-trip counter for Cloudflare Workers + D1. | Mine |
| [`internal-platform-design`](skills/internal-platform-design/) | For internal platforms many services plug into (the OpenObserve / Grafana / Langfuse kind), not consumer web apps: services as the first dimension (registry, alias rules, onboarding path), standard ingest and pull integrations, one query layer under every page, built-in pages as copyable dashboards, every state designed (first sync, no data vs zero, plain errors), honest numbers, and independent PM review rounds scored until 8/10. | Mine |

### What they make

**store-screenshots**: the example set, as it appears in search results on light and dark (mock app).

![store-screenshots example set](docs/images/store-screenshots-sheet.webp)

**grill-me**: a round of questions in Claude Code's dialog, after it has read the code.

![grill-me question](docs/images/grill-me-question.webp)

## Vendored skills

Copied unchanged with their licences. The taste-skill classics are opt-in: they run only when
called by name (`/minimalist-ui`).

| Skill | What it does | Origin |
| --- | --- | --- |
| [`ip-as-logo`](skills/ip-as-logo/) | Extremely simple, cute mascot characters that work as a logo: three directions, six candidates, a dominant lower-left composition. | [s1dashu/ip-as-logo-skill](https://github.com/s1dashu/ip-as-logo-skill) |
| [`humanizer`](skills/humanizer/) | Removes signs of AI-generated writing from English text (Wikipedia's "Signs of AI writing"). | [blader/humanizer](https://github.com/blader/humanizer) |
| [`high-end-visual-design`](skills/high-end-visual-design/) | Calm, polished UI: soft contrast, whitespace, spring motion. | [taste-skill-classics](https://github.com/Leonxlnx/taste-skill-classics) |
| [`minimalist-ui`](skills/minimalist-ui/) | Editorial product UI with a restrained palette and crisp structure. | taste-skill-classics |
| [`industrial-brutalist-ui`](skills/industrial-brutalist-ui/) | Hard mechanical language: Swiss type, sharp contrast, experimental layout. | taste-skill-classics |
| [`gpt-taste`](skills/gpt-taste/) | A stricter variant for GPT and Codex: layout variance, AIDA structure, GSAP motion. | taste-skill-classics |
| [`stitch-design-taste`](skills/stitch-design-taste/) | Rules for Google Stitch, with an optional `DESIGN.md` export. | taste-skill-classics |
| [`design-taste-frontend-v2-experimental`](skills/design-taste-frontend-v2-experimental/) | The single-file, dial-driven taste-skill that was the default before v2. | taste-skill-classics |
| [`design-taste-frontend-v1`](skills/design-taste-frontend-v1/) | The original taste-skill. | taste-skill-classics |

### What they make

**ip-as-logo** (from the upstream repo):

![ip-as-logo examples](skills/ip-as-logo/assets/ip-as-logo-wall.webp)

**taste-skill classics**: the same brief (Harbor, a shared grocery and dinner-planning app) built
with each skill, top 1800px at 1440px wide. Pages made for this README, not by the upstream author.

<table>
<tr><td width="50%"><img src="docs/images/taste-high-end-visual-design.webp" alt="high-end-visual-design"><br><code>high-end-visual-design</code> · Calm, polished</td><td width="50%"><img src="docs/images/taste-minimalist-ui.webp" alt="minimalist-ui"><br><code>minimalist-ui</code> · Editorial minimal</td></tr>
<tr><td width="50%"><img src="docs/images/taste-industrial-brutalist-ui.webp" alt="industrial-brutalist-ui"><br><code>industrial-brutalist-ui</code> · Industrial brutalist</td><td width="50%"><img src="docs/images/taste-gpt-taste.webp" alt="gpt-taste"><br><code>gpt-taste</code> · GPT taste</td></tr>
<tr><td width="50%"><img src="docs/images/taste-stitch-design-taste.webp" alt="stitch-design-taste"><br><code>stitch-design-taste</code> · Stitch DESIGN.md</td><td width="50%"><img src="docs/images/taste-design-taste-frontend-v2-experimental.webp" alt="design-taste-frontend-v2-experimental"><br><code>design-taste-frontend-v2-experimental</code> · taste v2 experimental</td></tr>
<tr><td width="50%"><img src="docs/images/taste-design-taste-frontend-v1.webp" alt="design-taste-frontend-v1"><br><code>design-taste-frontend-v1</code> · taste v1</td></tr>
</table>

## Install

```bash
npx skills add SammyLin/skills --global                        # everything, every project
npx skills add SammyLin/skills -s store-screenshots --global   # one skill
npx skills add SammyLin/skills -l                              # list what's here
```

Or as a Claude Code plugin: `/plugin marketplace add SammyLin/skills`.

## Update

On each machine, after a push:

```bash
npx skills update -g
```

Edit skills in a clone of this repo, never in the installed copy; the next update overwrites it.

## Adding a skill

1. `skills/<name>/SKILL.md` with `name` and `description` frontmatter; the folder name equals `name`.
2. A row in the tables here and in `README.zh-TW.md`.
3. My own skill: a `README.md` and a `README.zh-TW.md`.
4. A skill that makes something visual: an example image in `docs/images/`, shown in both READMEs
   (images live outside `skills/` so installs stay small).
5. Someone else's skill: only if its licence allows it; keep its `LICENSE` in its folder and credit
   the origin.

## Licence

MIT (see `LICENSE`). Vendored skills keep their own licence in their folder.
