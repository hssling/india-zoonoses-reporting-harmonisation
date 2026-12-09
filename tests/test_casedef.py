"""Phase 4: A3 case-definition element coding (analysis plan section 5 A3, R44, R53, R57; manual 7.1)."""
import json
import math
import subprocess
import sys

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh.casedef import (ELEMENT_COLUMNS, dimension_rating, element_table, page_documents, score_element,
                         tfidf_cosine_table, tfidf_vectors, tokenize)


def test_score_element_table_7_1():
    assert score_element("none", "none") is None
    assert score_element("fever", "none") == 0 and score_element("none", "fever") == 0
    assert score_element("fever+neurological", "fever+neurological") == 1
    assert score_element("fever+neurological", "fever") == 0.5
    assert score_element("fever", "neurological") == 0


def test_dimension_rating():
    assert dimension_rating([1, 1]) == "aligned"
    assert dimension_rating([1, 0.5]) == "partly_aligned"
    assert dimension_rating([0, 0]) == "not_aligned"
    assert dimension_rating([None, None]) == "not_aligned"
    assert dimension_rating([None, 1]) == "aligned"


def _f(d, side, dim, el, val, src="s", page="1"):
    return {"disease_id": d, "side": side, "dimension": str(dim), "element": el, "value": val, "quote": "q",
            "source_id": src, "pdf_page": page, "extractor": "pass1", "adjudication": "agreed"}


FACTS = pd.DataFrame([
    _f("r", "human", 5, "tier", "confirmed+probable"), _f("r", "animal", 5, "tier", "confirmed"),   # 0.5
    _f("r", "human", 6, "clinical", "fever"), _f("r", "animal", 6, "clinical", "fever"),             # 1
    _f("r", "human", 6, "epi_link", "vector"),                                                       # animal none -> 0
    _f("r", "human", 7, "specimen", "blood"), _f("r", "animal", 7, "specimen", "element_not_supported"),  # 0
    # test: no rows either side -> excluded
])


def test_element_table():
    t = element_table(FACTS, ["r"])
    assert list(t.columns) == ELEMENT_COLUMNS and len(t) == 5
    s = {r.element: r.score for r in t.itertuples()}
    assert s["tier"] == 0.5 and s["clinical"] == 1 and s["epi_link"] == 0 and s["specimen"] == 0
    assert pd.isna(s["test"])
    row = t[t.element == "specimen"].iloc[0]
    assert row.animal_value == "none" and row.human_value == "blood"


def test_tokenize_and_tfidf_hand_example():
    assert tokenize("A b-cc, Dd9 x 12") == ["cc", "dd9", "12"]
    docs = {"d1": "aa bb aa", "d2": "bb cc", "d3": "aa dd"}
    # n=3; df aa=2 bb=2 cc=1 dd=1; idf(aa)=idf(bb)=ln(4/3)+1=1.2876821; idf(cc)=idf(dd)=ln(4/3)... ln(2)+1=1.6931472
    vocab, m = tfidf_vectors(docs)
    ia, ib = 1.0 + math.log(4 / 3), 1.0 + math.log(2)
    v1 = [2 * ia, ia, 0, 0]
    n1 = math.sqrt(sum(x * x for x in v1))
    got = dict(zip(vocab, m[0]))
    assert got["aa"] == pytest.approx(2 * ia / n1) and got["cc"] == 0
    assert all(abs((m ** 2).sum(axis=1) - 1) < 1e-12)
    # cosine d1,d2 = ia*ia / (sqrt(5)*ia * sqrt(ia^2+ib^2)) = 0.27073 (hand value)
    cos = float(m[0] @ m[1])
    assert cos == pytest.approx(ia / (math.sqrt(5) * math.sqrt(ia ** 2 + ib ** 2)))
    assert cos == pytest.approx(0.27073, abs=1e-4)


def _text(root, src, page, txt, ocr=False):
    d = root / src
    d.mkdir(parents=True, exist_ok=True)
    (d / (f"p{page:03d}.ocr.txt" if ocr else f"p{page:03d}.txt")).write_text(txt, encoding="utf-8")


