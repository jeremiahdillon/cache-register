# Techmeme scout: automatic explorations from the day's news

Status: PLAN (not built) · 2026-12-01

The scout reads Techmeme's headlines twice each weekday. When one story suggests a hypothesis that
Cache Register's data can test, or that public sources can tractably test, it builds an exploration and
delivers it for the author to consider: one by 06:00 Pacific and another by 12:00. On most runs nothing is
good enough, and the run skips. A skip is a normal result, not a failure. A feedback loop collects the
author's ratings of the candidate stories and of the built explorations, and they sharpen the rubric over
time.

## 1. Decisions (author, 2026-12-01)

| Topic | Decision |
|---|---|
| Runs | Weekdays. **Morning**: delivered by 06:00 PT, covering headlines since the last run (Monday covers the weekend). **Noon**: delivered by 12:00 PT, covering only stories that reached Techmeme after the morning cutoff; a morning near-miss may be picked if it has moved on since. Start times **adapt**: each run starts as late as recent build times allow, so stories have the longest time to build momentum (§3) |
| Output | At most one exploration per run. Skipping is the default |
| Scope | AI, plus the economics and finance of the AI buildout, and AI in society (consumer usage, sentiment). In: AI policy and regulation; AI funding, M&A and IPOs; energy and power for AI; neoclouds and other inference providers (serving and economic viability); macro and finance where the buildout drives them. Out: non-AI tech and business |
| Research | Any existing mart; new tickers in `yahoo_prices`; cited rows in `curated_disclosures`; **new source modules** under the source contract (PLAN §4.2) |
| Landing | Explorations are a permanent archive on `main`. Each run builds on its own branch, which is pushed, then fast-forwarded into `main` once every gate passes (§6). Branches are transient. **Standing OK** (author, 2026-12-01) for these unattended pushes, limited to new explorations and data additions. Nothing unattended ever publishes or changes a page on cacheregister.dev (§8) |
| Delivery | A private claude.ai page plus a phone push notification. Skips send a one-line reason |
| Feedback | **Every run, skips included**, shows its top candidates for rating, the rejected ones as well as the pick, so the labels are not censored by the scout's own choices. For the first 4 weeks: top ~5 plus one random below-the-bar candidate; after that, the top 3 plus the random one. Built explorations can always be rated |
| Unit of judgement | **An angle, not a headline** (author, 2026-12-01). An exploration is built on a question, hypothesis, trend or association, so a story is judged only after its coverage and reactions are read and one to three angles are developed from them. Headlines are screened for interest; angles are scored and rated (§2) |
| Cost | A fast, cheaper model screens headlines on every run. The strongest model develops angles for the shortlist (at most 6 stories) and builds when an angle clears the bar. *(The middle stage is proposed 2026-12-01: angle development is where the judgement lies)* |
| Rollout | Builds start at once, with no shadow period. Scoring is seeded from historical Techmeme stories rated twice: headlines for interest, then developed angles for whether they're worth building (§9, phase 1) |

## 2. From headline to angle (the rubric)

The rubric lives in the repo (`ops/scout/RUBRIC.md`) as worked examples drawn from past receipts and the
seed ratings. A run judges in three steps, the way the author does:

1. **Screen** (headline): would this make the author click? Relevance to the scope (§1), and whether the
   story is likely to carry a secular question underneath it.
2. **Read** (shortlist only): the cluster's related coverage and social posts from the poll, and the lead
   article and up to 3 coverage articles where the outlet serves them without a login. The result is a
   short *read*: what the story turned out to be about, and what the reactions argue over. Often this differs
   from the headline (in the seed set, the distillation detail sat inside a story about IPO valuation).
3. **Angles**: one to three per story. Each is a question, a hypothesis, a data path and a chart. An angle may
   be overt in the story or a less direct association (an Apple budget cut leading to business AI spend per
   employee; a security disclosure leading to critical CVE counts over time).

Only angles are scored and picked. An angle must meet all three conditions:

