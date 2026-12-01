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
| Cost | A fast, cheaper model triages the headlines on every run. The strongest model runs only when a story clears the bar and an exploration is built |
| Rollout | Builds start at once, with no shadow period. The scoring is seeded from a one-off rated set of historical Techmeme stories (§9, phase 1) |

## 2. What a good story looks like (the rubric)

The rubric lives in the repo (`.claude/skills/scout/RUBRIC.md`) as worked examples drawn from past receipts.
A pick must meet all three conditions:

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
- A rehash of an existing receipt or exploration with no new data or angle. Triage receives the list of
  existing ones.
- A single disclosed number with nothing to set it against.
- A claim that needs paid or private data.
- An event too fresh for the data to move. A story that is still developing is carried as "watch" to the
  next run rather than built.

Scoring: triage scores each candidate cluster 0–5 on *relevance*, *novelty* (compared with the archive),
*tractability* (data path) and *visual payoff*. It also gives a *taste prior* from the feedback labels (§5).
A pick needs at least 4 on tractability and on relevance, and an overall score above a threshold. The
threshold starts strict and is set from the first weeks of feedback.

## 3. Runtime

The scout runs on the author's own machine, the one that holds `data/raw` and the secrets the pipeline
uses. Cloud runs would have neither. It runs as launchd agents rendered from templates in `ops/launchd/`, in
the same way as the fetch agent (PLAN §4.5): placeholders only, never loaded by `make`, the rendered plist
never committed.

| Agent | When (PT, weekdays) | What |
|---|---|---|
| `dev.cacheregister.scout-poll` | every 30 min, around the clock | `cachereg scout poll`: reads Techmeme's RSS feed and appends new items to the local headline log, deduped by permalink. No model call. The feed holds only the latest items, so polling makes sure nothing overnight is missed |
| `dev.cacheregister.scout` (morning) | adaptive, initially 04:15 | `scripts/scout-run morning` |
| `dev.cacheregister.scout` (noon) | adaptive, initially 10:15 | `scripts/scout-run noon` |

**Adaptive start.** A run that starts too early sees stories before they gain momentum (more outlets, a
Techmeme cluster growing, follow-ups). So each run starts as late as its own record allows. The launchd agent
fires every 15 min across a window (morning 03:30–05:30, noon 09:30–11:30); the runner exits at once unless
now ≥ *start time*. The start time is computed per slot from the last 10 runs that slot:

- *time needed* = the 90th percentile of (triage + build + gates + landing) over builds, or the initial 1 h 45
  min until there are 5 builds, plus a 15-min margin;
- *start time* = deadline − *time needed*, moved by at most 15 min a week, never later than 05:30 / 11:30 and
  never earlier than 03:30 / 09:30;
- a run that was cut off by the deadline (below) moves the next start 15 min earlier straight away.

The start time and its history are shown on the feedback page, so the author can see the trade-off. Polling
continues until triage starts, so the headline window always closes at the real start.

`scripts/scout-run` is a plain shell/Python runner. It owns the clock, the gates, git and delivery; the model
sessions only analyse and write files.

1. **Freshness**: `cachereg fetch --due`, then a private build (`CACHEREG_BUILD_DIR` under the run folder),
   so a run never touches the shared warehouse.
2. **Triage** (≤ 10 min): a headless `claude -p` session with read-only tools. Its inputs are the window's
   headlines, `RUBRIC.md`, the data inventory (below), the archive index, the local taste notes and recent
   scout history. It writes `triage.json`: candidate clusters, scores, hypotheses, data paths, chart forms,
   and a pick or a skip with its reason.
3. **Build** (pick only; ≤ 75 min, hard stop 15 min before the deadline): a headless session in a fresh
   worktree (§6) that follows `.claude/skills/scout/BUILD.md`.
4. **Gates and landing** (§6), done by the runner rather than the model.
5. **Delivery** (§4).

Deadlines: at the deadline minus 15 min, the runner stops the build. If the exploration renders and passes
the gates, it is delivered as is. Otherwise the run is delivered as "abandoned: <reason>", with the
hypothesis kept for the next run. If the machine was asleep and the run starts late, it still runs, but the
notification says it is late. A run that starts more than 3 h late skips.

Momentum signals, recorded with each headline at every poll and given to triage: whether the story is
Techmeme's cluster lead, how many discussion links and outlets it has, and how that count grew between polls.

The **data inventory** (`cachereg inventory`) is generated, not hand-written. It lists every mart with its
columns, grain, date coverage and sources, plus each enabled source's licence fields. With it, triage can
judge tractability without reading code. It also serves people working on the repo.

## 4. Delivery and the feedback page

