-- inputs: curated_study_figures
-- Curated study figures (docs/plans/2026-12-02-age-ai-work-future.md): cells of published survey and study
-- tables (shares of respondents by age band, employment estimates with standard errors), as the dataset knew
-- them on as_of.
-- Variables set by cachereg.build: as_of.
-- Assumptions (documented in every analysis that uses these marts):
--   * Exact by `recorded_on`: a row is visible when recorded on or before as_of and not superseded by a row
--     recorded on or before as_of.
--   * values are as published, in `unit` (percent, or proportion for the Canaries coefficients); never converted
--     here. Age bands differ between publishers (age_lo / age_hi; age_hi NULL for an open band, both NULL for
--     all adults).

CREATE OR REPLACE TABLE study_figures AS
WITH known AS (
    SELECT * FROM stg_curated_study_figures_study_figures WHERE recorded_on <= getvariable('as_of')
)
SELECT
    k.id,
    k.measure,
    m.publisher,
    m.measure_label,
    m.wording,
    k.response,
    k."group",
    k.age_lo,
    k.age_hi,
    k.period_start,
    k.period_end,
    k.value,
    k.unit,
    k.std_error,
    k.n,
    k.publication,
    k.published_on,
    k.source_url,
    k.location,
    k.read_from,
    k.recorded_on,
    k.supersedes,
    k.notes
FROM known k
LEFT JOIN stg_curated_study_figures_measures m USING (measure)
WHERE k.id NOT IN (SELECT supersedes FROM known WHERE supersedes IS NOT NULL);
