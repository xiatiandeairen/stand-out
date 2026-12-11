<div align="center">

# Stand Out

**A career skill for Claude Code and Codex: stand out in the top candidate pool, not just pass the JD.**

It sets a market bar for your years and target, digs the hard parts and your share out of each project,<br>
and writes Chinese and English resumes that must win a blind review before any PDF is produced.

[![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-d97757)](#install)
[![Codex skill](https://img.shields.io/badge/Codex-skill-black)](#install)
[![Python](https://img.shields.io/badge/python-3.11%2B%20stdlib-3776ab?logo=python&logoColor=white)](skills/stand-out/scripts/so.py)
[![Typst](https://img.shields.io/badge/PDF-typst-239dad)](skills/stand-out/assets/typst/resume.typ)
[![Skill language](https://img.shields.io/badge/skill%20text-Chinese-lightgrey)](skills/stand-out/SKILL.md)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-blue)](#license)

English · [简体中文](README.zh-CN.md)

[Quick start](#quick-start) · [Usage](#usage) · [Blind review](#blind-review) · [How it works](#how-it-works)

</div>

<br>

> **Demo not recorded yet.** Below is an illustrative exchange written from the skill's steps, with a made-up candidate; it is not a captured session.

```text
you    /stand-out Update my resume for this role: Senior Backend Engineer, payments platform.
       5+ years, distributed systems, owns reliability and on-call tooling.
agent  This run produces a Chinese and an English resume checked by blind review.
       I need: a deep-dive on your two core projects, then your sign-off on positioning. ~4 rounds.
       Market bar: version 0, calibrating from public career frameworks and target JDs first…
agent  Deep-dive, project "ledger migration" (5 questions):
       1. What made it hard? e.g. "no downtime allowed, 3 services wrote to the same table"
       ...
agent  Commit history shows most of the migration code under a teammate's name; you said you
       built it all. Which parts did you design, write, or drive?
you    I designed the dual-write plan and wrote the reconciliation job; she wrote the cutover.
agent  Positioning drafted against bar v1. Please confirm.
you    Looks right.
agent  Blind review: 3 reviewers ranked 5 anonymised resumes (yours + 4 synthetic).
       Target type: you are in the top half for all three; the interviewer flagged
       "cut p99 latency by 40%" as unsupported → answered from the project card, rewritten.
       Draft PDFs: build/…zh.pdf, build/…en.pdf (1 page each, keywords found). Finalise?
```

## Contents

- [Why Stand Out](#why-stand-out)
- [Quick start](#quick-start)
- [Install](#install)
- [Usage](#usage)
- [Blind review](#blind-review)
- [How it works](#how-it-works)
- [Privacy](#privacy)
- [Development](#development)
- [License](#license)

## Why Stand Out

You rewrite your resume against a JD and it reads fine, yet it doesn't stand out. A JD is only the minimum bar; strong candidates show the hard parts, the decisions and their own share, with evidence that holds up when an interviewer asks three follow-ups. And the person who wrote the resume can't judge it.

| Problem | What Stand Out does |
| --- | --- |
| You aim at the JD, which is only the floor | Builds a market bar (`market/bar.md`) for your years and target: pass line and top line per dimension, sourced from public career frameworks, public peer profiles and target JDs |
| Bullets read like a list of duties | One interview round per core project for the hard parts, options compared, trade-offs, your share and results; written up as a project card with answers to likely follow-ups |
| Claims you can't back up | Every resume line cites a fact (`ev = ["E12"]`) or something you said in the session; your share is checked against commit authorship; numbers that can't be verified are not written |
| Wanting to claim more than you did | Neither inflates nor drops it: shows how existing work maps to it, what data to fetch, and what to do next; the gap goes into `positioning.md` |
| You can't judge your own resume | Three reviewer agents rank it blind against synthetic candidates at the bar; no PDF until it passes for your target company type |
| Recruiters can't find you | Profile copy for LinkedIn, GitHub, Liepin, Boss Zhipin and Maimai with the same tagline and signature work first, plus a keyword self-check; PDFs are checked for a searchable text layer |

It does not post, apply, or log in to or edit any platform profile for you, does not coach interviews (project-card answers are yours to prepare with), and never invents or exaggerates experience.

## Quick start

```bash
git clone https://github.com/xiatiandeairen/stand-out.git
mkdir -p ~/.claude/skills
ln -s "$PWD/stand-out/skills/stand-out" ~/.claude/skills/stand-out
brew install typst        # for PDFs; other systems: https://github.com/typst/typst
```

Then in Claude Code:

```text
/stand-out My old resume is at <path>. Target: senior backend roles at large tech companies.
```

On the first run it creates your data directory from templates, then tells you what this run will produce, what it needs from you and roughly how many rounds it takes.

## Install

### Requirements

- Python 3.11 or later (the helper reads TOML with `tomllib`) and git. Standard library only.
- [Typst](https://github.com/typst/typst) to render PDFs (`STAND_OUT_TYPST` can point to the binary). The default template uses Helvetica Neue and PingFang SC, which ship with macOS; put your own `resume/template.typ` in the data directory to change the layout or fonts.
- An agent that can start subagents, for the three blind reviewers.
- Optional: `gh` to list your recent work when you only say "I did some things lately".

The skill instructions are written in Chinese, and its market framing covers three company types: large Chinese tech AI teams, AI-native startups, and overseas big tech.

### Claude Code

```bash
ln -s /path/to/stand-out/skills/stand-out ~/.claude/skills/stand-out
```

### Codex

```bash
mkdir -p ~/.agents/skills
ln -s /path/to/stand-out/skills/stand-out ~/.agents/skills/stand-out
```

Implicit invocation is turned off in both (`disable-model-invocation: true` in `SKILL.md`, `allow_implicit_invocation: false` in `agents/openai.yaml`): it runs only when you call it.

## Usage

There is one entry, `/stand-out`, followed by what you want in plain words:

| You say (examples) | What happens |
| --- | --- |
| `/stand-out update my resume for this role: <JD>` | The full resume run below, ending in draft PDFs; the JD is saved with the final version |
| `/stand-out what am I missing for this role: <JD>` | Your position against the bar and the JD, the gaps and how to close them, in `positioning.md` |
| `/stand-out I shipped v1.0 of my CLI, it has 120 stars now` | Records a new fact, asks whether it belongs in a project card, shows a before/after upgrade of resume and profile lines; changes only with your OK |
| `/stand-out let's deep-dive the <project> project` | One interview round of 4–6 questions, each with an example of how specific to be; writes or updates the project card |
| `/stand-out update my platform profiles` | Headline, summary and skill keywords per platform in `profiles/<platform>.md`, each with citations, plus which target keywords each one hits or misses |
| `/stand-out I did some things lately, log them` | Lists your recent commits (`git log`, `gh`) for you to pick from; commit titles are not passed off as results |
| `/stand-out I have 6 years now and I'm targeting staff roles abroad, recalibrate` | Raises the bar version and regenerates the synthetic candidates |

### The resume run

Every resume run goes through all steps, in order; a step that isn't done blocks the next one.

1. **Bar**: calibrate `market/bar.md` if it is new or your years or target changed; regenerate synthetic candidates when they lag the bar.
2. **Deep-dive**: every core project has a project card you confirmed, with your share matching the commit evidence or the difference agreed with you.
3. **Positioning**: `positioning.md` states where you sit against the bar, one line per company type on "why you", the gaps and how to close them; you confirm it.
4. **Writing**: rewrite `resume.zh.toml` and `resume.en.toml` in your writing profile (`style.md`); no empty `ev`; self-checked against the resume standards R1–R11.
5. **Blind review**: must pass for the target company type (see below); otherwise back to step 2 or 4, no PDF.
6. **Render**: `so.py render zh|en`, then read the PDF back: no Kangxi-radical characters in the text layer, page count fits your level, target keywords searchable.
7. **Confirm and finalise**: on your go-ahead, render the final version into `final/`; for an application, the JD text goes into `applications/<date-company-role>/jd.md`.
8. **Save**: commit the data directory locally.

The resume standards (one-page key content, result + number + method, judgement over duties, keywords that match the JD without copying it, and more) are in [`references/standards.md`](skills/stand-out/references/standards.md), each with its source or marked as an assumption.

### Where your data lives

Everything is local, in `$XDG_DATA_HOME/stand-out/` (default `~/.local/share/stand-out/`, override with `STAND_OUT_DATA`). It is a git repository; changes are committed locally and never pushed. `so.py init` creates it and keeps any file that already exists.

| Path | Holds |
| --- | --- |
| `facts.md` | The single source of truth: numbered facts (`## E12 · date · title`) with role, result, source and whether it may be made public |
| `positioning.md` | Tagline, 3 pillars, signature work, target keywords, "why you" per company type, position against the bar, gaps and how to close them |
| `style.md` | Your writing profile, copied from the default and edited from your feedback |
| `market/bar.md`, `jds.md`, `peers.md` | Market bar (versioned), calibration JDs, 5–10 public peer profiles with source and read date |
| `market/bench/*.toml` | 4–5 synthetic candidates at the bar, used in blind review |
| `projects/<project>.md` | Project cards from the deep-dives |
| `resume/resume.zh.toml`, `resume.en.toml` | Resume sources; edit these, never the PDF |
| `reviews/`, `profiles/`, `applications/` | Blind review results, platform profile copy, per-application JDs |
| `build/`, `final/` | Draft PDFs and blind packs (not committed); final PDFs (committed) |

## Blind review

The writer doesn't grade their own work. `so.py blind --target <target>` turns your resume and the synthetic candidates into the same plain-text format, strips names, contacts and synthetic markers, swaps identifying names listed in the resume's `blind_mask` for plausible aliases, and shuffles them into A, B, C…. The answer key is stored separately; reviewers never see it or the conversation.

| Reviewer | Looks for | Gives |
| --- | --- | --- |
| Top recruiter | A 30-second screen of the top third, then red flags: duty lists, unexplained adjectives, unclear share | A ranking per company type, a reason and red flags per resume |
| Technical interviewer | Three follow-ups on the 3 strongest lines of each: how, why this choice, what you did yourself; marks what can't be answered from the resume | A ranking per company type and the unsupported lines |
| Hiring manager | A level against the bar: pass line, between, top line | A ranking per company type and the level with reasons |

- **Pass line**: all three put you in the top half for the target company type, and the interviewer flags none of your lines as unsupported. Rankings for the other company types don't block delivery; the reasons go into `positioning.md`.
- **Flagged lines**: answered from the project card and rewritten so they hold up, or sent back to the deep-dive.
- **Leak check**: each reviewer guesses which resume is real. If they mostly guess right, the review is void and the synthetic candidates are rewritten to be just as specific.
- **Choosing between two versions**: single-round rankings swing, so `--versus <other>.toml` puts only the two versions in the pack; switch only if at least two of three reviewers pick the new one.

## How it works

```mermaid
flowchart LR
    U["/stand-out ..."] --> A["Agent decides<br/>bar, interview questions,<br/>wording, use of reviews"]
    A <--> S["so.py<br/>status · render · blind · save"]
    S <--> D[("local data dir<br/>git repo")]
    A --> R["3 blind reviewer<br/>subagents"]
    S -- "anonymised pack" --> R
```

- The agent makes every judgement; `so.py` supplies facts and capabilities: `status` (fact counts, facts not yet cited anywhere, whether the resume is stale, bar and bench versions), `render`, `blind` and `save`.
- `so.py` prints one JSON object per command. Exit codes: `0` success, `1` failure (with `error`), `2` wrong usage.

## Privacy

- Everything is written only to the data directory; the skill doesn't copy or move files elsewhere. Copying a final PDF out is up to you.
- It reads your work repositories or documents only within what you allow. Only resume-level summaries go into the data directory; internal numbers, internal names, code and document text are written only after you say they can be made public, and that is recorded with the fact.
- Peer profiles come from public pages, with source and read date; it does not log in to LinkedIn to search people.
- `so.py` makes no network requests. The agent uses the web for public sources (career frameworks, peer pages, platform help pages) when calibrating the bar or writing profiles.

## Development

```bash
python3 -m unittest discover -s tests     # so.py behaviour, in a temp directory; the PDF test is skipped without typst
```

[`evals/run.py`](evals/run.py) checks the skill's behaviour by injecting a version of `SKILL.md` into an agent session and playing the scenarios in [`evals/scenarios.json`](evals/scenarios.json) against the sample data in `evals/fixtures/sample/`. When changing the skill, run it on `HEAD` before and on `work` after, and compare the two.

## License

Licensed under either of [Apache License, Version 2.0](LICENSE-APACHE) or [MIT license](LICENSE-MIT) at your option.