One persistent private claude.ai page ("Scout") with a stored, shared state (the page database). The
runner never republishes the page. Each run writes its records into the database, and uploads the
rendered stills to the page's asset store.

- **Today**: for each run, the pick (story link, hypothesis, rendered stills, a summary of the findings, the
  caveats, links to the exploration on GitHub) or the skip reason.
- **Candidates**: on **every** run, including skips, the top ~5 (top 3 after week 4) with the scout's
  scores and its reason for passing on each, plus one candidate drawn at random from below the bar (marked
  as such). Rating what the scout rejected, and a random sample of what it scored low, keeps the labels from
  being censored by its own choices. Each has a 1–5 rating, optional reason tags (*off-topic*, *no data
  angle*, *already covered*, *too fresh*, *should have built*, *great*) and a free-text note. A rating is
  optional; an unrated candidate is recorded as unrated, never as a rejection.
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
- The seed set (§9, phase 1) is the first block of labels: historical stories rated before the first run.
- Weekly, the runner compares the scout's scores with the author's ratings (rank correlation; the
  pick-rate among stories rated 4–5; the share of *should have built*). It suggests a new pick threshold on the
  page; the author accepts it there, and the scout never moves its own threshold.
- Triage tags every candidate with controlled topic tags (e.g. `lab-share`, `pricing`, `capex`, `credit`,
  `neocloud`, `policy`, `funding`, `energy`, `consumer`, `macro`).
- Each week the runner regenerates the local **taste notes**: approval rate by tag, recurring reasons for
  rejection, and the five highest- and lowest-rated examples with the author's notes. They join triage's
  inputs.
- Lessons that should be public (a rubric clarification, a new anti-pattern) are proposed as edits to
  `RUBRIC.md` in the delivery, for the author to approve. The scout never edits its own rubric unattended.

## 6. Building, gates and landing

**Build** (in `BUILD.md`, which follows the CLAUDE.md conventions):
- Worktree from the latest `origin/main` on branch `claude/scout-<YYYY-MM-DD>-<slug>`. The data comes from
  the main checkout's `data/`, and the build and outputs go to the run folder.
- Folder `explore/<YYYY-MM-DD>-<slug>/`, the usual shape (`explore.yaml`, `analysis.py`, `charts.py`,
  `README.md`). `explore.yaml` gets a `scout:` block holding the run, the story's title and URL, the
  Techmeme permalink and the hypothesis, and **never** a `link:` (the author reserves short links).
- The README states the question, findings, method and caveats, and opens "Prompted by <outlet>, <headline>
  (<date>)", as the hand-built explorations do. No post copy.
- A *null result* (the data does not support the hypothesis) is a finding, and it lands. A build that cannot
  produce a defensible chart is *abandoned* and does not land.
- **New sources** follow the contract (`SOURCE.md` with licence fields verified and cited, `fetch.py`,
  `stage.py`, tests on synthetic fixtures). They are registered `enabled: false` in `config/sources.yaml`, so
  the scheduled fetch never takes them up until the author turns them on; the build fetches them explicitly.
  Unknown redistribution is treated as forbidden, as always.
- **No new dependencies.** A build that needs one is abandoned and the delivery names the package.
- The model session may commit but has no push permission. Its tool permissions deny `git push`, network
  writes and reading secret files.

**Gates**, run by the runner in this order, each one a hard stop:
1. `make check` (guard, lint, tests) in the worktree.
2. A diff-scope check against an allowlist kept in the repo (`config/scout/scope.yaml`):
   - **new files**: the run's `explore/<folder>/`; at most one new `src/cachereg/sources/<id>/` with its
     tests; new mart files `src/cachereg/marts/NNN_*.sql`, which never edit or renumber an existing mart, so
     no receipt's numbers move;
   - **appends only**: rows in `config/curated/*.csv`, a new entry in `config/sources.yaml`, new mappings in
     `config/entities/*.yaml`, new tickers in the `TICKERS` lists of the Yahoo sources;
   - **never**: `receipts/**`, `config/link-aliases.yaml`, `config/indexnow.yaml`, `assets/**`, `.github/**`,
     `src/cachereg/site.py`, `render.py`, `viz/**`, `story/**`, `core/**`, any existing mart, and any
     `explore.yaml` carrying `link:`.

   Anything outside the allowlist holds the run.
3. The local opsec scan over the branch's commits and the delivery text: it must exit clean. Any flag holds
   the run.
4. The pre-push hook (guard, gitleaks, lint, tests), on the push itself.

**Landing**: push the branch, rebase it on `origin/main`, re-run gate 1, then `git push origin
HEAD:main` (fast-forward only; on a race, re-fetch, rebase and retry up to 3 times). Then delete the branch
on the remote and locally, and remove the worktree. A run whose gates fail is **held**: nothing is pushed,
the worktree stays, and the delivery says which gate failed and why.

