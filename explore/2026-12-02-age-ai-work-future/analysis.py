"""Young adults, AI and work: do impact, felt threat, expectation and acceptance slope the same way by age?
(exploration)

Reads the study_figures mart (140) only. Four steps, each by age band as published (bands differ by source):
1. impact: Canaries Table 1, employment change Nov 2022–Jun 2026 in the most AI-exposed fifth of occupations
   relative to the least exposed (Panel A, no controls; Panel F, all controls, drawn lighter);
2. threat: Pew, "AI will lead to fewer jobs" 2024 → 2026, and "more concerned than excited" 2021–2026;
3. expectation: Blue Rose, an AI-run future "will probably happen" minus "probably will not";
4. acceptance: Blue Rose, would want a world without work, support UBI in that future, the future "sounds good".
A fifth visual puts one measure per step on a shared age axis. See README.md and
docs/plans/2026-12-02-age-ai-work-future.md. `cachereg render explore/2026-12-02-age-ai-work-future`.
"""

from __future__ import annotations

from datetime import date

import polars as pl

from cachereg.core.warehouse import query
from cachereg.story.model import Story

SOURCES = ["curated_study_figures"]
Z95 = 1.96
OPEN_TO = 80  # an open band (50+, 65+) is drawn to this age on the shared axis


def figures(con, measure: str) -> pl.DataFrame:
    """Every row of one measure, with an age label (`22–25`, `65+`, `All adults`) and a year."""
    got = query(
        con,
        'SELECT measure, publisher, response, "group", age_lo, age_hi, period_start, period_end, value, unit, '
        "std_error, n, publication, published_on, source_url, location FROM study_figures WHERE measure = ?",
        [measure],
    )
    if got.is_empty():
        raise ValueError(f"study_figures has no rows for {measure}")
    return got.with_columns(
        age=pl.when(pl.col("age_lo").is_null())
        .then(pl.lit("All adults"))
        .when(pl.col("age_hi").is_null())
        .then(pl.col("age_lo").cast(pl.String) + "+")
        .otherwise(pl.col("age_lo").cast(pl.String) + "–" + pl.col("age_hi").cast(pl.String)),
        year=pl.col("period_end").dt.year(),
    )


def by_age(df: pl.DataFrame) -> pl.DataFrame:
    """Age bands only (all adults dropped), youngest first."""
    return df.filter(pl.col("age_lo").is_not_null()).sort("age_lo")


def one(df: pl.DataFrame, **match) -> float:
    sub = df.filter(*[pl.col(k) == v for k, v in match.items()])
    if sub.height != 1:
        raise ValueError(f"expected one row for {match}, got {sub.height}")
    return sub["value"][0]


# --- 1. impact ------------------------------------------------------------------------------------


def impact(con) -> pl.DataFrame:
    """Percent change, most-exposed quintile vs least, by age: no controls and all controls, ±1.96 SE."""
    d = by_age(figures(con, "canaries_emp_change_vs_q1"))
    cols = []
    for resp, tag in (("q5_no_controls", "raw"), ("q5_all_controls", "ctrl")):
        part = d.filter(pl.col("response") == resp).select(
            "age",
            "age_lo",
            "age_hi",
            pl.col("n").alias(f"occupations_{tag}"),
            (100 * pl.col("value")).alias(f"pct_{tag}"),
            (100 * (pl.col("value") - Z95 * pl.col("std_error"))).alias(f"lo_{tag}"),
            (100 * (pl.col("value") + Z95 * pl.col("std_error"))).alias(f"hi_{tag}"),
        )
        cols.append(part)
    out = cols[0].join(cols[1].drop("age_lo", "age_hi", "occupations_ctrl"), on="age")
    college = d.filter(pl.col("response") == "q5_college_share").select(
        "age", (100 * pl.col("value")).alias("pct_college")
    )
    return out.join(college, on="age").sort("age_lo")


# --- 2. threat ------------------------------------------------------------------------------------


def jobs(con) -> pl.DataFrame:
    """Pew "fewer jobs", 2024 and 2026 by age (and all adults), with the change in points (ours)."""
    d = figures(con, "pew_ai_jobs_20y")
    wide = d.pivot(on="year", index=["age", "age_lo", "age_hi"], values="value").rename(
        {"2024": "y2024", "2026": "y2026"}
    )
    return wide.with_columns(change=pl.col("y2026") - pl.col("y2024")).sort("age_lo", nulls_last=True)


def concern(con) -> pl.DataFrame:
    """Pew "more concerned than excited", 2021–2026, by age."""
    return (
        by_age(figures(con, "pew_ai_concern")).select("age", "age_lo", "age_hi", "year", "value").sort("age_lo", "year")
    )