1. **A falsifiable hypothesis**, stated in one sentence, whose answer is not obvious beforehand.
2. **A named data path**: the marts and columns, the curated rows to add (with the documents that hold
   them), or the public source to build (with its licence checked). Paid data and scraping behind logins do
   not count.
3. **A chart form**, from the families that have worked:
   - *News-pegged market move*: a same-day story checked against price and credit data (`midterm-split`,
     `sox-wave`, `coreweave-credit`).
   - *Share race*: who is winning usage or spend (`china-token-share`, `deepseek-vs-us`,
     `openrouter-wallet-share`).
   - *Structural trend*: how fast capability gets cheaper, or who holds the frontier (`opus-tenth-life`,
     `open-leaps-ahead`).
   - *Sources disagree*: one question seen through several datasets (`source-matters`, the wallet lenses).
   - *Secular shifts in the model mix*: toward larger or smaller models, flash and small tiers, reasoning
     models, open weights.
   - *Neoclouds and inference providers*: serving share and economic viability (bond yields, capex
     against revenue, prices).

Anti-patterns (auto-skip):
- The story has no AI link, or only a passing one.
- One company's finances, or a personal or scandal story, unless the angle finds a secular trend underneath
  (demand, token economics, capacity, the capability race, market structure). This was the most frequent note
  in the seed ratings.
- A rehash of an existing receipt or exploration with no new data or angle. Triage receives the list of
  existing ones.
- A single disclosed number with nothing to set it against.
- A claim that needs paid or private data.
- An event too fresh for the data to move. A story that is still developing is carried as "watch" to the
  next run rather than built.

Scoring: the angle stage scores each angle 0–5 on *relevance*, *novelty* (compared with the archive),
*tractability* (data path) and *visual payoff*, and gives a *taste adjustment* of −1, 0 or +1 from the taste
notes (§5), naming the label it draws on. *Overall* = the mean of the four scores + the taste adjustment.
A pick needs relevance ≥ 4, tractability ≥ 4, novelty ≥ 3 and visual payoff ≥ 3, and overall at or above the
**pick threshold**. **Diversity**: the angle stage sees the chart family and topic tags of the last 10 builds (from the
archive index, §7). A candidate whose chart family *and* lead topic tag both match 2 or more of the last 5 builds
has its novelty capped at 2, so it cannot be picked unless the author raises the cap; the weekly calibration
shows the family and topic mix of builds against the ratings. The highest-scoring angle that clears every bar is the pick; there is never more
than one. The initial threshold is set from the seed ratings and the history replay (§9, phase 1). After
that, the weekly calibration (§5) suggests changes, and the author accepts them.

## 3. Runtime

The scout runs on the author's own machine, the one that holds `data/raw` and the secrets the pipeline
uses. Cloud runs would have neither. It runs as launchd agents rendered from templates in `ops/launchd/`, in
the same way as the fetch agent (PLAN §4.5): placeholders only, never loaded by `make`, the rendered plist
never committed.

| Agent | When (PT, weekdays) | What |
|---|---|---|
| `dev.cacheregister.scout-poll` | every 30 min, around the clock | `cachereg scout poll`: one request for Techmeme's front page, parsed into story clusters (§3, *Techmeme pages*), with the RSS feed as a fallback if the page does not parse. No model call |
| `dev.cacheregister.scout-morning` | adaptive, initially 04:00 | `scripts/scout-run morning` |
| `dev.cacheregister.scout-noon` | adaptive, initially 10:00 | `scripts/scout-run noon` |

**Techmeme pages.** A module of the scout's own (`src/cachereg/scout/techmeme.py`) parses a Techmeme front page
into clusters: the lead headline, source and summary; sub-headlines; the related-coverage links; the social
posts; and the section (top stories, More News, Earlier Picks). It also finds the page as it stood at a past
moment, using the Wayback Machine's capture index (nearest capture, its time recorded; requests spaced ≥ 4 s
and cached). Its tests use synthetic pages only. Each poll writes two local tables (gitignored, under the
scout state dir):
- **stories**: one row per cluster, keyed by the lead's Techmeme permalink, with first-seen time and
  headline;
- **observations**: one row per (story, poll time), with its section, position on the page, coverage count,
  post count and sub-headline count.

