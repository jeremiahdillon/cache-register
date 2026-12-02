"""Stage the curated study figures: the newest stored copy only, after checking it is append-only.

Every older stored copy must appear unchanged in the newest (rows are only appended), so `study_figures`
holds each `id` once, and mart 140 selects rows by `recorded_on` and `supersedes` as of `as_of` (Exact).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import polars as pl
import yaml

from cachereg.core.paths import staged_dir
from cachereg.core.store import list_fetches
from cachereg.sources._curated import CuratedError
from cachereg.sources.curated_study_figures import dataset

SOURCE = "curated_study_figures"
DATES = ("period_start", "period_end", "published_on", "recorded_on")
SCHEMA = {
    "id": pl.String,
    "measure": pl.String,
    "response": pl.String,
    "group": pl.String,
    "age_lo": pl.Int64,
    "age_hi": pl.Int64,
    "period_start": pl.Date,
    "period_end": pl.Date,
    "value": pl.Float64,
    "unit": pl.String,
    "std_error": pl.Float64,
    "n": pl.Int64,
    "publication": pl.String,
    "published_on": pl.Date,
    "source_url": pl.String,
    "location": pl.String,
    "read_from": pl.String,
    "recorded_on": pl.Date,
    "supersedes": pl.String,
    "notes": pl.String,
    "fetch_id": pl.String,
}
MEASURES_SCHEMA = {
    "measure": pl.String,
    "publisher": pl.String,
    "measure_label": pl.String,
    "wording": pl.String,
    "responses": pl.List(pl.String),
    "units": pl.List(pl.String),
}


def vintage_at(as_of: date) -> dict | None:
    """The dataset as known on ``as_of`` (PLAN §4.4): the newest `recorded_on` on or before it."""
    path = staged_dir(SOURCE) / "study_figures.parquet"
    if not path.is_file():
        return None
    seen = pl.read_parquet(path, columns=["recorded_on"]).filter(pl.col("recorded_on") <= as_of)
    if seen.is_empty():
        return None
    return {"kind": "recorded_on", "value": f"{seen.height} rows", "date": seen["recorded_on"].max().isoformat()}


def stage() -> dict[str, pl.DataFrame]:
    fetches = list_fetches(SOURCE)
    if not fetches:
        raise ValueError(f"{SOURCE}: no stored copy (run `cachereg fetch {SOURCE}`)")
    newest = fetches[-1]
    body = newest.read(dataset.FILE)
    for older in fetches[:-1]:
        try:
            dataset.check_append_only(older.read(dataset.FILE), body)
        except CuratedError as e:
            raise ValueError(f"{SOURCE}: copy {newest.manifest['fetch_id']} is not append-only over "
                             f"{older.manifest['fetch_id']}: {e}") from None  # fmt: skip
    vocab = dataset.check_vocab(yaml.safe_load(newest.read(dataset.VOCAB)) or {})
    out = []
    for r in dataset.validate(body, vocab):
        row = dict(r)
        for col in DATES:
            row[col] = date.fromisoformat(r[col])
        row["value"] = float(Decimal(r["value"]))
        row["std_error"] = float(Decimal(r["std_error"])) if r["std_error"] else None
        for col in ("age_lo", "age_hi", "n"):
            row[col] = int(r[col]) if r[col] else None
        row["supersedes"] = r["supersedes"] or None
        row["notes"] = r["notes"] or None
        out.append(row | {"fetch_id": newest.manifest["fetch_id"]})
    measures = [
        {
            "measure": k,
            "publisher": v["publisher"],
            "measure_label": v["label"],
            "wording": " ".join(str(v["wording"]).split()),
            "responses": [str(x) for x in v["responses"]],
            "units": list(v["units"]),
        }
        for k, v in vocab["measures"].items()
    ]
    return {
        "study_figures": pl.DataFrame(out, schema=SCHEMA, orient="row"),
        "measures": pl.DataFrame(measures, schema=MEASURES_SCHEMA, orient="row"),
        "_rejected_rows": pl.DataFrame({"rejected": [0]}),
    }
