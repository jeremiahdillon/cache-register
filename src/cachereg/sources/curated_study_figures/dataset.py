"""The curated study-figures file: its columns, validation and the append-only rule.

`config/curated/study_figures.csv` holds one row per cell of a published survey or study table: a share of
respondents giving one answer, or an estimate with its standard error, for one group (all adults or an age
band) over one field or measurement window (docs/plans/2026-12-02-age-ai-work-future.md).
`config/curated/study_measures.yaml` is its controlled vocabulary: each measure with its publisher, the
exact question or definition, the responses it may carry and its units.

Unlike `curated_disclosures`, a row carries no quote: most of these figures are chart labels or table cells.
Instead it says where the figure is (`location`) and how it was read (`read_from`). Validation is shared by
`fetch`, `stage` and the tests; it catches a row filed against the wrong measure, group or unit, not a misread
source.

`check_append_only(old, new)` refuses an edited or removed row. It runs in the pre-push hook and in CI
(`python -m cachereg.sources.curated_study_figures.dataset --base <sha> [--head <sha>]`).
"""

from __future__ import annotations

import math
import re
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

import yaml

from cachereg.core.paths import REPO_ROOT
from cachereg.sources import _curated
from cachereg.sources._curated import CuratedError

CURATED_DIR = REPO_ROOT / "config" / "curated"
FILE = "study_figures.csv"
VOCAB = "study_measures.yaml"
REPO_PATH = f"config/curated/{FILE}"  # for `git show <sha>:<path>`

COLUMNS = (
    "id", "measure", "response", "group", "age_lo", "age_hi", "period_start", "period_end", "value", "unit",
    "std_error", "n", "publication", "published_on", "source_url", "location", "read_from", "recorded_on",
    "supersedes", "notes",
)  # fmt: skip
OPTIONAL = ("age_lo", "age_hi", "std_error", "n", "supersedes", "notes")
REQUIRED = tuple(c for c in COLUMNS if c not in OPTIONAL)
READ_FROM = ("text", "table", "chart_label", "chart_data")
UNITS = ("percent", "proportion")  # percent: 0–100 share or % change; proportion: a fraction (−0.179 = −17.9%)
SLUG = re.compile(r"[a-z0-9]+(?:_[a-z0-9]+)*")
SUFFIX = re.compile(r"[2-9]|[1-9]\d+")  # the n of a correction: <base>-2, <base>-3, …


def load_vocab(path: Path | None = None) -> dict:
    """`{measures: {id: {publisher, label, wording, responses: [...], units: [...]}}}`, checked."""
    data = yaml.safe_load((path or CURATED_DIR / VOCAB).read_text()) or {}
    return check_vocab(data)


def check_vocab(data: dict) -> dict:
    measures = data.get("measures") or {}
    for name, m in measures.items():
        if not SLUG.fullmatch(name):
            raise CuratedError(f"{VOCAB}: measure {name!r} must be lower_snake_case")
        if not isinstance(m, dict) or not all(m.get(k) for k in ("publisher", "label", "wording", "responses")):
            raise CuratedError(f"{VOCAB}: measure {name!r} needs a publisher, label, wording and responses")
        units = m.get("units") or []
        if not units or set(units) - set(UNITS):
            raise CuratedError(f"{VOCAB}: measure {name!r} needs units from {UNITS}")
        bad = [r for r in m["responses"] if not SLUG.fullmatch(str(r))]
        if bad:
            raise CuratedError(f"{VOCAB}: measure {name!r} has responses that are not lower_snake_case: {bad}")
    return {"measures": measures}


def group_slug(age_lo: str, age_hi: str) -> str:
    """The `group` a row's ages imply: `all` (no ages), `age18-34`, or `age65plus` (open band)."""
    if not age_lo:
        return "all"
    return f"age{age_lo}-{age_hi}" if age_hi else f"age{age_lo}plus"


def read_rows(body: bytes) -> list[dict]:
    """Parse the CSV (UTF-8, header row) without validating it."""
    return _curated.read_rows(body, COLUMNS, FILE)


def _day(row: dict, col: str) -> date:
    try:
        return date.fromisoformat(row[col])
    except ValueError:
        raise CuratedError(f"{row['id']}: {col} {row[col]!r} is not an ISO date") from None


def _number(row: dict, col: str) -> Decimal:
    try:
        v = Decimal(row[col])
    except InvalidOperation:
        raise CuratedError(f"{row['id']}: {col} {row[col]!r} is not a number") from None
    if not v.is_finite() or not math.isfinite(float(v)):
        raise CuratedError(f"{row['id']}: {col} must be finite")
    return v