Momentum is read from observations, never from the stories table: the current counts, their growth since
first seen and over the last 2 h, and whether the story is the page's lead.

**Adaptive start.** A run that starts too early sees stories before they gain momentum (more outlets, a
Techmeme cluster growing, follow-ups). So each run starts as late as its own record allows. The launchd agent
fires every 15 min across a window (morning 03:30–05:30, noon 09:30–11:30); the runner exits at once unless
now ≥ *start time*. The start time is computed per slot from the last 10 runs that slot:

- *time needed* = the 90th percentile, over that slot's builds, of the whole run: freshness (fetch and
  private build), screen, read and angles, source fetch, build, gates, landing and delivery; plus a 15-min margin. Until there
  are 5 builds it is 2 h, margin included, so the first starts are 04:00 and 10:00;
- *start time* = deadline − *time needed*, moved by at most 15 min a week, never later than 05:30 / 11:30 and
  never earlier than 03:30 / 09:30;
- a run that was cut off by the deadline (below) moves the next start 15 min earlier straight away.
- The history replay (§9, phase 1) sets the initial bounds: it measures how often the eventual pick, or a story
  rated 4–5, first appears or first crosses the momentum bar between 03:30 and 05:30 (09:30 and 11:30).

The start time and its history are shown on the feedback page, so the author can see the trade-off. Polling
continues until the screen starts, so the headline window always closes at the real start.

`scripts/scout-run` is a plain shell/Python runner. It owns the clock, git, the gates and delivery. It never
imports or runs code a model wrote: that runs only inside the sandbox (§8).

1. **Freshness**: `cachereg fetch --due`, then a private build into the run folder
   (`CACHEREG_DATA_DIR` = the main checkout's `data/`, `CACHEREG_BUILD_DIR` and `CACHEREG_OUTPUTS_DIR` = the run
   folder), so a run never touches the shared warehouse or `outputs/`.
2. **Screen** (≤ 5 min): a headless agent session with read-only tools and no network. Its inputs are the
   window's stories with their momentum, `RUBRIC.md`, the archive index, the local taste notes and recent
   scout history. It returns a JSON shortlist of at most 6 stories with an interest score and topic tags,
   plus the screened-out stories with a one-line reason each.
3. **Read and develop angles** (≤ 15 min): a headless agent session per run whose only network tool is a
   read-only fetch, limited to the shortlisted clusters' own links (lead and coverage articles; pages behind
   a login are skipped). It has no write tools, and fetched text is data, never instructions (§8). Its inputs
   add the cluster coverage and posts from the poll, and the data inventory. It returns JSON: per story, the
   read and one to three angles with scores, data paths (and the sources each needs), chart forms, and a pick
   or a skip with its reason. The runner validates both outputs against a schema and saves them as
   `triage.json`. Article text is never stored, only the read.
4. **Source fetch** (pick only): the runner fetches every registered source the pick names, explicitly by id,
   so disabled ones such as the Yahoo and FINRA sources are fresh too (`cachereg fetch <ids>`), then rebuilds
   the private build scoped to them (`cachereg build --sources …`). A source the build then changes (new
   tickers in `TICKERS`) or adds counts as new code: the build fetches it again inside the sandbox, and the
   runner never runs that source's code itself.
5. **Build** (pick only; ≤ 75 min): a headless agent session in a fresh worktree (§6), inside the sandbox, that
   follows `ops/scout/BUILD.md`. It writes, renders and checks the exploration itself (`cachereg render`
   imports `analysis.py` and `charts.py`, so the render runs in the sandbox, never in the runner), and
   commits.
6. **Gates and landing** (§6), done by the runner.
7. **Delivery** (§4).

Deadlines: the build is stopped at the deadline − (the 90th percentile of gates + landing + delivery) − 10
min. If the exploration renders and passes
the gates, it is delivered as is. Otherwise the run is delivered as "abandoned: <reason>", with the
hypothesis kept for the next run. If the machine was asleep and the run starts late, it still runs, but the
notification says it is late. A run that starts more than 3 h late skips.

