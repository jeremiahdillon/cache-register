# Plan: young adults, AI and work: impact, threat, expectation, acceptance (exploration)

Status: EXPLORATION BUILT · 2026-12-02 · exploration `explore/2026-12-02-age-ai-work-future/`

Outcome (2026-12-02): source `curated_study_figures` (202 rows, mart 140) and six stills (ladder, impact, two
candidates for step 2, expectation, acceptance). The youngest band stands out at every step; the author picks the
step-2 chart after review. Not promoted.

## Question
A Blue Rose Research poll (Nov 19–20, 2026, memo of Nov 22) finds adults 18–34 far more open than those 65+ to a
world without work (29% vs 8% would want it). The author's hypothesis: younger adults are more open because they are
more aware of how little control they have. The labour market they are entering is already shifting under them,
they feel the threat, and they expect the change whether they like it or not. The exploration tests whether four
measures all slope the same way by age: **impact → felt threat → expectation → acceptance**.

Scope decisions (author, 2026-12-02):
- Use only published figures: the Canaries paper and dashboard, the NY Fed recent-graduate page, Pew and the Blue
  Rose memo. No request to Blue Rose for respondent-level cross-tabs; we update the exploration if they publish them.
- The stop-AI button question (flat by age) is a hypothetical about what people would do with full control. It does
  not test the hypothesis, which is about how much control people think they have. It goes in the README as context,
  not in the chain.
- Age bands differ by source. The charts show each band at its real age range instead of relabelling bands to match.

## Data (all published figures, recorded by hand)

| Step | Source | Figure | Age bands |
|---|---|---|---|
| Impact | Brynjolfsson, Chandar & Chen, *Canaries in the Coal Mine?*, revised 2026-08-12, Table 1 | % change in employment Nov 2022–Jun 2026, most-exposed (Q5) and Q4 vs least-exposed quintile, with standard errors; Panel A (no controls) and Panel F (all controls) | 22–25, 26–30, 31–34, 35–40, 41–49, 50+ |
| Impact (context) | NY Fed, *Labor Market for Recent College Graduates*, 2026:Q3 | Recent-grad unemployment 5.2%, underemployment 42.5% | 22–27 graduates only |
| Felt threat | Pew Research Center, ATP wave 195 (Jun 22–28, 2026), short read of 2026-08-18 | "AI will lead to fewer jobs in the U.S. over the next 20 years", 2024 vs 2026; "more concerned than excited", 2021–2026 | 18–29, 30–49, 50–64, 65+ |
| Expectation | Blue Rose memo, p. 9 | An AI-run future "will probably happen" vs "probably will not" | 18–34, 35–49, 50–64, 65+ |
| Acceptance | Blue Rose memo, pp. 3, 6, 9 | Would want a world without work; support UBI in that future; the AI-run future "sounds good" | same |

Dropped: **Gallup** (34% of workers 18–44 vs 19% of those 45+ worry technology could make their job obsolete). It
has only two age bands, and Gallup's permissions page requires a licence for reproducing its graphs and tables.

### New source: `curated_study_figures`
This is a hand-curated dataset like `curated_disclosures`, but for cells of published survey and study tables, which
the existing datasets cannot hold. Their figures carry no quote: most come from charts and tables. Each row instead
records **where** the figure is (`location`: page, chart or table and panel) and **how it was read** (`read_from`:
`text`, `table`, `chart_label` or `chart_data`).

Columns: `id`, `publisher`, `publication`, `published_on`, `source_url`, `location`, `read_from`, `measure` (a
vocabulary key with the exact question or definition), `response`, `group_label`, `age_lo`, `age_hi` (empty for
all adults; `age_hi` empty for open bands like 65+), `period_start`, `period_end` (the field or measurement window),
`value`, `unit` (`percent`, `pp`, `log_change`), `std_error`, `n`, `recorded_on`, `supersedes`, `notes`.

Files: `config/curated/study_figures.csv` and `config/curated/study_measures.yaml`. The rules are shared through
`sources/_curated.py` (append-only, unique ids, ISO dates, https URLs). Rows are about 120: the Blue Rose items by
age, Pew by age and year, Canaries Table 1 Panels A and F, and the NY Fed figures.

Licence classification (PLAN §7):
- Blue Rose: no terms found, so `redistribution: unknown`. That blocks `data.json` and `blog_html`. Images are still
  allowed by author policy, unless a source forbids derived charts.
- Pew: attribution required and no reproduction "in principal part"; a few cells are well within that.
- Stanford/ADP: no data licence found. We record figures from the paper's tables, not the dashboard's zip downloads.
- NY Fed: free use with attribution; derived works must not be attributed to the NY Fed.

As with Census in `census_btos`, our own arithmetic (net scores, change since 2024) is labelled as ours.

## Visuals (proposed)
1. **`impact`.** For each of the six age groups, the most-exposed quintile's employment change against the
   least-exposed quintile, Nov 2022–Jun 2026, with ±1.96 SE whiskers. Values: 22–25 −17.9%, 26–30 −4.8%,
   31–34 −1.4%, 35–40 +0.1%, 41–49 +3.1%, 50+ −0.9%. Panel F (with controls for interest-rate exposure, college share
   and work from home) appears as hollow marks: −8.0, −4.4, −3.1, +1.4, +0.8, −2.9, none significant.
2. **`threat`.** A slope chart of Pew's "AI will lead to fewer jobs", 2024 → 2026, by age: 18–29 61 → 73 (+12),
   30–49 66 → 74, 50–64 69 → 72, 65+ 58 → 63. The young rose most and caught up with those 30–64. The alternative is
   the 2021–2026 "more concerned than excited" series: 18–29 went from 31% (least concerned) to 55%.