def _age(row: dict, col: str) -> int | None:
    if not row[col]:
        return None
    if not row[col].isdigit() or not 0 < int(row[col]) < 120:
        raise CuratedError(f"{row['id']}: {col} {row[col]!r} is not an age")
    return int(row[col])


def validate(body: bytes, vocab: dict | None = None) -> list[dict]:
    """Every rule of the plan; returns the rows. Raises CuratedError on the first broken rule."""
    measures = (load_vocab() if vocab is None else check_vocab(vocab))["measures"]
    rows = read_rows(body)
    seen: dict[str, dict] = {}
    superseded: set[str] = set()
    for r in rows:
        rid = r["id"]
        for col in REQUIRED:
            if not r[col].strip():
                raise CuratedError(f"{rid or '(no id)'}: {col} is empty")
        if r != {k: v.strip() for k, v in r.items()}:
            raise CuratedError(f"{rid}: a field has leading or trailing spaces")
        if rid in seen:
            raise CuratedError(f"{rid}: id is not unique")
        if r["measure"] not in measures:
            raise CuratedError(f"{rid}: measure {r['measure']!r} is not in {VOCAB}")
        m = measures[r["measure"]]
        if r["response"] not in m["responses"]:
            raise CuratedError(f"{rid}: response {r['response']!r}; {r['measure']} has {', '.join(m['responses'])}")
        lo, hi = _age(r, "age_lo"), _age(r, "age_hi")
        if hi is not None and (lo is None or hi < lo):
            raise CuratedError(f"{rid}: age_hi needs an age_lo at or below it")
        if r["group"] != group_slug(r["age_lo"], r["age_hi"]):
            raise CuratedError(f"{rid}: group must be {group_slug(r['age_lo'], r['age_hi'])!r} for these ages")
        start, end, published, recorded = (_day(r, c) for c in ("period_start", "period_end", "published_on",
                                                                  "recorded_on"))  # fmt: skip
        if start > end:
            raise CuratedError(f"{rid}: period_start is after period_end")
        if end > published:
            raise CuratedError(f"{rid}: period_end is after published_on")
        if published > recorded:
            raise CuratedError(f"{rid}: published_on is after recorded_on")
        base = f"{r['measure']}-{r['response']}-{r['group']}-{r['period_end']}"
        if rid != base and not (rid.startswith(base + "-") and SUFFIX.fullmatch(rid.removeprefix(base + "-"))):
            raise CuratedError(f"{rid}: id must be <measure>-<response>-<group>-<period_end>[-n] ({base})")
        if r["unit"] not in m["units"]:
            raise CuratedError(f"{rid}: unit {r['unit']!r}; {r['measure']} is stated in {', '.join(m['units'])}")
        value = _number(r, "value")
        if m.get("share") and not 0 <= value <= 100:
            raise CuratedError(f"{rid}: a share of respondents must be within 0–100")
        if r["std_error"] and _number(r, "std_error") < 0:
            raise CuratedError(f"{rid}: std_error must be ≥ 0")
        if r["n"] and (not r["n"].isdigit() or int(r["n"]) <= 0):
            raise CuratedError(f"{rid}: n must be a positive whole number")
        if r["read_from"] not in READ_FROM:
            raise CuratedError(f"{rid}: read_from must be one of {', '.join(READ_FROM)}")
        if not r["source_url"].startswith("https://"):
            raise CuratedError(f"{rid}: source_url must be https")
        if r["supersedes"]:
            old = seen.get(r["supersedes"])
            if old is None:
                raise CuratedError(f"{rid}: supersedes {r['supersedes']!r}, which is not an earlier row")
            if _day(old, "recorded_on") > recorded:
                raise CuratedError(f"{rid}: supersedes a row recorded after it")
            if r["supersedes"] in superseded:
                raise CuratedError(f"{rid}: {r['supersedes']} is already superseded; supersede the newest correction")
            superseded.add(r["supersedes"])
        seen[rid] = r
    return rows


def check_append_only(old: bytes, new: bytes) -> None:
    """No row of `old` may be removed or changed in `new` (rows are only appended)."""
    _curated.check_append_only(old, new, COLUMNS, FILE)


def main(argv: list[str]) -> int:
    """`--base <rev> [--head <rev>]`: the append-only check of the pre-push hook and CI."""
    return _curated.append_only_main(
        argv, module=__spec__.name, label="curated study figures", repo_path=REPO_PATH, columns=COLUMNS
    )


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
