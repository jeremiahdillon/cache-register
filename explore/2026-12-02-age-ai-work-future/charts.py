"""Charts for the young-adults-AI-and-work exploration (render contract: src/cachereg/render.py).

In every chart the youngest band is in the accent and the others in greys, so the eye follows the young.
* impact: dot per age group with 95% whiskers (no controls, filled); the all-controls estimate hollow and lighter.
* threat_jobs: dumbbell, 2024 → 2026, by age; change in points at the right.
* threat_concern: one line per age group, 2021–2026; the youngest in the accent.
* expectation: per age group, "will probably happen" and "probably will not" as paired bars; net at the right.
* acceptance: three rows (one per question), one dot per age group on a shared 0–50% axis.
* ladder: four stacked panels on a shared age axis (18–80); each band a segment across its real ages.
"""

from __future__ import annotations

import altair as alt
import polars as pl

from cachereg.story.model import Story
from cachereg.viz.brand import brand, color
from cachereg.viz.fit import fit, split
from cachereg.viz.theme import vl_config

GREYS = ["#858B9B", "#A4AAB8", "#C3C8D3", "#6E7484", "#B4BAC8", "#5B6070"]
OLD = "#858B9B"
LABEL_PX, AXIS_PX = 16, 15


def _text(fs: float, size: float = LABEL_PX, **kw) -> dict:
    return {"font": brand()["fonts"]["body"], "fontSize": size * fs, **kw}


def _signed(v: float, unit: str = "") -> str:
    """+3.1 / −17.9 with a true minus sign."""
    s = f"{v:+.0f}" if v == round(v) else f"{v:+.1f}"
    return s.replace("-", "−") + unit


def _ink(ages: list[str]) -> alt.Scale:
    return alt.Scale(domain=ages, range=[color("accent")] + [OLD] * (len(ages) - 1))


# --- impact ------------------------------------------------------------------------------------------


def _impact(story: Story, width: float, height: float, fs: float, interactive: bool) -> alt.LayerChart:
    d = story.frames["impact"].with_columns(
        label=pl.col("pct_raw").map_elements(lambda v: _signed(v, "%"), return_dtype=pl.String)
    )
    ages = d["age"].to_list()
    x = alt.X(
        "age:N",
        sort=ages,
        title="Age",
        axis=alt.Axis(labelFontSize=(AXIS_PX + 2) * fs, labelFont=brand()["fonts"]["body"], labelAngle=0),
        scale=alt.Scale(paddingInner=0.2),
    )
    y_scale = alt.Scale(domain=[-26, 14], nice=False)
    y = alt.Y(
        "pct_raw:Q",
        scale=y_scale,
        title="% change vs least-exposed jobs",
        axis=alt.Axis(
            values=[-20, -10, 0, 10],
            labelExpr="replace(format(datum.value, '+d'), '-', '−')",
            labelFontSize=AXIS_PX * fs,
        ),
    )
    clr = alt.Color("age:N", scale=_ink(ages), legend=None)
    data = alt.Data(values=d.to_dicts())
    base = alt.Chart(data)
    zero = (
        alt.Chart(alt.Data(values=[{"z": 0}]))
        .mark_rule(color=color("muted"), strokeWidth=1.5 * fs)
        .encode(y=alt.Y("z:Q", scale=y_scale))
    )
    off = 22 * fs  # the controlled estimate sits to the right of the raw one
    ctrl_whisker = base.mark_rule(strokeWidth=2 * fs, opacity=0.35, xOffset=off).encode(
        x=x, y=alt.Y("lo_ctrl:Q", scale=y_scale), y2="hi_ctrl:Q", color=clr
    )
    ctrl_dot = base.mark_point(size=110 * fs**2, filled=False, strokeWidth=2 * fs, opacity=0.5, xOffset=off).encode(
        x=x, y=alt.Y("pct_ctrl:Q", scale=y_scale), color=clr
    )
    whisker = base.mark_rule(strokeWidth=3.5 * fs).encode(
        x=x, y=alt.Y("lo_raw:Q", scale=y_scale), y2="hi_raw:Q", color=clr
    )
    dot = base.mark_circle(size=260 * fs**2, opacity=1).encode(x=x, y=y, color=clr)
    if interactive:
        dot = dot.encode(tooltip=["age:N", "label:N", alt.Tooltip("pct_ctrl:Q", title="with controls", format="+.1f")])
    label = base.mark_text(align="right", dx=-16 * fs, **_text(fs, LABEL_PX + 1, fontWeight="bold")).encode(
        x=x, y=y, text="label:N", color=clr
    )
    return alt.layer(zero, ctrl_whisker, ctrl_dot, whisker, dot, label).properties(width=width, height=height)