# --- 3. expectation and 4. acceptance (Blue Rose) ---------------------------------------------------


def expectation(con) -> pl.DataFrame:
    d = figures(con, "br_ai_run_future_likely")
    wide = d.pivot(on="response", index=["age", "age_lo", "age_hi"], values="value").rename(
        {"will_probably_happen": "will", "probably_will_not_happen": "wont"}
    )
    return wide.with_columns(net=pl.col("will") - pl.col("wont")).sort("age_lo", nulls_last=True)


ACCEPT = [  # (measure, responses summed, label)
    ("br_world_without_work", ["would_want"], "Would want a world without work"),
    ("br_ubi_jobless_future", ["strongly_support", "somewhat_support"], "Would support a basic income in it"),
    ("br_ai_run_future_view", ["good"], "Say an AI-run future sounds good"),
]


def acceptance(con) -> pl.DataFrame:
    parts = []
    for i, (measure, responses, label) in enumerate(ACCEPT):
        d = figures(con, measure).filter(pl.col("response").is_in(responses))
        parts.append(
            d.group_by("age", "age_lo", "age_hi")
            .agg(pl.col("value").sum())
            .with_columns(measure=pl.lit(label), measure_order=pl.lit(i))
        )
    return pl.concat(parts).sort("measure_order", "age_lo", nulls_last=True)


# --- 5. ladder --------------------------------------------------------------------------------------


def ladder(imp: pl.DataFrame, job: pl.DataFrame, exp: pl.DataFrame, acc: pl.DataFrame) -> pl.DataFrame:
    """One measure per step, by age band at its real ages (open bands drawn to OPEN_TO)."""
    steps = [
        ("1 Impact", "Jobs change, most AI-exposed work, %", imp.select("age", "age_lo", "age_hi",
                                                                                  pl.col("pct_raw").alias("value"))),
        ("2 Felt threat", "Rise since 2024: AI means fewer jobs, pts",
         job.filter(pl.col("age_lo").is_not_null()).select("age", "age_lo", "age_hi", pl.col("change").alias("value"))),
        ("3 Expectation", "Net: AI-run future will happen, pts",
         exp.filter(pl.col("age_lo").is_not_null()).select("age", "age_lo", "age_hi", pl.col("net").alias("value"))),
        ("4 Acceptance", "Would want a world without work, %",
         acc.filter((pl.col("measure_order") == 0) & pl.col("age_lo").is_not_null()).select("age", "age_lo", "age_hi",
                                                                                              "value")),
    ]  # fmt: skip
    out = []
    for i, (step, label, d) in enumerate(steps):
        out.append(
            d.with_columns(
                step=pl.lit(step),
                step_label=pl.lit(label),
                step_order=pl.lit(i),
                x0=pl.col("age_lo").cast(pl.Float64),
                x1=(pl.col("age_hi").fill_null(OPEN_TO) + 1).cast(pl.Float64),  # a band covers its last year
                youngest=pl.col("age_lo") == pl.col("age_lo").min(),
            )
        )
    return pl.concat(out, how="diagonal").sort("step_order", "age_lo")


# --- story --------------------------------------------------------------------------------------------


