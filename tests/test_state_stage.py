"""Phase 3 Task 4: State stage pass self-check (02b --stage state; zrh.passcheck.check_state_stage; ADD-10)."""
import shutil

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh.passcheck import check_state_stage
from zrh.sources import REGISTER_COLUMNS
from zrh.state_layer import STATES, TRACERS, search_log_ref

COLS = ["state", "disease_id", "status", "instrument", "instrument_date", "source_id", "pdf_page", "quote",
        "search_log_ref"]
QUOTE = "Human rabies is hereby declared a notifiable disease in the State of Kerala"


def _root(tmp_path):
    root = tmp_path / "repo"
    (root / "data").mkdir(parents=True)
    shutil.copy(REPO_ROOT / "data" / "disease_synonyms.csv", root / "data" / "disease_synonyms.csv")
    reg = []
    for sid, side, jur in (("state_kerala_01", "state", "Kerala"), ("idsp_x", "human", "India (national)")):
        r = {c: "" for c in REGISTER_COLUMNS}
        r.update(source_id=sid, side=side, jurisdiction=jur, fetch_method="script")
        reg.append(r)
    pd.DataFrame(reg, columns=REGISTER_COLUMNS).to_csv(root / "data" / "source_register.csv", index=False)
    for sid in ("state_kerala_01", "idsp_x"):
        t = root / "data_local" / "text" / sid
        t.mkdir(parents=True)
        (t / "p001.txt").write_text(f"G.O. No. 5. {QUOTE}, with immediate effect.", encoding="utf-8")
    out = root / "data" / "extraction" / "full" / "pass1" / "state"
    out.mkdir(parents=True)
    (out / "notes.md").write_text("none\n", encoding="utf-8")
    return root, out


def _rows():
    rows = [[s, d, "not_located", "", "", "", "", "", search_log_ref(s, d)] for s in STATES for d in TRACERS]
    rows[33] = ["Kerala", "rabies", "notified", "G.O. No. 5", "2024-01-01", "state_kerala_01", "1", QUOTE,
                search_log_ref("Kerala", "rabies")]
    assert rows[33][0] == "Kerala" and rows[33][1] == "rabies"
    return rows


def _write(out, rows):
    pd.DataFrame(rows, columns=COLS).to_csv(out / "state_matrix.csv", index=False)


def test_clean_pass(tmp_path):
    root, out = _root(tmp_path)
    _write(out, _rows())
    assert check_state_stage(out, root) == []


@pytest.mark.parametrize("mutate,msg", [
    (lambda r: r.pop(), "108"),
    (lambda r: r.__setitem__(34, ["Kerala", "rabies"] + r[34][2:]), "108"),
    (lambda r: r[33].__setitem__(8, "SL-kerala-brucellosis"), "search_log_ref"),
    (lambda r: r[33].__setitem__(5, "idsp_x"), "state source"),
    (lambda r: r[0].__setitem__(5, "state_kerala_01") or r[0].__setitem__(2, "notified")
     or r[0].__setitem__(3, "G.O.") or r[0].__setitem__(6, "1") or r[0].__setitem__(7, QUOTE), "Kerala"),
    (lambda r: r[33].__setitem__(7, "Human rabies is hereby declared notifiable in Goa today"), "quote"),
])
def test_problems_named(tmp_path, mutate, msg):
    root, out = _root(tmp_path)
    rows = _rows()
    mutate(rows)
    _write(out, rows)
    probs = check_state_stage(out, root)
    assert probs and any(msg in p for p in probs), probs


def test_other_files_and_missing_notes(tmp_path):
    root, out = _root(tmp_path)
    _write(out, _rows())
    (out / "facts.csv").write_text("x\n", encoding="utf-8")
    (out / "notes.md").unlink()
    probs = " ".join(check_state_stage(out, root))
    assert "facts.csv is present" in probs and "notes.md" in probs


def test_state_matrix_author_workbook_reads_statuses(tmp_path):
    """ADD-10 / Phase 3: the State blind workbook is read under the closed STATE_STATUS list."""
    import pandas as pd
    import pytest
    from zrh.workbook import read_blind_workbook
    good = pd.DataFrame({"state": ["Goa", "Bihar"], "disease_id": ["rabies", "rabies"], "cited": ["s p3", " p"],
                         "author_value": ["notified", "not_located"], "author_note": ["n", "n"],
                         "decision_entry": ["author_direct", "author_direct"]})
    p = tmp_path / "state_matrix_blind.xlsx"
    good.to_excel(p, sheet_name="blind_sample", index=False)
    assert list(read_blind_workbook(p, "state_matrix")["author_value"]) == ["notified", "not_located"]
    bad = good.assign(author_value=["notified", "absent"])
    q = tmp_path / "bad.xlsx"
    bad.to_excel(q, sheet_name="blind_sample", index=False)
    with pytest.raises(ValueError, match="absent"):
        read_blind_workbook(q, "state_matrix")