def impact(story: Story, width, height, font_scale: float = 1.0, interactive: bool = False):
    return fit(
        lambda w, h: _impact(story, w, h, font_scale, interactive).configure(**vl_config(font_scale)), width, height
    )


# --- threat: jobs ------------------------------------------------------------------------------------


def _threat_jobs(story: Story, width: float, height: float, fs: float, interactive: bool) -> alt.LayerChart:
    d = (
        story.frames["jobs"]
        .filter(pl.col("age_lo").is_not_null())
        .with_columns(
            chg=pl.col("change").map_elements(lambda v: _signed(v, " pts"), return_dtype=pl.String),
            a=pl.col("y2024").cast(pl.Int64).cast(pl.String) + "%",
            b=pl.col("y2026").cast(pl.Int64).cast(pl.String) + "%",
        )
    )
    ages = d["age"].to_list()
    x_scale = alt.Scale(domain=[50, 90], nice=False)
    x = alt.X(
        "y2024:Q",
        scale=x_scale,
        title="% who say AI will lead to fewer jobs",
        axis=alt.Axis(values=[50, 60, 70, 80], labelExpr="datum.value + '%'", labelFontSize=AXIS_PX * fs),
    )
    y = alt.Y(
        "age:N",
        sort=ages,
        title=None,
        axis=alt.Axis(labelFontSize=(AXIS_PX + 3) * fs, labelFont=brand()["fonts"]["body"], grid=False),
    )
    clr = alt.Color("age:N", scale=_ink(ages), legend=None)
    base = alt.Chart(alt.Data(values=d.to_dicts())).encode(y=y)
    link = base.mark_rule(strokeWidth=4 * fs, opacity=0.6).encode(x=x, x2="y2026:Q", color=clr)
    before = base.mark_circle(size=170 * fs**2, opacity=1, color=GREYS[5]).encode(x=x)
    after = base.mark_circle(size=260 * fs**2, opacity=1).encode(x=alt.X("y2026:Q", scale=x_scale), color=clr)
    a = base.mark_text(align="right", dx=-14 * fs, **_text(fs, LABEL_PX - 1, color=color("text_secondary"))).encode(
        x=x, text="a:N"
    )
    b = base.mark_text(align="left", dx=15 * fs, **_text(fs, LABEL_PX, color=color("text"))).encode(
        x=alt.X("y2026:Q", scale=x_scale), text="b:N"
    )
    chg = base.mark_text(align="right", **_text(fs, LABEL_PX + 1, fontWeight="bold")).encode(
        x=alt.datum(90), text="chg:N", color=clr
    )
    first = d.row(0, named=True)
    key = alt.Data(
        values=[{"x": first["y2024"], "t": "2024", "age": ages[0]}, {"x": first["y2026"], "t": "2026", "age": ages[0]}]
    )
    key_lab = (
        alt.Chart(key)
        .mark_text(baseline="bottom", dy=-20 * fs, **_text(fs, LABEL_PX - 2, color=color("text_secondary")))
        .encode(x=alt.X("x:Q", scale=x_scale), y=alt.Y("age:N", sort=ages), text="t:N")
    )
    if interactive:
        after = after.encode(tooltip=["age:N", "a:N", "b:N", "chg:N"])
    return alt.layer(link, before, after, a, b, chg, key_lab).properties(width=width, height=height)