def test_page_documents_dedupe_order_and_ocr(tmp_path):
    _text(tmp_path, "s1", 1, "Alpha beta gamma delta epsilon")
    _text(tmp_path, "s1", 2, "native page two wrong")
    _text(tmp_path, "s1", 2, "ocr page two the quoted words here", ocr=True)
    _text(tmp_path, "s1", 3, "only ocr page three", ocr=True)
    f = pd.DataFrame([
        _f("r", "human", 7, "test", "culture", "s1", "1"),
        _f("r", "human", 5, "tier", "confirmed", "s1", "2"),
        _f("r", "human", 6, "clinical", "fever", "s1", "1"),      # duplicate page, dimension 6
        _f("r", "human", 7, "specimen", "blood", "s1", "3"),
        _f("r", "human", 1, "idsp_p", "listed", "s1", "3"),       # dimension 1: not a case-definition fact
        _f("r", "animal", 5, "tier", "element_not_supported", "s1", "1"),  # no fact
    ])
    f.loc[1, "quote"] = "the quoted words here"   # matches only OCR on page 2
    f.loc[0, "quote"] = "alpha beta gamma delta epsilon"
    docs = page_documents(f, ["r"], tmp_path)
    h = docs[("r", "human")]
    assert h["n_pages"] == 3 and h["n_missing"] == 0
    # dimension 5 first (s1 p2 via OCR), then dimension 6 (s1 p1), then dimension 7 (p1 dup skipped, p3 via ocr)
    assert h["text"] == "ocr page two the quoted words here alpha beta gamma delta epsilon only ocr page three"
    assert docs[("r", "animal")]["n_pages"] == 0 and docs[("r", "animal")]["text"] == ""


def test_tfidf_cosine_table_not_computable():
    docs = {("a", "human"): {"text": "aa bb aa", "n_pages": 1, "n_missing": 0},
            ("a", "animal"): {"text": "bb cc", "n_pages": 1, "n_missing": 0},
            ("b", "human"): {"text": "aa dd", "n_pages": 2, "n_missing": 0},
            ("b", "animal"): {"text": "", "n_pages": 0, "n_missing": 0}}
    t = tfidf_cosine_table(docs, ["a", "b"])
    assert t.loc[t.disease_id == "b", "cosine"].iloc[0] == "not computable"
    # corpus = 3 non-empty docs (the empty one is excluded): same as the hand example above
    assert float(t.loc[t.disease_id == "a", "cosine"].iloc[0]) == pytest.approx(0.27073, abs=1e-4)


def test_script_end_to_end(tmp_path):
    adj = tmp_path / "data" / "extraction" / "full" / "adjudicated"
    adj.mkdir(parents=True)
    u = pd.DataFrame([{"disease_id": "r", "zoonotic_ref": "x", "on_priority": "yes", "on_idsp_p": "yes",
                       "on_idsp_l": "no", "on_animal_schedule": "yes", "schedule_group": "", "benchmark_flags": "none",
                       "endemicity": "endemic", "host_stratum": "both", "in_scope": "yes", "exclusion_reason": "",
                       "extractor": "pass1", "adjudication": "agreed"}])
    u.to_csv(adj / "universe.csv", index=False)
    FACTS.to_csv(adj / "facts.csv", index=False)
    rows = [{"disease_id": "r", "dimension": str(d), "rating": "aligned", "rationale": "x", "extractor": "pass1",
             "adjudication": "agreed"} for d in range(1, 11)]
    pd.DataFrame(rows).to_csv(adj / "ratings.csv", index=False)
    t = tmp_path / "data_local" / "text" / "s"
    t.mkdir(parents=True)
    (t / "p001.txt").write_text("fever and blood", encoding="utf-8")
    res = subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "15_casedef.py"), "--run", "full",
                          "--root", str(tmp_path)], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    out = tmp_path / "outputs" / "full"
    assert list(pd.read_csv(out / "a3_elements.csv").columns) == ELEMENT_COLUMNS
    assert len(pd.read_csv(out / "a3_ratings_d5_7.csv")) == 3
    s = json.loads((out / "a3_summary.json").read_text())
    assert s["label"] == "advanced (pre-specified)" and s["plan_section"].startswith("5 A3")
    # both sides quote page 1 of s -> identical documents -> cosine 1
    assert float(pd.read_csv(out / "a3_tfidf.csv", dtype=str).cosine.iloc[0]) == pytest.approx(1.0)
