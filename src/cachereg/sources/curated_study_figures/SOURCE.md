# Curated study figures (`curated_study_figures`)

**What:** our own hand-curated dataset of cells from published survey and study tables. Each row is a share of
respondents giving one answer, or an estimate with its standard error, for one group (all adults or an age band)
over one field or measurement window. Seeded for `explore/2026-12-02-age-ai-work-future` (design:
`docs/plans/2026-12-02-age-ai-work-future.md`): Blue Rose Research's memo "Public Attitudes Toward AI and the
Future" (2026-11-22), Pew Research Center's American Trends Panel, the Stanford Digital Economy Lab's "Canaries"
paper and ADP Research's Canaries Dashboard, and the New York Fed's recent-graduate labor market page.
**Files:** `config/curated/study_figures.csv` (the rows) and `config/curated/study_measures.yaml` (the
controlled vocabulary: each measure's publisher, exact question or definition, allowed responses and units).
**Auth / network:** none; `fetch` validates the committed files and copies them into raw.
**License:** the figures are facts recorded by us. The publishers' terms differ:
- Pew: reuse with attribution ("Report Title." Pew Research Center, date, URL), not "in principal part", and
  without implying endorsement.
- NY Fed: free use with attribution; modifications are labelled as ours and never attributed to the NY Fed.
- Stanford / ADP: no data licence found; only figures printed in the paper and posts are recorded, not the
  dashboard's downloads.
- Blue Rose Research: no reuse terms found. That is why `redistribution: unknown` blocks inlined data
  (`data.json`, `blog_html`) until it is resolved; charts are allowed by the author's policy (PLAN §7).

Credit: "Cache Register curated study figures, from the cited surveys and studies, as of {as_of}". A chart also
names each publisher it shows in its notes.

## Columns
`id` (`<measure>-<response>-<group>-<period_end>`), `measure` and `response` (in the vocabulary), `group`
(`all`, `age18-34`, or `age65plus` for an open band; it must match `age_lo` / `age_hi`), `period_start` /
`period_end` (the field dates of a survey, or the window an estimate covers), `value` (as published, in `unit`),
`unit` (`percent`, or `proportion` for regression coefficients such as −0.179), `std_error` (when published),
`n` (as published: unweighted respondents, or occupations for the Canaries estimates; empty when not published
for that cell), `publication`, `published_on`, `source_url`, `location` (page, chart or table and panel),
`read_from` (`text`, `table`, `chart_label` printed on a chart, or `chart_data` from a chart's data table),
`recorded_on` (drives as-of), `supersedes`, `notes`.

There is no quote column, unlike `curated_disclosures`: most figures are chart labels or table cells. `location`
and `read_from` say where each was read instead.

## Classification
- history: curated · revisions: append-only → **Exact by `recorded_on`**
- redistribution: unknown (Blue Rose) · derived_charts: allowed-with-attribution

## Rules (enforced, `dataset.validate`)
Exact columns; unique ids following the pattern; ISO dates with period_start ≤ period_end ≤ published_on ≤
recorded_on; measure, response and unit in the vocabulary; `group` consistent with the ages; a share of
respondents (`share: true`) within 0–100; std_error ≥ 0; n a positive whole number; https URLs; supersession as in
the other curated datasets. **Append-only:** fetch, stage, the pre-push hook and CI
(`python -m cachereg.sources.curated_study_figures.dataset --base <sha>`) refuse an edited or removed row.

## Adding rows
Read the figure from the publication itself (not a press summary); fill a row with `recorded_on` = today; run
`cachereg fetch curated_study_figures` and `make check`. Record every response of a question for each group
shown, so shares can be checked to sum to about 100. Our own arithmetic (net scores, changes) belongs in the
analysis, which says so.

## Seed (2026-12-02)
202 rows. Blue Rose: seven questions, all responses, all adults and four age bands, read from the memo's chart
labels; per-question n is printed for all adults only. Pew: "fewer jobs" (2024, 2026) and "more concerned than
excited" (2021–2026), all adults and four age bands, read from the short read's chart data tables and checked
against the topline (all adults); 2026 n by age from the methodology. Canaries: Table 1 Panels A (Q4, Q5),
C (Q5) and F (Q4, Q5) for six age groups, with standard errors, read from the revised paper's text layer; the
news post's 19% shortfall. ADP: October 2026 year-over-year figures for 22–25 and 26–30. NY Fed: 2026:Q3
unemployment and underemployment of recent graduates. Each figure was read against its source twice. Left out:
Gallup (graphs and tables need a licence; two age bands only); NY Fed history (the downloadable file is a legacy
series; current values are only in the interactive).