def threat_jobs(story: Story, width, height, font_scale: float = 1.0, interactive: bool = False):
    return fit(
        lambda w, h: _threat_jobs(story, w, h, font_scale, interactive).configure(**vl_config(font_scale)),
        width,
        height,
    )


# --- threat: concern ---------------------------------------------------------------------------------


def _threat_concern(story: Story, width: float, height: float, fs: float, interactive: bool) -> alt.LayerChart:
    d = story.frames["concern"]
    ages = list(dict.fromkeys(d["age"].to_list()))
    clr = alt.Color("age:N", scale=alt.Scale(domain=ages, range=[color("accent"), *GREYS[:3]]), legend=None)
    x_scale = alt.Scale(domain=[2021, 2026.9], nice=False)
    x = alt.X(
        "year:Q",
        scale=x_scale,
        title=None,
        axis=alt.Axis(values=list(range(2021, 2027)), format="d", labelFontSize=AXIS_PX * fs),
    )
    y_scale = alt.Scale(domain=[20, 70], nice=False)
    y = alt.Y(
        "value:Q",
        scale=y_scale,
        title="% more concerned than excited",
        axis=alt.Axis(values=[20, 30, 40, 50, 60, 70], labelExpr="datum.value + '%'", labelFontSize=AXIS_PX * fs),
    )
    d = d.with_columns(young=pl.col("age") == ages[0])
    base = alt.Chart(alt.Data(values=d.to_dicts())).encode(x=x, y=y, color=clr, detail="age:N")
    lines = base.mark_line(strokeWidth=2.5 * fs, opacity=0.8).encode(
        strokeWidth=alt.condition("datum.young", alt.value(4.5 * fs), alt.value(2.2 * fs))
    )
    pts = base.mark_circle(size=80 * fs**2, opacity=1)
    if interactive:
        pts = pts.encode(tooltip=["age:N", "year:Q", "value:Q"])
    ends = d.filter(pl.col("year").is_in([2021, 2026])).with_columns(
        text=pl.col("value").cast(pl.Int64).cast(pl.String) + "%",
        name=pl.when(pl.col("year") == 2026).then(
            pl.col("age") + "  " + pl.col("value").cast(pl.Int64).cast(pl.String) + "%"
        ),
    )
    # end labels: the 2026 values are close (47–59), so nudge them apart by a fixed order
    nudge = {"18–29": 0, "30–49": 0, "50–64": 0, "65+": 0}
    last = ends.filter(pl.col("year") == 2026).sort("value")
    prev = None
    for r in last.iter_rows(named=True):
        v = r["value"] + nudge[r["age"]]
        if prev is not None and v - prev < 3.2:
            nudge[r["age"]] = prev + 3.2 - r["value"]
        prev = r["value"] + nudge[r["age"]]
    last = last.with_columns(
        ly=pl.struct("age", "value").map_elements(lambda s: s["value"] + nudge[s["age"]], return_dtype=pl.Float64)
    )
    end_lab = (
        alt.Chart(alt.Data(values=last.to_dicts()))
        .mark_text(align="left", dx=12 * fs, **_text(fs, LABEL_PX, fontWeight="bold"))
        .encode(x=alt.X("year:Q", scale=x_scale), y=alt.Y("ly:Q", scale=y_scale), text="name:N", color=clr)
    )
    start = ends.filter((pl.col("year") == 2021) & pl.col("young"))
    start_lab = (
        alt.Chart(alt.Data(values=start.to_dicts()))
        .mark_text(align="left", dy=20 * fs, **_text(fs, LABEL_PX, fontWeight="bold"))
        .encode(x=alt.X("year:Q", scale=x_scale), y=alt.Y("value:Q", scale=y_scale), text="text:N", color=clr)
    )
    return alt.layer(lines, pts, end_lab, start_lab).properties(width=width, height=height)