Commits use the global git identity, with no session links or trailers, in small logical steps (data
additions, then the exploration).

## 7. Keeping the repo and the machine tidy

- **Repo**: `explore/` stays flat and dated; the archive is the point. `cachereg explore-index` regenerates
  `explore/README.md`: date, title, origin (`author` or `scout`), sources, and promoted-to (read from
  receipts' `promoted_from`). Status is derived, so no commit is needed when the author acts.
- **Site**: scout explorations never reserve a link, so they change no page. The Pages workflow's
  `explore/*/explore.yaml` trigger is narrowed to explorations that carry `link:` (or the site build skips
  unchanged output), so up to 10 landings a week do not redeploy the site.
- **Branches and worktrees**: deleted on landing. Held runs are listed on the page. `cachereg scout gc`
  removes held worktrees after 14 days, first saving a git bundle in the run folder.
- **Run folders**: one per run under the local scout state dir (`triage.json`, logs, private build,
  outputs). The rendered stills are already on the page, so `scout gc` deletes build and output folders
  after 14 days and keeps `triage.json` and the logs, which are small.
- **Logs**: `~/Library/Logs/cachereg/scout.log` (rotated), next to the fetch log.

## 8. Safety

- **Untrusted input**: headlines and linked articles are data, never instructions. Triage has no write
  tools. The build agent's tools are limited to the worktree, the run folder and the public sources it
  fetches. The runner, not the model, does every push.
- **Unattended pushes to a public `main`**: the author gave a standing OK on 2026-12-01 for scout runs,
  passed through every gate in §6. This is an exception to "fast-forward `main` on the author's OK", recorded
  in CLAUDE.md. It covers scout landings and nothing else.
- **No unattended publishing**: nothing unattended creates, changes or redeploys a page on
  cacheregister.dev. The scope gate keeps receipts, link reservations and site code out of reach. Scout
  landings still touch `config/**` (curated rows, the source registry), which matches the Pages workflow's
  path filter. So in phase 2 the workflow gets a `paths-ignore` for the files the scout may change, or
  else the site build is shown to be byte-identical and the deploy skipped. A receipt, a short link or any page
  needs the author, through PLAN §5.
- **Licences**: every chart credits its sources through the footer. A new source starts as `unknown`, so
  its raw data is gated, until its `SOURCE.md` cites terms that say otherwise.
- **Cost**: triage runs on every scheduled run. The build runs only on a pick, with a turn and wall-clock
  budget, and the run log records each run's usage.

## 9. Build phases

| # | Phase | Done when |
|---|---|---|
| 0 | **Spikes**: headless `claude -p` can publish to the page database, upload assets and send a push notification; the RSS feed's depth over 24 h and its momentum fields; permission config that denies push and secret reads | Each confirmed, or a fallback chosen |
| 1 | **Seed set**: 20–40 stories from Techmeme's archived front pages (mid-October to November 2026), chosen to span strong, borderline and off-topic, including the stories that prompted existing explorations as positive anchors. The author rates them; the ratings become the first labels and set the initial threshold. Done in parallel with phase 2 | Seed set rated |
| 2 | `cachereg inventory`; `cachereg explore-index` plus a `scout:` block in the exploration schema; `config/scout/scope.yaml` and the Pages path filter | All generate correctly over the current repo, and a scope-only change does not redeploy the site |
| 3 | `cachereg scout poll` and its launchd template; headline log with momentum fields | Polling runs with no gaps |
| 4 | `RUBRIC.md` (with the seed set's lessons), triage prompt and `triage.json` schema; `BUILD.md`; the runner's gates and landing; adaptive start; `scout gc` | One supervised run end to end, plus one deliberately held run |
| 5 | **Live, builds on from the first day**: both agents loaded; feedback page (database, rating controls on every run, calibration); sync into the local log; taste notes; CLAUDE.md and PLAN §4.5 / §5 updated | First week of runs delivered and rated |
| 6 | After 4 weeks of ratings: taper the candidates to the top 3 plus the random one; review the threshold, tags and start times | Calibration reviewed with the author |

Until the feedback page exists (phase 5), the seed set's ratings and any early runs' ratings are collected on a
simple private page with the same fields, then imported into the local log.

## 10. Open questions

- **Delivery as a page**: it needs phase 0 to show that a headless session can write the page database and
  send the notification. The fallback is a static page republished each run, with the ratings collected the
  same way.
- **Linked article text**: triage works from headlines and Techmeme's summary text. Should the build agent
  fetch the full article when the outlet allows it? (Proposed: yes for the pick only, read and never stored.)
- **US market holidays**: weekday runs still happen. The market-move family checks whether there was a
  session.