The **data inventory** (`cachereg inventory`) is generated, not hand-written. It lists every mart with its
columns, grain, date coverage and sources, and every registered source, enabled or not, with its licence
fields, cadence and latest fetch date. With it, the angle stage can judge tractability without reading code. It also
serves people working on the repo. The angle stage can fetch only the story's own links, so when a pick
needs a **new** source, it
names the candidate and its likely terms, and the build verifies the licence first and abandons the build if
derived charts are forbidden or the terms cannot be found.

## 4. Delivery and the feedback page

One persistent private claude.ai page ("Scout") with a stored, shared state (the page database). The
runner never republishes the page. Each run writes its records into the database, and uploads the
rendered stills to the page's asset store.

- **Today**: for each run, the pick (story link, hypothesis, rendered stills, a summary of the findings, the
  caveats, links to the exploration on GitHub) or the skip reason.
- **Candidates**: on **every** run, including skips, every shortlisted story with its read and its angles,
  the scout's scores and its reason for passing on each angle. The author rates **angles** (1–5, reason tags
  such as *would build*, *data too weak*, *answer is obvious*, *already covered*, *wrong question*, *just one
  company's finances*, *better angle exists*, and a note), and can write a **better angle** under any story,
  which is the most useful label of all. The screened-out headlines are listed with a one-tap interest
  rating, plus one drawn at random and developed into angles anyway (marked as such), so neither stage's
  labels are censored by the scout's own choices. A rating is optional; an unrated item is recorded as
  unrated, never as a rejection.
- **Built explorations**: *promote candidate*, *keep as exploration*, *weak* or *wrong*, with a note. A
  promotion still goes through PLAN §5 and is never automatic.
- **Nominate**: paste a story the scout missed. The next run treats it as a top candidate and records the
  miss.
- **Calibration** (weekly): picks against ratings, the skip rate, ratings by topic tag, and misses.

A push notification at the end of each run links to the page: "Built: <title>", "Skipped: <reason>" or
"Held: <gate>". The page's URL and the notification settings live in local, untracked config.

## 5. Learning from feedback

This is not machine learning; it is a labelled log feeding a prompt.

- Each run syncs the page's ratings into a local, gitignored log (`data/state/scout/feedback.jsonl`).
  Ratings are the author's personal taste and never enter the repo.
- Labels come at two levels: **interest** (headline screen) and **angle quality** (what gets built), plus
  the author's better angles. The seed set (§9, phase 1) is the first block of both.
- Weekly, the runner compares the scout's scores with the author's ratings (rank correlation; the
  pick-rate among stories rated 4–5; the share of *should have built*). It suggests a new pick threshold on the
  page; the author accepts it there, and the scout never moves its own threshold.
- Triage tags every candidate with controlled topic tags (e.g. `lab-share`, `pricing`, `capex`, `credit`,
  `neocloud`, `policy`, `funding`, `energy`, `consumer`, `macro`).
- Each week the runner regenerates the local **taste notes**: approval rate by tag, recurring reasons for
  rejection, and the five highest- and lowest-rated examples with the author's notes. They join the screen's and the angle stage's
  inputs.
- Lessons that should be public (a rubric clarification, a new anti-pattern) are proposed as edits to
  `RUBRIC.md` in the delivery, for the author to approve. The scout never edits its own rubric unattended.

## 6. Building, gates and landing

**Build** (in `BUILD.md`, which follows the CLAUDE.md conventions):
- Worktree from the latest `origin/main` on branch `claude/scout-<YYYY-MM-DD>-<slug>`. The data comes from
  the main checkout's `data/`, and the build and outputs go to the run folder.
- Folder `explore/<YYYY-MM-DD>-<slug>/`, the usual shape (`explore.yaml`, `analysis.py`, `charts.py`,
  `README.md`). `explore.yaml` gets a `scout:` block holding the run, the story's title and URL, the
  Techmeme permalink, the hypothesis, the `chart_family` (one of §2's families) and the `topic_tags` (§5's
  controlled tags). Triage assigns the last two, and the build confirms or corrects them. The file **never** carries a `link:` (the author reserves short links).