def threat_concern(story: Story, width, height, font_scale: float = 1.0, interactive: bool = False):
    return fit(
        lambda w, h: _threat_concern(story, w, h, font_scale, interactive).configure(**vl_config(font_scale)),
        width,
        height,
    )


# --- expectation -------------------------------------------------------------------------------------


def _expectation(story: Story, width: float, height: float, fs: float, interactive: bool) -> alt.LayerChart:
    d = story.frames["expectation"].filter(pl.col("age_lo").is_not_null())
    ages = d["age"].to_list()
    long = pl.concat(
        [
            d.select(
                "age",
                pl.lit("Will probably happen").alias("answer"),
                pl.col("will").alias("value"),
                pl.lit(0).alias("k"),
            ),
            d.select(
                "age", pl.lit("Probably will not").alias("answer"), pl.col("wont").alias("value"), pl.lit(1).alias("k")
            ),
        ]
    ).with_columns(
        text=pl.col("value").cast(pl.Int64).cast(pl.String) + "%",
        ink=pl.when(pl.col("k") == 1)
        .then(pl.lit("wont"))
        .when(pl.col("age") == ages[0])
        .then(pl.lit("young"))
        .otherwise(pl.lit("will")),
    )
    nets = d.with_columns(
        text=pl.col("net").map_elements(lambda v: "net " + _signed(v), return_dtype=pl.String),
        young=pl.col("age") == ages[0],
    )
    ink = alt.Color(
        "ink:N", scale=alt.Scale(domain=["young", "will", "wont"], range=[color("accent"), OLD, "#4A4F5C"]), legend=None
    )
    x_scale = alt.Scale(domain=[0, 64], nice=False)
    y = alt.Y(
        "age:N",
        sort=ages,
        title=None,
        axis=alt.Axis(labelFontSize=(AXIS_PX + 3) * fs, labelFont=brand()["fonts"]["body"], grid=False),
    )
    y_off = alt.YOffset(
        "answer:N", sort=["Will probably happen", "Probably will not"], scale=alt.Scale(paddingInner=0.15)
    )
    base = alt.Chart(alt.Data(values=long.to_dicts())).encode(y=y, yOffset=y_off)
    bars = base.mark_bar(cornerRadiusEnd=3 * fs).encode(
        x=alt.X("value:Q", scale=x_scale, title=None, axis=None), color=ink
    )
    if interactive:
        bars = bars.encode(tooltip=["age:N", "answer:N", "text:N"])
    vals = base.mark_text(align="left", dx=8 * fs, **_text(fs, LABEL_PX - 1, color=color("text_secondary"))).encode(
        x=alt.X("value:Q", scale=x_scale), text="text:N"
    )
    net = (
        alt.Chart(alt.Data(values=nets.to_dicts()))
        .mark_text(align="right", **_text(fs, LABEL_PX + 1, fontWeight="bold"))
        .encode(
            y=y,
            x=alt.datum(64),
            text="text:N",
            color=alt.condition("datum.young", alt.value(color("accent")), alt.value(color("text_secondary"))),
        )
    )
    legend = [
        alt.Chart(alt.Data(values=[{"t": t}]))
        .mark_text(align="left", baseline="bottom", **_text(fs, LABEL_PX - 1, color=c, fontWeight="bold"))
        .encode(x=alt.datum(x0), y=alt.value(-10 * fs), text="t:N")
        for t, c, x0 in (("■ Will probably happen", OLD, 0), ("■ Probably will not", "#6E7484", 22))
    ]
    return alt.layer(bars, vals, net, *legend).properties(width=width, height=height)


def expectation(story: Story, width, height, font_scale: float = 1.0, interactive: bool = False):
    return fit(
        lambda w, h: _expectation(story, w, h, font_scale, interactive).configure(**vl_config(font_scale)),
        width,
        height,
    )


# --- acceptance --------------------------------------------------------------------------------------


