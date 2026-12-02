# Young adults, AI and work

*Exploration · started 2026-12-02 · prompted by the author, after Blue Rose Research's memo "Public Attitudes Toward
AI and the Future" (Nov 22, 2026). Plan: [`docs/plans/2026-12-02-age-ai-work-future.md`](../../docs/plans/2026-12-02-age-ai-work-future.md).*

## Question
Adults 18–34 are far more open than those 65+ to a world without work. The author's hypothesis is that younger
adults are more aware of how little control they have, because of what they see in the labour market they are
entering and the threat they feel. The exploration tests whether four published measures slope the same way by age:

1. **Impact:** have young workers in AI-exposed jobs already lost ground? (Canaries paper, ADP payroll data)
2. **Felt threat:** do young adults increasingly expect AI to cost jobs? (Pew)
3. **Expectation:** do they think an AI-run future will happen? (Blue Rose)
4. **Acceptance:** are they more willing to live in it? (Blue Rose)

## Findings
- **Impact: only the youngest workers lost ground in the most AI-exposed jobs.** From November 2022 to June 2026,
  employment of 22–25-year-olds in the most exposed fifth of occupations fell 17.9% relative to the least-exposed
  fifth (95% interval −25% to −11%). The gap narrows with age: −4.8% at 26–30, −1.4% at 31–34, and about zero from
  35 on (+0.1%, +3.1%, −0.9%). With controls for interest-rate exposure, college share and work from home, the
  22–25 estimate is −8.0% and no longer significant.
- **Felt threat: young adults' expectation of job losses rose the most.** The share saying AI will lead to fewer
  jobs in the U.S. over 20 years rose 12 points among 18–29s (61% → 73%), against +8 (30–49), +3 (50–64) and
  +5 (65+). The young are now level with those 30–64. On the broader question, 18–29s went from the least concerned
  age group in 2021 (31% more concerned than excited) to 55% in 2026, second only to those 65+ (59%).
- **Expectation: young adults are likelier to expect an AI-run future; those 65+ lean the other way.** Net "will
  probably happen" (will minus will not): +10 (18–34), +8 (35–49), +4 (50–64), −17 (65+).
- **Acceptance: young adults are more willing to live in it.** 29% of 18–34s would want a world without work, vs
  26%, 14% and 8% of older groups. 42% of 18–34s would support a basic income in that future, vs 29% of those 65+.
  17% say the AI-run future sounds good, vs 9%.
- **Taken together, the youngest band stands out at every step**, and the direction is the same, roughly
  monotonic by age. The exceptions are small: impact at 50+ (−0.9%) is slightly below 41–49 (+3.1%), and threat at
  65+ (+5) is slightly above 50–64 (+3).
- **Context, not in the chain:**
  - The NY Fed puts recent-graduate (22–27) unemployment at 5.2% and underemployment at 42.5% in 2026:Q3.
  - ADP's October 2026 dashboard has 22–25 employment in high-exposure jobs down 4.2% year over year, against
    −1.3% in the least exposed.
  - The hypothetical stop-AI button is flat by age (53% of 18–34s would push it, 57% of 65+). That is a preference
    under full control, so it does not bear on how much control people think they have.

## Visuals
- `ladder` (the summary): four panels on a shared age axis, one measure per step, each band drawn across the ages
  it covers; the youngest band in lime. Laid out 1×4 when very wide, 2×2 otherwise.
- `impact`: a dot per age group with a 95% interval; the all-controls estimate is hollow and lighter.
- `threat-jobs`: dumbbell, 2024 → 2026, by age. `threat-concern`: one line per age group, 2021–2026. Both are
  candidates for step 2; the author will pick one.
- `expectation`: paired bars, will probably happen / probably will not, net at the right.
- `acceptance`: three strips (world without work, basic income, AI-run future sounds good), one dot per age band.

Stills only (`x_png`, `linkedin_png`). There is no `blog_html` or `data.json`: Blue Rose publishes no reuse terms,
so the source's `redistribution` is `unknown`.

## Method
- Every figure is a row of mart `study_figures` (source `curated_study_figures`). That source holds published
  table cells and chart labels recorded by hand, each with its location in the publication (`location`, `read_from`).
- Impact: Canaries Table 1 (primary sample, firms observed since January 2018), the Quintile 5 coefficient relative
  to Quintile 1, ×100. The interval is ±1.96 × the published standard error (ours). Panel A has no controls; Panel F
  controls for interest rate, college share and work from home jointly.
- Threat: Pew American Trends Panel, read from the short read's chart data and checked against the topline for all
  adults. Change in points is ours. The 2021 concern question was worded differently (topline note).
- Expectation and acceptance: Blue Rose memo charts (web panel, Nov 19–20, 2026, weighted to U.S. adults). Net is
  will minus will not (ours); basic-income support is strongly plus somewhat (ours).
- Ladder: open bands (50+, 65+) are drawn to age 80, and each band covers its last year (18–34 spans 18 to 35).

## Caveats
- **These are aggregate patterns.** The data are age-band averages from four samples, so they cannot show that the
  young adults who expect the change are the ones who accept it. Blue Rose's respondent-level data would test that;
  the exploration will be updated if they publish it.
- **The Canaries estimates are descriptive, not causal.** Controlling for college share alone roughly halves the
  22–25 gap (−9.1%); with all controls it is −8.0% and not significant. ADP's sample is not the U.S. labour market,
  and the authors note some divergence before generative AI.
- **The age bands differ by source:** 22–25 … 50+ (Canaries), 18–29 … 65+ (Pew), 18–34 … 65+ (Blue Rose).
- **The polls differ in design.** Blue Rose is an opt-in web panel weighted to adults; Pew is a probability panel
  (MOE ±4.7 points for 18–29 in 2026).
- **Openness may be generational.** Young adults are also more open to AI ideas unrelated to work: 34% of 18–34s
  think AI could someday be conscious (22% of 65+), and 11% would give AI legal rights (6%). Part of the gradient
  may be generational, not a response to threat.
- **The NY Fed figures cover college graduates only.** The rate eased in Q3 2026, and a Fed study attributes much of
  the post-pandemic rise to remote work.

## Reproduce
`cachereg fetch curated_study_figures && cachereg build && cachereg render explore/2026-12-02-age-ai-work-future`