3. **`expectation`.** Blue Rose net "will probably happen" (will minus won't), by age: +10, +8, +4, −17.
4. **`acceptance`.** Would want a world without work 29/26/14/8, with support for UBI in that future 42/40/36/29 and
   "the AI-run future sounds good" 17/16/11/9.
5. **`ladder`** (the summary and share card). Four small panels on one shared age axis (18–80). Each band is drawn as
   a horizontal segment across its real age range, so the mismatched bands stay visible, and every panel slopes the
   same way.

## Caveats the README must carry
- **The chain is an aggregate pattern and does not show that the same people hold all four views.** The data are
  age-band averages from four different samples, so they cannot show that the young adults who expect the change are
  the ones who accept it.
- **The Canaries gaps are descriptive, not causal.** Controlling for college share roughly halves the 22–25 gap
  (−17.9% to −9.1%), and with all controls it loses significance. The ADP sample is not the U.S. labour market, and
  some divergence predates generative AI.
- **The NY Fed series covers college graduates only.** It eased in Q3 2026, and a Fed study attributes most of the
  post-pandemic rise in young-graduate unemployment to remote work. It is context, not evidence of AI impact.
- **Young adults are more open to AI ideas in general.** They are more likely to think AI could be conscious (34% vs
  22%) and to support AI rights (11% vs 6%). Openness may be generational rather than a reaction to threat.
- **Blue Rose is a web panel weighted to adults, Pew uses a probability panel, and their age bands differ.**
- **The stop-button question is flat by age (53–57% would push it).** That is a hypothetical preference (see the
  scope decisions above).

## Steps
1. Build `curated_study_figures` (SOURCE.md, dataset/fetch/stage, tests on synthetic fixtures, registry entry) and
   seed it. Each figure is read against the source and checked by a second read.
2. Add mart rows and charts 1–5 in the exploration; render to `outputs/`.
3. Write the README findings and caveats, then review with the author.

## Next: summary alternatives and a fifth dimension (author, 2026-12-02)

State at hand-off: steps 1–3 are done on branch `claude/age-ai-work-future` (source, mart 140, six stills, README).
Still open with the author: which felt-threat chart to keep (`threat-jobs` or `threat-concern`).

### A. Mock up five alternatives to the `ladder` summary (stills only, in this exploration)
All five, so the author can compare them with the current `ladder`. Each a new visual in `explore.yaml`
(`x_png`, `linkedin_png`), built from the frames `analysis.py` already makes:
1. **Youngest vs oldest, one row per step.** Four rows, each a dumbbell from the oldest to the youngest band on its
   own small axis in its own units, both bands named ("22–25: −17.9% · 50+: −0.9%") and the gap at the right.
   Drops the middle bands.
2. **Heatmap by age decade.** Rows are the steps; columns are 20s, 30s, 40s, 50s, 60s, 70s+. Each source's bands
   become cells spanning the decades they cover (a merged cell shows a mismatched band). Colour is the band's
   position within its row's own range (dark = most affected / most open); the real value is printed in every
   cell. The subtitle must say the colour is scaled within each row.
3. **Four lines, rescaled 0–1 per measure,** on one age axis (min band 0, max band 1), real values labelled at the
   ends. Flag in the README that rescaling hides how concentrated impact is (one band) vs acceptance (steady).
4. **A left-to-right chain:** four boxes (Impact, Felt threat, Expectation, Acceptance), each a mini chart by age with
   the youngest band in lime and one big number for it. Neutral connectors, not causal arrows, plus a line saying
   these are different samples.
5. **Two portraits, "a 23-year-old vs a 68-year-old":** two columns of four stat tiles, each tile showing the value
   for the band containing that age and naming the band (22–25 / 18–29 / 18–34; 50+ / 65+).

### B. Add a fifth dimension: share of the electorate
The author's point: older adults make up a larger share of the people who actually vote. Policy on AI and work may
therefore be shaped by the age groups least affected and least open, not by the young.

Data to look for, in this order (record figures in `curated_study_figures`, or add a proper source if it is a clean
public download):
- **U.S. Census Bureau, Current Population Survey Voting and Registration Supplement**: reported voting by age
  (Table 1 / Table 2) for November 2024 and the 2022 midterm. Public domain. Gives each age group's share of voters,
  of the citizen voting-age population and its turnout. (The 2026 midterm supplement is usually published the
  following spring or summer, so it is probably not out yet: check.)
- Validated-voter studies (e.g. Pew's validated voters, Catalist) for a cross-check: CPS self-reports overstate
  turnout, unevenly by age.

What to show: each band's **share of voters vs share of adults** (over- or under-represented), placed as a fifth step
in the summary alternatives ("who decides"). The young are expected to be under-represented and 65+
over-represented. Caveats: it is the electorate, not policy influence; turnout differs between presidential and
midterm years; CPS age bands (18–24, 25–34, 35–44, 45–54, 55–64, 65–74, 75+) differ again from the others.

### Working notes
- Build privately: `CACHEREG_BUILD_DIR=<scratch>/build cachereg build` (and `... render explore/2026-12-02-...`);
  outputs go to gitignored `outputs/`. `cachereg fetch curated_study_figures` after changing the CSV.
- Charts follow `render.py`'s contract and are built through `cachereg.viz.fit.fit`. The ladder lays out 1×4,
  2×2 or 4×1 by aspect ratio: a 16:9 still leaves a short plot box after the header.
- In a layer, give every `y` encoding the same axis setting (`axis=None` on all of them). A layer mixing
  `axis=None` with a default axis fails in vl-convert ("Cannot read properties of undefined (reading 'forEach')").
- Rows are append-only: corrections are new rows with `-2` ids that `supersede` the old one.