def _acceptance(story: Story, width: float, height: float, fs: float, interactive: bool) -> alt.VConcatChart:
    """One strip per question (stacked, shared 0–50% axis), one dot per age band."""
    d = story.frames["acceptance"].filter(pl.col("age_lo").is_not_null())
    ages = list(dict.fromkeys(d["age"].to_list()))
    measures = list(dict.fromkeys(d.sort("measure_order")["measure"].to_list()))
    d = d.with_columns(
        text=pl.col("value").cast(pl.Int64).cast(pl.String) + "%",
        young=pl.col("age") == ages[0],
        oldest=pl.col("age") == ages[-1],
        row=pl.lit(0),
    )
    n, gap, head, foot = len(measures), 14 * fs, 34 * fs, 40 * fs
    heights = split(height - gap * (n - 1) - head * n - foot, n)
    x_scale = alt.Scale(domain=[0, 50], nice=False)
    ink = alt.Color("age:N", scale=alt.Scale(domain=ages, range=[color("accent"), *GREYS[:3]]), legend=None)
    panels = []
    for i, (m, h) in enumerate(zip(measures, heights, strict=True)):
        last = i == n - 1
        x = alt.X(
            "value:Q",
            scale=x_scale,
            title="% of U.S. adults" if last else None,
            axis=alt.Axis(
                values=[0, 10, 20, 30, 40, 50], labels=last, labelExpr="datum.value + '%'", labelFontSize=AXIS_PX * fs
            ),
        )
        y = alt.Y("row:O", title=None, axis=None)
        p = d.filter(pl.col("measure") == m)
        base = alt.Chart(alt.Data(values=p.to_dicts())).encode(x=x, y=y)
        span = (
            alt.Chart(alt.Data(values=[{"lo": p["value"].min(), "hi": p["value"].max(), "row": 0}]))
            .mark_rule(color=color("muted"), strokeWidth=3 * fs)
            .encode(x=alt.X("lo:Q", scale=x_scale), x2="hi:Q", y=y)
        )
        dots = base.mark_circle(size=300 * fs**2, opacity=1, stroke=color("canvas"), strokeWidth=2 * fs).encode(
            color=ink
        )
        if interactive:
            dots = dots.encode(tooltip=["age:N", "text:N"])
        ends = p.filter(pl.col("young") | pl.col("oldest")).with_columns(lab=pl.col("age") + " " + pl.col("text"))
        lab = (
            alt.Chart(alt.Data(values=ends.to_dicts()))
            .mark_text(dy=-22 * fs, **_text(fs, LABEL_PX, fontWeight="bold"))
            .encode(
                x=x,
                y=y,
                text="lab:N",
                color=alt.condition("datum.young", alt.value(color("accent")), alt.value(color("text_secondary"))),
            )
        )
        layers = [span, dots, lab]
        if i == 0:
            mids = p.filter(~(pl.col("young") | pl.col("oldest")))
            layers.append(
                alt.Chart(alt.Data(values=mids.to_dicts()))
                .mark_text(dy=24 * fs, **_text(fs, LABEL_PX - 3, color=color("text_secondary")))
                .encode(x=x, y=y, text="age:N")
            )
        title = alt.TitleParams(
            text=m,
            anchor="start",
            font=brand()["fonts"]["body"],
            fontSize=(LABEL_PX + 2) * fs,
            fontWeight="bold",
            color=color("text"),
            offset=4 * fs,
        )
        panels.append(alt.layer(*layers).properties(width=width, height=h, title=title))
    return alt.vconcat(*panels, spacing=gap)


def acceptance(story: Story, width, height, font_scale: float = 1.0, interactive: bool = False):
    return fit(
        lambda w, h: _acceptance(story, w, h, font_scale, interactive).configure(**vl_config(font_scale)), width, height
    )


# --- ladder ------------------------------------------------------------------------------------------


