"""Curated study figures: validation, append-only rule, stage and mart 140 (synthetic rows), plus a check that the
real committed file validates (it is our own dataset, not a recorded third-party response)."""

from __future__ import annotations

import csv
import io
from datetime import UTC, date, datetime

import pytest
import yaml

from cachereg.build import build
from cachereg.core.paths import REPO_ROOT
from cachereg.core.store import RawFetch, list_fetches
from cachereg.core.warehouse import connect, query
from cachereg.sources import _curated
from cachereg.sources._curated import CuratedError
from cachereg.sources.curated_study_figures import dataset as ds
from cachereg.sources.curated_study_figures import fetch as cf
from cachereg.sources.curated_study_figures import stage as cs

VOCAB = {
    "measures": {
        "poll_q": {
            "publisher": "Example Polling",
            "label": "Likes synthetic things",
            "share": True,
            "wording": "Do you like synthetic things? Yes / No",
            "responses": ["yes", "no"],
            "units": ["percent"],
        },
        "study_est": {
            "publisher": "Example Lab",
            "label": "Synthetic estimate",
            "wording": "A coefficient.",
            "responses": ["q5"],
            "units": ["proportion"],
        },
    }
}


def row(**kw) -> dict:
    """A valid synthetic row; keyword arguments override fields (the id follows unless given)."""
    r = {
        "measure": "poll_q", "response": "yes", "group": "age18-34", "age_lo": "18", "age_hi": "34",
        "period_start": "2026-01-05", "period_end": "2026-01-06", "value": "42", "unit": "percent",
        "std_error": "", "n": "", "publication": "Synthetic memo", "published_on": "2026-01-10",
        "source_url": "https://example.test/memo.pdf", "location": "p. 1, chart 1", "read_from": "chart_label",
        "recorded_on": "2026-02-01", "supersedes": "", "notes": "",
    } | kw  # fmt: skip
    r.setdefault("id", f"{r['measure']}-{r['response']}-{r['group']}-{r['period_end']}")
    return {c: r[c] for c in ds.COLUMNS}


EST = dict(
    measure="study_est", response="q5", group="age50plus", age_lo="50", age_hi="", value="-0.179", unit="proportion",
    std_error="0.036", n="671", read_from="table", location="Table 1, Panel A",
)  # fmt: skip
ALL = dict(group="all", age_lo="", age_hi="", n="2200")


def to_csv(rows: list[dict], columns=ds.COLUMNS) -> bytes:
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=columns, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def check(rows: list[dict]) -> list[dict]:
    return ds.validate(to_csv(rows), VOCAB)


def test_a_valid_file_passes():
    assert [r["id"] for r in check([row(), row(**EST), row(**ALL)])] == [
        "poll_q-yes-age18-34-2026-01-06",
        "study_est-q5-age50plus-2026-01-06",
        "poll_q-yes-all-2026-01-06",
    ]


@pytest.mark.parametrize(
    ("override", "match"),
    [
        ({"location": ""}, "location is empty"),
        ({"value": " 42"}, "leading or trailing spaces"),
        ({"measure": "vibes", "id": "vibes-yes-age18-34-2026-01-06"}, "measure 'vibes' is not in"),
        ({"response": "maybe", "id": "poll_q-maybe-age18-34-2026-01-06"}, "response 'maybe'"),
        ({"group": "young", "id": "poll_q-yes-young-2026-01-06"}, "group must be 'age18-34'"),
        ({"age_hi": "17", "group": "age18-17", "id": "poll_q-yes-age18-17-2026-01-06"}, "age_hi needs an age_lo"),
        ({"age_lo": "eighteen"}, "is not an age"),
        ({"period_start": "2026-01-07"}, "period_start is after period_end"),
        ({"published_on": "2026-01-05"}, "period_end is after published_on"),
        ({"recorded_on": "2026-01-09"}, "published_on is after recorded_on"),
        ({"id": "poll_q-yes-2026-01-06"}, "id must be"),
        ({"unit": "proportion"}, "is stated in percent"),
        ({"value": "101"}, "within 0–100"),
        ({"value": "lots"}, "is not a number"),
        ({"std_error": "-1"}, "std_error must be"),
        ({"n": "2.5"}, "positive whole number"),
        ({"read_from": "vibes"}, "read_from must be"),
        ({"source_url": "http://example.test"}, "must be https"),
        ({"supersedes": "poll_q-no-all-2026-01-06"}, "not an earlier row"),
    ],
)
def test_each_rule_refuses_one_bad_row(override, match):
    with pytest.raises(CuratedError, match=match):
        check([row(**override)])


def test_an_estimate_may_be_negative_and_a_correction_takes_a_numbered_id():
    fix = row(id="poll_q-yes-age18-34-2026-01-06-2", value="43", supersedes="poll_q-yes-age18-34-2026-01-06")
    assert len(check([row(**EST), row(), fix])) == 3
    with pytest.raises(CuratedError, match="already superseded"):
        check([row(), fix, row(id="poll_q-yes-age18-34-2026-01-06-3", supersedes="poll_q-yes-age18-34-2026-01-06")])


