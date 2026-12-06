# DeepSeek vs US models on OpenRouter

*Receipt · [cacheregister.dev/deepseek-vs-us](https://cacheregister.dev/deepseek-vs-us) · data as of 2026-12-06
(OpenRouter rankings through Dec 5, 2026; last complete week Nov 23–29; first rendered 2026-10-19 with data to Oct 18,
then 2026-11-13 with data to Nov 8)
· promoted from
[`explore/2026-10-19-deepseek-vs-us`](../../explore/2026-10-19-deepseek-vs-us/)*

## Question
How large is DeepSeek on OpenRouter compared with US models: with closed US models (by developer), and with every
US model, closed or open-weight? Weekly tokens since the start of 2026.

## Finding (data to the week of Nov 23, 2026)
- **DeepSeek has served more tokens than all US models combined for eight weeks running** (since the week of Oct 5),
  and the gap is the widest yet: **2.44× in the week of Nov 23 (119.5T, DeepSeek's peak, vs 48.9T)**. It was 1.83×
  in the week of Nov 2, then 1.75× in each of the next two weeks. In the week of Sep 28 it was level (0.997×).
- **It has served more tokens than all closed US models every week since Sep 14** (11 weeks; 3.01× in the week of
  Nov 23: 119.5T vs 39.7T). It first did so in the week of Aug 3 (1.02×), and again in the week of Aug 17.
- **In the week of Nov 23 it served 8.6× the tokens of OpenAI, the largest US lab that week:** OpenAI 13.9T,
  Anthropic 13.3T, Google 8.0T (closed models only), xAI none in the top 50, other closed US models 4.5T (mostly
  Meta's Muse models); US open-weight models 9.2T.
- **DeepSeek's jump in the week of Nov 23 is one model:** DeepSeek V4.1 Flash (Oct 17 release) went from 65T to
  100T, while all US models together stayed level (49.3T, then 48.9T). Over the four weeks from Oct 26, DeepSeek
  went from 71.0T to 119.5T and all US models from 47.5T to 48.9T. The rise is recent: DeepSeek served 14% of
  closed US models' tokens in the week of Jan 5, 2026 and 67% in the week of Jul 6, 2026.

## Visuals
In [`output/`](output/) (`output/manifest.json` records the data versions and hashes; `data.json` holds the weekly
figures behind the visual). One visual, `build`: video for X and LinkedIn (`x_video`, `linkedin_video`, about 20 s),
and its final frame as the stills (`x_png`, `linkedin_png`).
- Grey bars grow one step at a time (Anthropic, + OpenAI, + Google, + other US closed incl. xAI, + US open weights),
  each from the line below, lifting a heavy line; the previous line turns light. Each step holds briefly, then its
  bottom edge wipes up into the line, and the next step grows on from there. Bars are clipped to their bounding
  lines (slices of the band between them; the first and last bars are half width).
- Then lime DeepSeek bars grow from the axis in front of the grey lines, lift the DeepSeek line and wipe up the same
  way.
- The end: thin grey lines for each step, the heavy all-US line and the heavy DeepSeek line. Lines join weekly values
  (unsmoothed). The y-axis is set by the US lines (0–50T) through the grey steps; during DeepSeek's step it grows
  in one smooth ease-in-out to 125T, from 40% of the step, landing as the line lands. DeepSeek's rise is defined
  on screen: its line end climbs the plot on the path it would take on the final axis while the axis stretches
  beneath it, so the two land together and the line never dips. Gridlines keep their 25T values and slide down.
  The DeepSeek label rides the end of its line and is hidden until it emerges from behind the all-US label.
- Right-edge labels that would overlap are stacked as a block centred on their lines (as many rows above their
  lines as below), so a crowded stack does not drift downwards.

## Data
- `openrouter_rankings`: daily tokens for the top-50 models plus an `other` row (CC BY 4.0, OpenRouter).
- Marts: `005_openrouter_tokens` (`or_rankings_daily`). Each model's developer comes from `dim_vendor_alias` (the
  author prefix of the permaslug, from `config/entities/vendors.yaml`): DeepSeek = `deepseek`, US = `hq: US`.

## Method
1. Tokens per model per Monday–Sunday week, from Jan 5, 2026 (41 weeks) to the last complete week. `:free`
   variants are included under their model. Embedding models are excluded (as in `open-middle`), and so are
   classification and decision models (`NON_GENERATIVE` in `analysis.py`: TypeSafe AI's Jev and Perplexity's
   `pplx-decider`, which LiteLLM lists as mode `evaluation`, with free output). They return typed answers rather
   than generated text, so their tokens are not like-for-like with chat and completion traffic.
2. **Open vs closed per model**, not per developer: `us_weights.yaml` lists regular expressions for US open-weight
   models (Gemma, gpt-oss, Llama, Nemotron, Microsoft's Phi/WizardLM/MAI-DS-R1, Arcee Trinity, Poolside Laguna,
   Thinking Machines Inkling), following `receipts/open-middle/tiers.yaml`. Every other US model counts as
   closed, including Meta's Muse models. `extra["us_closed_models"]` lists the closed US models by tokens.
3. The chart's steps: Anthropic, OpenAI, Google, "Other US closed" (xAI, Meta Muse, Amazon Nova, Perplexity) and US
   open-weight models; the findings list xAI on its own. All US = closed US + US open-weight.
4. **Identified models only** (the method line on the chart). Excluded: stealth models (`stealth/…`), OpenRouter
   routers, OpenRouter's `other` row (models outside the daily top 50) and developers without an entry in
   `vendors.yaml`. None of these counts on either side.

## Caveats
- **Tokens, not spend or revenue.** DeepSeek's models (mostly V4.1 Flash) cost far less per token than closed US
  models, so its share of spend is much smaller than its share of tokens.
- **Unattributed traffic is excluded**, and it is large: over the last 4 weeks the `other` row served about 53T
  tokens and stealth models about 5T (47T and 4T in the 4 weeks to Nov 8). If a stealth model belongs to a US lab, the
  margin narrows; in the latest week DeepSeek leads by 70.6T and the whole `other` row served 13.7T.
- **DeepSeek fine-tunes by other developers** (Nex-N1, TNG's R1T Chimera; about 2.8T in all since January) are not
  counted as DeepSeek.
- **Open-weight tags are hand-curated.** A new US model that publishes weights counts as closed until it is added to
  `us_weights.yaml`.
- **Classification and decision models are excluded by name** (`NON_GENERATIVE`). Counting them as closed US models
  would add 45.1T since January (Jev 43.6T, `pplx-decider` 1.5T), almost all since late September, and 6.7T in the
  week of Nov 23, which would put DeepSeek at 2.15× all US models instead of 2.44×. A new model of this kind counts
  until it is added to the list. Until the render of 2026-12-06, Jev was unattributed (its developer was not in
  `vendors.yaml`) and `pplx-decider` counted as closed US, so earlier weeks moved by up to 0.3T.
- **OpenRouter only.** It is a routing marketplace with free tiers, and it over-represents cheap, free and open
  models compared with first-party APIs, subscriptions and enterprise contracts. US labs' own APIs are not here.
- **Tokens are counted by each provider's own tokenizer**, so volumes are not strictly comparable.
- **Top-50 truncation:** a model drops into the `other` row on days it is outside the top 50, so the long tail of
  both groups is undercounted.

## Reproduce
`uv run cachereg reproduce receipts/deepseek-vs-us` (after `cachereg fetch` of openrouter_rankings and
`cachereg build --as-of 2026-12-06 --sources openrouter_rankings`). Token counts come from OpenRouter's rankings
dataset, which OpenRouter may revise in place, so a later fetch can differ.

Author: re-render the committed visuals with `cachereg render receipts/deepseek-vs-us`.