def _ladder(story: Story, width: float, height: float, fs: float, interactive: bool) -> alt.ConcatChart:
    """Four panels, each with its own age axis: in a row (very wide box), a 2×2 grid, or a column (tall box)."""
    d = story.frames["ladder"].with_columns(
        mid=(pl.col("x0") + pl.col("x1")) / 2,
        text=pl.col("value").map_elements(lambda v: _signed(v), return_dtype=pl.String),
    )
    steps = d.select("step_order", "step", "step_label").unique().sort("step_order").to_dicts()
    n = len(steps)
    cols = n if width > 2.5 * height else (2 if width > height else 1)  # a row, a 2×2 grid or a column
    rows = n // cols
    gap = 30 * fs
    head, foot = 62 * fs, 34 * fs  # each panel's title and subtitle; the age axis under every panel
    col_w = split(width - gap * (cols - 1), cols)
    row_h = split(height - gap * (rows - 1) - (head + foot) * rows, rows)
    widths = [col_w[i % cols] for i in range(n)]
    heights = [row_h[i // cols] for i in range(n)]
    x_scale = alt.Scale(domain=[18, 81], nice=False)
    panels = []
    for s, w, h in zip(steps, widths, heights, strict=True):
        p = d.filter(pl.col("step_order") == s["step_order"])
        lo, hi = min(p["value"].min(), 0), max(p["value"].max(), 0)
        pad = (hi - lo) * 0.3 or 1
        y_scale = alt.Scale(domain=[lo - pad * 0.3, hi + pad], nice=False)
        show = True
        x = alt.X(
            "x0:Q",
            scale=x_scale,
            title="Age" if show else None,
            axis=alt.Axis(
                values=[20, 40, 60, 80] if cols > 1 else [20, 30, 40, 50, 60, 70, 80],
                labels=show,
                labelFontSize=AXIS_PX * fs,
                grid=True,
                gridColor="#1C1F27",
            ),
        )
        y = alt.Y("value:Q", scale=y_scale, title=None, axis=None)
        base = alt.Chart(alt.Data(values=p.to_dicts()))
        ink = alt.condition("datum.youngest", alt.value(color("accent")), alt.value(OLD))
        zero = (
            alt.Chart(alt.Data(values=[{"z": 0}]))
            .mark_rule(color=color("muted"), strokeWidth=1 * fs)
            .encode(y=alt.Y("z:Q", scale=y_scale, axis=None))
        )
        seg = base.mark_rule(strokeWidth=7 * fs, strokeCap="butt").encode(x=x, x2="x1:Q", y=y, color=ink)
        if interactive:
            seg = seg.encode(tooltip=["age:N", "value:Q"])
        ends = alt.Chart(
            alt.Data(
                values=p.filter(
                    (pl.col("age_lo") == p["age_lo"].min()) | (pl.col("age_lo") == p["age_lo"].max())
                ).to_dicts()
            )
        )
        val = ends.mark_text(baseline="bottom", dy=-8 * fs, **_text(fs, LABEL_PX - 2, fontWeight="bold")).encode(
            x=alt.X("mid:Q", scale=x_scale), y=y, text="text:N", color=ink
        )
        title = alt.TitleParams(
            text=s["step"][2:],
            subtitle=s["step_label"],
            anchor="start",
            font=brand()["fonts"]["body"],
            fontSize=(LABEL_PX + 1) * fs,
            fontWeight="bold",
            color=color("text"),
            subtitleFont=brand()["fonts"]["body"],
            subtitleFontSize=(LABEL_PX - 3) * fs,
            subtitleColor=color("text_secondary"),
            offset=8 * fs,
            limit=w,
        )
        panels.append(alt.layer(zero, seg, val).properties(width=w, height=h, title=title))
    if cols == 1:
        return alt.vconcat(*panels, spacing=gap)
    lines = [alt.hconcat(*panels[r * cols : (r + 1) * cols], spacing=gap) for r in range(rows)]
    return lines[0] if rows == 1 else alt.vconcat(*lines, spacing=gap)


def ladder(story: Story, width, height, font_scale: float = 1.0, interactive: bool = False):
    return fit(
        lambda w, h: _ladder(story, w, h, font_scale, interactive).configure(**vl_config(font_scale)), width, height
    )