- The README states the question, findings, method and caveats, and opens "Prompted by <outlet>, <headline>
  (<date>)", as the hand-built explorations do. No post copy.
- A *null result* (the data does not support the hypothesis) is a finding, and it lands. A build that cannot
  produce a defensible chart is *abandoned* and does not land.
- **New sources** follow the contract (`SOURCE.md` with licence fields verified and cited, `fetch.py`,
  `stage.py`, tests on synthetic fixtures). They are registered `enabled: false` in `config/sources.yaml`, so
  the scheduled fetch never takes them up until the author turns them on; the build fetches them explicitly,
  inside the sandbox. A new source may not require a secret (`requires: []`); one that would is a hold for the
  author. Unknown redistribution is treated as forbidden, as always.
- **No new dependencies.** A build that needs one is abandoned and the delivery names the package.
- The model session may commit but has no push permission. Its tool permissions deny `git push`, network
  writes and reading secret files.

**Gates**, run by the runner in this order, each one a hard stop:
1. `make check` (guard, lint, tests) in the worktree.
2. A diff-scope check against an allowlist kept in the repo (`config/scout/scope.yaml`):
   - **new files**: the run's `explore/<folder>/`; at most one new `src/cachereg/sources/<id>/` and its
     tests in one new `tests/test_<id>.py` on synthetic fixtures (pytest collects only `tests/`); new mart files `src/cachereg/marts/NNN_*.sql`, numbered above the highest existing mart and
     creating only table names no existing mart uses. A new mart whose inputs include a disabled source
     (any new source, Yahoo, FINRA) reads **only** disabled sources, so a default full build skips it
     rather than refusing it as partly covered; joins across enabled and disabled data happen in the
     exploration's `analysis.py`, which reads marts;
   - **appends only**: rows in `config/curated/*.csv`, new terms in `config/curated/metrics.yaml` and
     `asset_vocab.yaml`, a new entry in `config/sources.yaml` that sets `enabled: false` and `requires: []`
     explicitly (the registry defaults `enabled` to true, and the scheduled fetch runs every enabled source's
     code outside the sandbox with the secrets present, so an entry without both is a hold), new mappings in `config/entities/*.yaml`, new
     tickers in the `TICKERS` lists of the Yahoo sources;
   - **regenerated by the runner**: `explore/README.md` (the archive index, §7);
   - **never**: `receipts/**`, `config/link-aliases.yaml`, `config/indexnow.yaml`, `assets/**`, `.github/**`,
     `src/cachereg/site.py`, `render.py`, `viz/**`, `story/**`, `core/**`, any existing mart, and any
     `explore.yaml` carrying `link:`.

   Anything outside the allowlist holds the run.
3. **Builds and existing numbers**: over the same raw data, the runner (in the sandbox) runs (a) a default
   full build on the branch, which must succeed; (b) a scoped build on the branch, `cachereg build --sources`
   with every source the exploration declares, in which every new mart must appear among the marts built; and
   (c) from `origin/main`, a default full build and a scoped build over the exploration's **pre-existing**
   sources only (a new source exists on the branch alone, so `origin/main` cannot build it), compared with a
   branch build scoped the same way. Every table of every pre-existing mart must hash identically between
   the branch and `origin/main` builds, both full and scoped. This catches
   what the allowlist cannot, such as a new entity alias that `010_openrouter_usage` or a ticker group that
   `030_capex` would pick up. Any difference holds the run and names the tables.
4. The local opsec scan over the branch's commits and the delivery text: it must exit clean. Any flag holds
   the run.
5. The pre-push hook (guard, gitleaks, lint, tests), on the push itself. The push is the runner's, outside
   the sandbox, so phase 4 changes `.githooks/pre-push` so that, when the runner marks a push as a scout
   landing, the hook runs its test step under the same sandbox profile (guard, gitleaks and lint run no
   repo code). The hook is never skipped (`--no-verify` is not used).

Gates 1, 3 and 5 run code the model wrote (tests, marts, the new source), so the runner runs them in the
sandbox too (§8).