def build(con, as_of: date, cfg: dict) -> Story:
    imp, job, conc, exp, acc = impact(con), jobs(con), concern(con), expectation(con), acceptance(con)
    lad = ladder(imp, job, exp, acc)
    nyfed = figures(con, "nyfed_recent_grads")
    adp = figures(con, "adp_canaries_yoy")
    button = by_age(figures(con, "br_stop_ai_button")).filter(
        pl.col("response").is_in(["definitely_push", "probably_push"])
    )
    button = button.group_by("age", "age_lo").agg(pl.col("value").sum()).sort("age_lo")

    young, old = imp.row(0, named=True), imp.row(-1, named=True)
    j18 = job.filter(pl.col("age") == "18–29").row(0, named=True)
    e_young, e_old = (exp.filter(pl.col("age") == a).row(0, named=True) for a in ("18–34", "65+"))
    want = acc.filter(pl.col("measure_order") == 0)
    w_young, w_old = (one(want, age=a) for a in ("18–34", "65+"))
    c = conc.pivot(on="year", index=["age", "age_lo"], values="value").sort("age_lo")
    c_young = c.row(0, named=True)

    pew_note = (
        "Pew Research Center, 'Young adults in the U.S. are increasingly wary of AI, concerned it will take jobs' "
        "(Aug 18, 2026)"
    )
    br_note = "Blue Rose Research, 'Public Attitudes Toward AI and the Future' (Nov 22, 2026), web panel, Nov 19–20"
    cn_note = ("Brynjolfsson, Chandar & Chen, 'Canaries in the Coal Mine?' (Stanford Digital Economy Lab, rev. Aug 12, "
               "2026), Table 1; ADP payroll data")  # fmt: skip

    by_visual = {
        "impact": {
            "title": "Only the youngest workers lost ground in the jobs\nmost exposed to AI ("
            + f"{young['pct_raw']:+.0f}".replace("-", "−")
            + "% for ages 22–25)",
            "subtitle": (
                "Employment change, November 2022 to June 2026, in the fifth of occupations most exposed to AI, "
                "relative to the least-exposed fifth, by age. Lines: 95% confidence intervals."
            ),
            "notes": [
                "Filled: no controls. Hollow: controlling for interest-rate exposure, college share and work from "
                "home. "
                "Descriptive, not causal. Source: " + cn_note + ".",
            ],
        },
        "threat-jobs": {
            "title": f"Young adults' expectation that AI will cost jobs rose\nthe most, to {j18['y2026']:.0f}%",
            "subtitle": (
                "Share of U.S. adults who say AI will lead to fewer jobs in the U.S. over the next 20 years, "
                "2024 and 2026, by age."
            ),
            "notes": [f"Change in points is ours. Source: {pew_note}; surveys Aug 12–18, 2024 and Jun 22–28, 2026."],
        },
        "threat-concern": {
            "title": (
                "Young adults went from the least concerned about AI\n"
                f"to {c_young['2026']:.0f}% more concerned than excited"
            ),
            "subtitle": (
                "Share of U.S. adults who say the increased use of AI in daily life makes them more concerned than "
                "excited, 2021–2026, by age."
            ),
            "notes": [f"2021 question wording differed slightly. Source: {pew_note}."],
        },
        "expectation": {
            "title": "Young adults are likelier to expect an AI-run future;\nthose 65+ lean the other way",
            "subtitle": (
                "AI doing nearly all the work and decisions while people live comfortably with little control: "
                "share saying it will probably happen, and share saying it probably will not, by age."
            ),
            "notes": [f"Net (points) is ours; 'not sure' not shown. Source: {br_note}."],
        },
        "acceptance": {
            "title": (
                "Young adults are more willing to live in it:\n"
                f"{w_young:.0f}% would want a world without work, vs {w_old:.0f}% of those 65+"
            ),
            "subtitle": "Share of U.S. adults by age; the AI-run future is the one described in the expectation chart.",
            "notes": [f"Basic income: strongly plus somewhat support (sum is ours). Source: {br_note}."],
        },
        "ladder": {
            "title": "At each step from labour market to attitudes,\nthe youngest adults stand out",
            "subtitle": (
                "Four measures by age band, each drawn across the ages it covers (bands differ by source). "
                "In lime, each measure's youngest band."
            ),
            "notes": [
                "Sources: 1 Canaries paper, Table 1, no controls (ADP payroll); 2 Pew (change ours); 3–4 Blue Rose "
                "Research, Nov 2026. 50+ and 65+ drawn to 80. Averages by age from four samples, not the same people.",
            ],
        },
    }
    return Story(
        title=by_visual["ladder"]["title"],
        subtitle=by_visual["ladder"]["subtitle"],
        frames={
            "impact": imp,
            "jobs": job,
            "concern": conc,
            "expectation": exp,
            "acceptance": acc,
            "ladder": lad,
            "nyfed": nyfed.select("response", "age", "period_start", "period_end", "value"),
            "adp": adp.select("response", "age", "period_start", "period_end", "value"),
            "button": button,
        },
        sources=SOURCES,
        as_of=as_of,
        method="published survey and study figures, recorded by hand (curated_study_figures); our arithmetic labelled",
        caveats=[
            "Age-band averages from four different samples: the chain cannot show that the young adults who expect "
            "the change are the ones who accept it.",
            f"Canaries gaps are descriptive, not causal: with all controls the 22–25 estimate is "
            f"{young['pct_ctrl']:+.1f}% (not significant); with college share alone "
            f"{young['pct_college']:+.1f}%. ADP's "
            "sample is not the U.S. labour market, and some divergence predates generative AI.",
            "Blue Rose is a web panel weighted to U.S. adults; Pew a probability panel. Age bands differ by source.",
            "Young adults are also more open to AI ideas unrelated to work (AI consciousness, AI rights), so part of "
            "the gradient may be generational rather than a response to threat.",
        ],
        by_visual=by_visual,
        extra={
            "young_pct": young["pct_raw"],
            "old_pct": old["pct_raw"],
            "exp_young_net": e_young["net"],
            "exp_old_net": e_old["net"],
        },
    )


def table(story: Story) -> pl.DataFrame:
    return story.frames["ladder"].select("step", "age", "value")