def test_vocab_needs_wording_responses_and_known_units():
    with pytest.raises(CuratedError, match="wording"):
        ds.check_vocab({"measures": {"m": {"publisher": "P", "label": "L", "responses": ["a"], "units": ["percent"]}}})
    with pytest.raises(CuratedError, match="units from"):
        ds.check_vocab({"measures": {"m": VOCAB["measures"]["poll_q"] | {"units": ["usd"]}}})
    with pytest.raises(CuratedError, match="lower_snake_case"):
        ds.check_vocab({"measures": {"m": VOCAB["measures"]["poll_q"] | {"responses": ["Yes!"]}}})


def test_append_only_and_its_cli(monkeypatch, capsys):
    base, good, bad = to_csv([row()]), to_csv([row(), row(**EST)]), to_csv([row(value="43")])
    ds.check_append_only(base, good)
    with pytest.raises(CuratedError, match="edited"):
        ds.check_append_only(base, to_csv([row(notes="later")]))
    with pytest.raises(CuratedError, match="removed"):
        ds.check_append_only(good, base)
    files = {"base": base, "good": good, "bad": bad}
    monkeypatch.setattr(_curated, "_git_show", lambda rev, path: files.get(rev))
    assert ds.main(["--base", "0" * 40]) == 0
    assert ds.main(["--base", "first", "--head", "good"]) == 0
    assert "skipped" in capsys.readouterr().out
    assert ds.main(["--base", "base", "--head", "good"]) == 0
    assert ds.main(["--base", "base", "--head", "bad"]) == 1
    assert ds.main(["--base", "base", "--head", "gone"]) == 1


# --- fetch, stage, mart --------------------------------------------------------------


@pytest.fixture
def curated(data_env, tmp_path, monkeypatch):
    d = tmp_path / "curated"
    d.mkdir()
    (d / ds.VOCAB).write_text(yaml.safe_dump(VOCAB))
    monkeypatch.setattr(ds, "CURATED_DIR", d)

    def commit(rows: list[dict], at: datetime) -> None:
        (d / ds.FILE).write_bytes(to_csv(rows))
        raw = cf.fetch()
        if raw is not None:
            raw.fetched_at = at
            raw.write()

    return commit


AT1, AT2 = datetime(2026, 2, 2, tzinfo=UTC), datetime(2026, 3, 2, tzinfo=UTC)
FIX = dict(
    id="poll_q-yes-age18-34-2026-01-06-2", value="44", recorded_on="2026-03-01",
    supersedes="poll_q-yes-age18-34-2026-01-06",
)  # fmt: skip


def mart(as_of: date) -> dict[str, dict]:
    build(as_of, ["curated_study_figures"])
    con = connect()
    try:
        return {r["id"]: r for r in query(con, "SELECT * FROM study_figures").to_dicts()}
    finally:
        con.close()


def test_fetch_stores_once_and_never_an_invalid_file(curated):
    with pytest.raises(CuratedError):
        curated([row(value="101")], AT1)
    assert list_fetches("curated_study_figures") == []
    curated([row()], AT1)
    curated([row()], AT2)
    assert len(list_fetches("curated_study_figures")) == 1


def test_supersession_and_recorded_on_select_rows_as_of(curated):
    curated([row()], AT1)
    curated([row(), row(**EST | {"recorded_on": "2026-03-01"}), row(**FIX)], AT2)
    before = mart(date(2026, 2, 15))
    assert list(before) == ["poll_q-yes-age18-34-2026-01-06"]
    assert before["poll_q-yes-age18-34-2026-01-06"]["publisher"] == "Example Polling"
    after = mart(date(2026, 3, 5))
    assert sorted(after) == [FIX["id"], "study_est-q5-age50plus-2026-01-06"]
    assert after[FIX["id"]]["value"] == 44
    est = after["study_est-q5-age50plus-2026-01-06"]
    assert (est["value"], est["std_error"], est["age_hi"], est["n"]) == (-0.179, 0.036, None, 671)


def test_stage_refuses_a_planted_copy_that_edits_a_row(curated):
    curated([row()], AT1)
    raw = RawFetch("curated_study_figures", "1", fetched_at=AT2)
    raw.add(ds.FILE, to_csv([row(notes="edited later")]), "config/curated/study_figures.csv", None)
    raw.add(ds.VOCAB, yaml.safe_dump(VOCAB).encode(), "config/curated/study_measures.yaml", None)
    raw.write()
    with pytest.raises(ValueError, match="not append-only"):
        cs.stage()


def test_the_committed_dataset_validates():
    rows = ds.validate((REPO_ROOT / "config/curated/study_figures.csv").read_bytes())
    # every question recorded with all its responses sums to about 100 per group (a misread label shows here)
    measures = ds.load_vocab()["measures"]
    sums: dict[tuple, float] = {}
    for r in rows:
        m = measures[r["measure"]]
        if m.get("share") and len(m["responses"]) > 1:
            key = (r["measure"], r["group"], r["period_end"])
            sums[key] = sums.get(key, 0) + float(r["value"])
    assert sums
    assert all(98 <= s <= 102 for s in sums.values()), {k: s for k, s in sums.items() if not 98 <= s <= 102}