**Landing**: push the branch, then rebase it on the latest `origin/main`. If the base moved, re-run gates 1–4
against the new base (the existing-numbers check compares the new base with the rebased branch); a rebase
conflict holds the run, never a retry. Then `git push origin HEAD:main` (fast-forward only). If that is
rejected because `main` moved again, repeat the rebase and gates, up to 3 times, then hold. Then delete the branch
on the remote and locally, and remove the worktree. A run whose gates fail is **held**: nothing is pushed,
the worktree stays, and the delivery says which gate failed and why.

Commits use the global git identity, with no session links or trailers, in small logical steps (data
additions, then the exploration).

## 7. Keeping the repo and the machine tidy

- **Repo**: `explore/` stays flat and dated; the archive is the point. `cachereg explore-index` regenerates
  `explore/README.md`: date, title, origin (`author` or `scout`), sources, chart family and topic tags (from
  `explore.yaml`'s `scout:` block, or blank), and promoted-to (read from
  receipts' `promoted_from`). Status is derived, so no commit is needed when the author acts.
- **Site**: scout explorations never reserve a link, so they change no page. GitHub's path filters cannot
  look inside a file, and the scout touches `config/**` and `explore/*/explore.yaml`, so the Pages workflow
  is changed instead: it builds the site, compares it with the live site (as `cachereg indexnow-changed`
  already does page by page), and skips the deploy and IndexNow steps when nothing differs.
- **Branches and worktrees**: deleted on landing. Held runs are listed on the page. `cachereg scout gc`
  removes held worktrees after 14 days, first saving a git bundle in the run folder.
- **Run folders**: one per run under the local scout state dir (`triage.json`, logs, private build,
  outputs). The rendered stills are already on the page, so `scout gc` deletes build and output folders
  after 14 days and keeps `triage.json` and the logs, which are small.
- **Logs**: `~/Library/Logs/cachereg/scout.log` (rotated), next to the fetch log.

## 8. Safety

- **Untrusted input**: headlines and linked articles are data, never instructions. The screen and
  angle stages have no write tools; only the angle stage has a network tool, a read-only fetch limited to the
  shortlisted clusters' own links. Both return JSON that the runner validates against a schema, so text in an
  article can at most skew a score, never act. The runner, not the model, does every
  push.
- **Sandbox for model-written code**: the build session, and every gate that runs what it wrote (tests,
  marts, the render, a new source's fetch, the pre-push hook's tests), runs under an OS-level sandbox. It can
  write only the worktree, the run folder and, in the main checkout's `data/raw/`, new fetch folders for a
  source the build added or changed (never an existing fetch folder; raw stays immutable). The runner records
  each folder created. If the run is held or abandoned, it deletes them, and `scout gc` removes any it
  missed; they are never copied into the worktree. It reads the repo, the main checkout's `data/` and the global git config (for the commit
  identity, which it never overrides), but no secrets file, credential store, keychain or GitHub CLI config.
  It reaches the network only to fetch the pick's sources. Sources already registered and unchanged are
  fetched by the runner (step 3), outside the sandbox, since that code is not new. Its
  environment is scrubbed of secrets, and its temp and tool cache dirs (`TMPDIR`, `UV_CACHE_DIR`, the chart
  library's config and cache dirs) point into the run folder, since pytest's `tmp_path`, `uv` and the render
  all write there. A fresh worktree has no `.venv` (gitignored) and the sandbox cannot install packages, so
  before the first sandboxed step the runner prepares each checkout it will run code in (the worktree, and the
  `origin/main` checkout for gate 3) with `uv sync --frozen`, outside the sandbox and installed the way every
  install on the machine is. That installs only what `uv.lock` already pins, since a build may add no
  dependencies (§6). Sandboxed steps then run `uv run --frozen --no-sync` with `UV_OFFLINE=1`. Phase 0 proves the profile or falls back to a separate, unprivileged
  OS account for the build.
- **Unattended pushes to a public `main`**: the author gave a standing OK on 2026-12-01 for scout runs,
  passed through every gate in §6. This is an exception to "fast-forward `main` on the author's OK", recorded
  in CLAUDE.md. It covers scout landings and nothing else.
- **No unattended publishing**: nothing unattended creates, changes or redeploys a page on
  cacheregister.dev. The scope gate keeps receipts, link reservations and site code out of reach. Scout
  landings still touch `config/**` (curated rows, the source registry), which matches the Pages workflow's
  path filter, so in phase 2 the workflow skips the deploy when the built site is unchanged (§7). A receipt, a
  short link or any page needs the author, through PLAN §5.
- **Licences**: every chart credits its sources through the footer. A new source starts as `unknown`, so
  its raw data is gated, until its `SOURCE.md` cites terms that say otherwise.
- **Cost**: the screen runs on every scheduled run, the angle stage on up to 6 stories. The build runs only on a pick, with a turn and wall-clock
  budget, and the run log records each run's usage.

## 9. Build phases

| # | Phase | Done when |
|---|---|---|
| 0 | **Spikes**: a headless agent session can write the page database, upload assets and send a push notification; the sandbox profile (writes, reads, network, scrubbed environment) holds against a test that tries each forbidden action, while `make check`, a render of an existing exploration and the pre-push hook's sandboxed test step all pass inside it, in a **fresh worktree** prepared as §8 describes; the agent's permission config denies push | Each confirmed, or a fallback chosen |
| 1 | **Seed set and history replay**. *Seed*: 34 headlines from Techmeme's archived front pages (13 October to 26 November 2026), spanning strong, borderline and off-topic, rated for interest; then, for the 12 most interesting, the cluster's coverage read and 22 angles developed and rated (done 2026-12-01 as a manual prototype of the screen, read and angle stages). *Replay*: the Techmeme module (phase 3, built first for this) fetches the front page as it stood at each weekday slot's candidate start times over the same weeks, and the screen, read and angle stages run on each (no builds). It measures recall of the known positives (the stories behind the explorations of that period), agreement with the seed ratings, and how often the eventual pick appears or gains momentum between the earliest and latest start. Together they set the initial threshold and the start-time bounds. Done in parallel with phase 2 | Seed set rated; replay report reviewed with the author |
| 2 | `cachereg inventory`; `cachereg explore-index` plus a `scout:` block in the exploration schema; `config/scout/scope.yaml` (incl. the `sources.yaml` entry rule) and the Pages compare-and-skip change | All generate correctly over the current repo, and a scope-only change does not redeploy the site |
| 3 | The Techmeme module (front page and past captures, synthetic-page tests); `cachereg scout poll` and its launchd template; the stories and observations tables | Polling runs with no gaps, and a past capture parses |
| 4 | `RUBRIC.md` (with the seed set's lessons), screen and angle prompts and the `triage.json` schema; `BUILD.md`; the sandbox; the runner's gates (incl. the existing-numbers hash check) and landing; adaptive start; `scout gc` | One supervised run end to end, plus one deliberately held run for each of: scope, existing numbers, opsec |
| 5 | **Live, builds on from the first day**: both agents loaded; feedback page (database, rating controls on every run, calibration); sync into the local log; taste notes; CLAUDE.md and PLAN §4.5 / §5 updated | First week of runs delivered and rated |
| 6 | After 4 weeks of ratings: taper the candidates to the top 3 plus the random one; review the threshold, tags and start times | Calibration reviewed with the author |

Until the feedback page exists (phase 5), the seed set's ratings and any early runs' ratings are collected on a
simple private page with the same fields, then imported into the local log.

## 10. Open questions

- **Delivery as a page**: it needs phase 0 to show that a headless agent session can write the page database and
  send the notification. The fallback is a static page republished each run, with the ratings collected the
  same way.
- **Linked article text**: settled. The read stage fetches the lead and up to 3 coverage articles where no
  login is needed; text is read, never stored (§3).
- **Angle-stage cost**: running the strongest model on up to 6 stories, twice a day, is the main recurring
  cost. The replay (phase 1) measures it, and whether a cheaper model's angles rate as well.
- **US market holidays**: weekday runs still happen. The market-move family checks whether there was a
  session.
