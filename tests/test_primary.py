"""Primary analyses P1-P3 on the tiny fixture (tests/fixtures/primary)."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh.primary import (apply_g2, check_g1, coverage, crosswalk, flow_counts, g2_table, heatmap)

FIX = Path(__file__).parent / "fixtures" / "primary"


def _read(name):
    return pd.read_csv(FIX / name, dtype=str, keep_default_na=False)


@pytest.fixture
def universe():
    return _read("universe.csv")


@pytest.fixture
def ratings():
    return _read("ratings.csv")


def test_flow_counts(universe):
    assert flow_counts(universe) == {
        "candidates_by_list": {"on_priority": 2, "on_idsp_p": 3, "on_idsp_l": 1, "on_animal_schedule": 4,
                               "benchmark_only": 2},
        "candidates_other_route": 0,
        "n_candidates": 7,
        "excluded": {"not_zoonotic": 1, "syndrome_or_slot": 0, "benchmark_only_exotic": 1},
        "n_in_scope": 5,
    }


def test_flow_refuses_not_classified(universe):
    u = universe.copy()
    u.loc[u["disease_id"] == "anthrax", "in_scope"] = ""
    with pytest.raises(ValueError, match=r"not_classified.*anthrax.*in_scope"):
        flow_counts(u)
    u.loc[u["disease_id"] == "anthrax", "in_scope"] = "not_classified"
    with pytest.raises(ValueError, match="not_classified"):
        flow_counts(u)


def test_flow_refuses_bad_exclusion_reason(universe):
    u = universe.copy()
    u.loc[u["disease_id"] == "bluetongue", "exclusion_reason"] = ""
    with pytest.raises(ValueError, match="bluetongue.*exclusion_reason"):
        flow_counts(u)
    u.loc[u["disease_id"] == "bluetongue", "exclusion_reason"] = "other"
    with pytest.raises(ValueError, match="bluetongue.*exclusion_reason"):
        flow_counts(u)


def test_crosswalk(universe):
    x = crosswalk(universe)
    assert len(x) == 7 and list(x.columns) == [
        "disease_id", "on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule", "benchmark_flags",
        "in_scope", "exclusion_reason"]


def test_coverage_categories_and_denominator(universe):
    c = coverage(universe)["all"]
    assert c["n_in_scope"] == 5
    assert c["both"] == {"n": 2, "share": 0.4}
    assert c["human_only"] == {"n": 1, "share": 0.2}
    assert c["animal_only"] == {"n": 1, "share": 0.2}
    assert c["neither"] == {"n": 1, "share": 0.2}


def test_coverage_priority_subset(universe):
    p = coverage(universe)["priority"]
    assert p["n_in_scope"] == 2
    assert p["both"] == {"n": 2, "share": 1.0}
    assert p["human_only"] == {"n": 0, "share": 0.0}


def test_coverage_excludes_out_of_scope(universe):
    # bluetongue is on the schedule but out of scope: it must not count as animal-only
    assert coverage(universe)["all"]["animal_only"]["n"] == 1


def test_g1_check_passes_and_fails_closed(universe, ratings):
    check_g1(ratings, universe)  # q_fever carries not_applicable on 1-9
    bad = ratings.copy()
    bad.loc[(bad["disease_id"] == "q_fever") & (bad["dimension"] == "4"), "rating"] = "not_aligned"
    with pytest.raises(ValueError, match=r"q_fever.*dimension 4"):
        check_g1(bad, universe)


def test_g1_d10_exempt(universe, ratings):
    # q_fever D10 is not_aligned (R30) and must pass the G1 check
    assert ratings[(ratings["disease_id"] == "q_fever") & (ratings["dimension"] == "10")]["rating"].iloc[0] \
        == "not_aligned"
    check_g1(ratings, universe)


def test_apply_g2(universe, ratings):
    before = ratings.copy(deep=True)
    out = apply_g2(ratings, universe)
    pd.testing.assert_frame_equal(ratings, before)  # input unchanged
    st = out[out["disease_id"] == "scrub_typhus"].copy()
    st.index = st["dimension"].astype(int)
    assert all(st.loc[d, "rating"] == "not_applicable" for d in range(1, 9))
    assert st.loc[9, "rating"] == "partly_aligned"       # H_conf=partly
    assert st.loc[10, "rating"] == "not_applicable"      # H_conf=skipped
    assert st["g2_applied"].all()
    assert not out[out["disease_id"] != "scrub_typhus"]["g2_applied"].any()
    # every other disease keeps its rating
    other = out[out["disease_id"] != "scrub_typhus"]
    pd.testing.assert_series_equal(other["rating"], ratings.loc[other.index, "rating"])


def test_apply_g2_d9_d10_mapping(universe, ratings):
    for tok, d9, d10 in (("conforms", "aligned", "aligned"), ("partly", "partly_aligned", "partly_aligned"),
                         ("does_not", "not_aligned", "not_aligned"),
                         ("undetermined", "not_determinable", "not_determinable")):
        r = ratings.copy()
        for dim in ("9", "10"):
            m = (r["disease_id"] == "scrub_typhus") & (r["dimension"] == dim)
            r.loc[m, "rationale"] = f"H=x; A=y; rule=D{dim}; H_conf={tok}; A_conf=does_not"
        st = apply_g2(r, universe).query("disease_id == 'scrub_typhus'").set_index("dimension")["rating"]
        assert (st["9"], st["10"]) == (d9, d10)


def test_apply_g2_fails_closed_without_token(universe, ratings):
    r = ratings.copy()
    m = (r["disease_id"] == "scrub_typhus") & (r["dimension"] == "9")
    r.loc[m, "rationale"] = "H=x; A=y; rule=D9"
    with pytest.raises(ValueError, match=r"scrub_typhus.*dimension 9.*H_conf"):
        apply_g2(r, universe)
    r = ratings.copy()
    m = (r["disease_id"] == "scrub_typhus") & (r["dimension"] == "10")
    r.loc[m, "rationale"] = "H=x; A=y; rule=D10; H_conf=bogus"
    with pytest.raises(ValueError, match=r"scrub_typhus.*dimension 10"):
        apply_g2(r, universe)
    r = ratings.copy()  # skipped is not a D9 token
    m = (r["disease_id"] == "scrub_typhus") & (r["dimension"] == "9")
    r.loc[m, "rationale"] = "H=x; A=y; rule=D9; H_conf=skipped"
    with pytest.raises(ValueError, match=r"scrub_typhus.*dimension 9"):
        apply_g2(r, universe)


def test_apply_g2_not_for_animal_listed_wildlife(universe, ratings):
    u = universe.copy()
    u.loc[u["disease_id"] == "scrub_typhus", "on_animal_schedule"] = "yes"
    assert not apply_g2(ratings, u)["g2_applied"].any()


def test_heatmap_keeps_not_determinable_separate(universe, ratings):
    mat, counts = heatmap(apply_g2(ratings, universe))
    assert list(mat.columns) == list(range(1, 11)) and len(mat) == 5
    assert mat.loc["brucellosis", 3] == "not_determinable"
    assert counts.loc[3, "not_determinable"] == 1
    for col in ("aligned", "partly_aligned", "not_aligned", "not_determinable", "not_applicable"):
        assert col in counts.columns
    assert counts.loc[9, "partly_aligned"] >= 1
    assert (counts.sum(axis=1) == 5).all()  # every disease counted once per dimension


def test_heatmap_refuses_incomplete(ratings):
    with pytest.raises(ValueError, match="rabies"):
        heatmap(ratings[~((ratings["disease_id"] == "rabies") & (ratings["dimension"] == "10"))])


def test_runner_refuses_unclassified_universe_and_writes_nothing(tmp_path):
    root = tmp_path / "repo"
    adj = root / "data" / "extraction" / "pilot" / "adjudicated"
    adj.mkdir(parents=True)
    u = _read("universe.csv")
    u["in_scope"] = ""
    u.to_csv(adj / "universe.csv", index=False)
    shutil.copy(FIX / "ratings.csv", adj / "ratings.csv")
    res = subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "10_primary.py"), "--run", "pilot",
                          "--root", str(root)], capture_output=True, text=True)
    assert res.returncode != 0 and "not_classified" in res.stderr + res.stdout
    assert not (root / "outputs").exists()


def test_runner_writes_outputs_on_fixture(tmp_path):
    root = tmp_path / "repo"
    adj = root / "data" / "extraction" / "full" / "adjudicated"
    adj.mkdir(parents=True)
    shutil.copy(FIX / "universe.csv", adj / "universe.csv")
    shutil.copy(FIX / "ratings.csv", adj / "ratings.csv")
    res = subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "10_primary.py"), "--run", "full",
                          "--root", str(root)], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    out = root / "outputs" / "full"
    assert sorted(p.name for p in out.iterdir()) == ["p1_crosswalk.csv", "p1_flow.json", "p2_coverage.json",
                                                      "p3_counts.csv", "p3_g2_diseases.csv", "p3_heatmap.csv"]
    assert json.loads((out / "p1_flow.json").read_text())["n_in_scope"] == 5
    assert json.loads((out / "p2_coverage.json").read_text())["priority"]["n_in_scope"] == 2
    assert not (root / "outputs" / "p1_flow.json").exists()


def _root(tmp_path, ratings):
    adj = tmp_path / "repo" / "data" / "extraction" / "full" / "adjudicated"
    adj.mkdir(parents=True)
    shutil.copy(FIX / "universe.csv", adj / "universe.csv")
    ratings.to_csv(adj / "ratings.csv", index=False)
    return tmp_path / "repo"


def _run(root):
    return subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "10_primary.py"), "--run", "full",
                           "--root", str(root)], capture_output=True, text=True)


def test_runner_drops_out_of_scope_ratings_and_counts(tmp_path, ratings):
    extra = pd.DataFrame([["bluetongue", str(d), "aligned", "H=x; A=y; rule=D1", "adjudicated", "agreed"]
                          for d in range(1, 11)], columns=ratings.columns)
    root = _root(tmp_path, pd.concat([ratings, extra], ignore_index=True))
    res = _run(root)
    assert res.returncode == 0, res.stderr
    out = root / "outputs" / "full"
    assert json.loads((out / "p1_flow.json").read_text())["n_ratings_dropped_out_of_scope"] == 10
    assert "bluetongue" not in (out / "p3_heatmap.csv").read_text()


def test_runner_fails_for_in_scope_disease_without_ratings(tmp_path, ratings):
    root = _root(tmp_path, ratings[ratings["disease_id"] != "anthrax"])
    res = _run(root)
    assert res.returncode != 0 and "anthrax" in res.stderr
    assert not (root / "outputs").exists()


# ---------------------------------------------------------------- fix round 1

def _set(df, disease, col, val, dim=None):
    m = df["disease_id"] == disease
    if dim is not None:
        m &= df["dimension"] == str(dim)
    df.loc[m, col] = val
    return df


@pytest.mark.parametrize("val", ["", "not_classified", "wildlife_vector", " wildlife_vector_only"])
def test_c1_host_stratum_refused_everywhere(universe, ratings, val):
    u = _set(universe.copy(), "scrub_typhus", "host_stratum", val)
    for fn in (lambda: flow_counts(u), lambda: coverage(u), lambda: crosswalk(u), lambda: apply_g2(ratings, u)):
        with pytest.raises(ValueError, match=r"scrub_typhus.*host_stratum"):
            fn()


def test_c1_host_stratum_out_of_scope_row_not_checked(universe):
    u = _set(universe.copy(), "bluetongue", "host_stratum", "")
    flow_counts(u)


def test_c1_apply_g2_refuses_bad_animal_list(universe, ratings):
    u = _set(universe.copy(), "scrub_typhus", "on_animal_schedule", "")
    with pytest.raises(ValueError, match="scrub_typhus"):
        apply_g2(ratings, u)


def _runner_root(tmp_path, universe, ratings, run):
    root = tmp_path / "repo"
    adj = root / "data" / "extraction" / run / "adjudicated"
    adj.mkdir(parents=True)
    universe.to_csv(adj / "universe.csv", index=False)
    ratings.to_csv(adj / "ratings.csv", index=False)
    return root


def _run_as(root, run):
    return subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "10_primary.py"), "--run", run,
                           "--root", str(root)], capture_output=True, text=True)


@pytest.mark.parametrize("run,val", [("pilot", "not_classified"), ("pilot", ""), ("full", "wildlife_vector")])
def test_c1_runner_writes_nothing(tmp_path, ratings, universe, run, val):
    # the pilot keeps the pre-registered stop (plan section 7); the full run still refuses an invalid stratum
    root = _runner_root(tmp_path, _set(universe.copy(), "scrub_typhus", "host_stratum", val), ratings, run)
    res = _run_as(root, run)
    assert res.returncode != 0 and "scrub_typhus" in res.stderr and "host_stratum" in res.stderr
    assert not (root / "outputs").exists()


# ---------------------------------------------------------------- DEV-16: host_stratum not_classified (full run)

@pytest.mark.parametrize("val", ["", "not_classified"])
def test_dev16_exempt_accepts_unclassified_host(universe, ratings, val):
    u = _set(universe.copy(), "q_fever", "host_stratum", val)  # in scope, not on the animal Schedule
    for fn in (lambda: flow_counts(u, host_unclassified="exempt"), lambda: coverage(u, host_unclassified="exempt"),
               lambda: crosswalk(u, host_unclassified="exempt")):
        fn()
    out = apply_g2(ratings, u, host_unclassified="exempt").query("disease_id == 'q_fever'").copy()
    out.index = out["dimension"].astype(int)
    assert out["g2_applied"].all()
    assert all(out.loc[d, "rating"] == "not_applicable" for d in range(1, 9))


def test_dev16_exempt_rows_named_in_g2_table(universe, ratings):
    u = _set(universe.copy(), "q_fever", "host_stratum", "")
    t = g2_table(apply_g2(ratings, u, host_unclassified="exempt")).set_index("disease_id")
    assert t.loc["q_fever", "g2_applied"] and "DEV-16" in t.loc["q_fever", "reason"]
    assert "DEV-16" not in t.loc["scrub_typhus", "reason"] and "wildlife_vector_only" in t.loc["scrub_typhus", "reason"]


def test_dev16_exempt_not_for_animal_listed(universe, ratings):
    u = _set(universe.copy(), "rabies", "host_stratum", "")  # on the animal Schedule: rated normally
    out = apply_g2(ratings, u, host_unclassified="exempt")
    assert not out[out["disease_id"] == "rabies"]["g2_applied"].any()


def test_dev16_exempt_still_refuses_invalid_value(universe, ratings):
    u = _set(universe.copy(), "q_fever", "host_stratum", "wildlife_vector")
    with pytest.raises(ValueError, match=r"q_fever.*host_stratum"):
        apply_g2(ratings, u, host_unclassified="exempt")
    with pytest.raises(ValueError, match=r"q_fever.*host_stratum"):
        flow_counts(u, host_unclassified="exempt")


def test_dev16_bad_mode_refused(universe):
    with pytest.raises(ValueError, match="host_unclassified"):
        flow_counts(universe, host_unclassified="guess")


def test_dev16_full_runner_exempts_and_writes(tmp_path, ratings, universe):
    root = _runner_root(tmp_path, _set(universe.copy(), "q_fever", "host_stratum", ""), ratings, "full")
    res = _run_as(root, "full")
    assert res.returncode == 0, res.stderr
    g = pd.read_csv(root / "outputs" / "full" / "p3_g2_diseases.csv", dtype=str, keep_default_na=False)
    assert sorted(g[g["g2_applied"] == "True"]["disease_id"]) == ["q_fever", "scrub_typhus"]


@pytest.mark.parametrize("disease,val", [("rabies", ""), ("q_fever", "nonee"), ("q_fever", ""),
                                         ("rabies", "ihr;woah"), ("bluetongue", "not_classified")])
def test_i1_benchmark_flags_checked_on_every_row(universe, disease, val):
    u = _set(universe.copy(), disease, "benchmark_flags", val)
    for fn in (flow_counts, crosswalk, coverage):
        with pytest.raises(ValueError, match=rf"{disease}.*benchmark_flags"):
            fn(u)


def test_minor1_empty_priority_subset_gives_null_shares(universe):
    u = universe.copy()
    u["on_priority"] = "no"
    p = coverage(u)["priority"]
    assert p["n_in_scope"] == 0
    assert all(p[k] == {"n": 0, "share": None} for k in ("both", "human_only", "animal_only", "neither"))
    json.dumps(p)


def test_minor2_g1_missing_cell_is_violation(universe, ratings):
    r = ratings[~((ratings["disease_id"] == "q_fever") & (ratings["dimension"] == "3"))]
    with pytest.raises(ValueError, match=r"q_fever.*dimension 3.*no rating row"):
        check_g1(r, universe)


def test_minor3_g2_disease_without_rows_raises(universe, ratings):
    with pytest.raises(ValueError, match="scrub_typhus.*no ratings rows"):
        apply_g2(ratings[ratings["disease_id"] != "scrub_typhus"], universe)


def test_minor4_named_errors(universe, ratings):
    with pytest.raises(ValueError, match="universe.*missing.*exclusion_reason"):
        flow_counts(universe.drop(columns=["exclusion_reason"]))
    with pytest.raises(ValueError, match="ratings.*missing.*rationale"):
        apply_g2(ratings.drop(columns=["rationale"]), universe)
    bad = ratings.copy()
    bad.loc[bad.index[0], "dimension"] = "x"
    with pytest.raises(ValueError, match=r"scrub_typhus.*dimension 'x'"):
        heatmap(bad)
    dup = pd.concat([ratings, ratings[(ratings["disease_id"] == "rabies") & (ratings["dimension"] == "2")]])
    with pytest.raises(ValueError, match=r"duplicate.*rabies.*2"):
        heatmap(dup)


def test_minor4_runner_missing_column_named_no_traceback(tmp_path, ratings, universe):
    root = tmp_path / "repo"
    adj = root / "data" / "extraction" / "full" / "adjudicated"
    adj.mkdir(parents=True)
    universe.drop(columns=["host_stratum"]).to_csv(adj / "universe.csv", index=False)
    ratings.to_csv(adj / "ratings.csv", index=False)
    res = subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "10_primary.py"), "--run", "full",
                          "--root", str(root)], capture_output=True, text=True)
    assert res.returncode != 0 and "host_stratum" in res.stderr and "Traceback" not in res.stderr
    assert not (root / "outputs").exists()


def test_minor5_other_route_reconciles(universe):
    extra = pd.DataFrame([{**{c: "" for c in universe.columns}, "disease_id": "tot_only", "on_priority": "no",
                           "on_idsp_p": "no", "on_idsp_l": "no", "on_animal_schedule": "no",
                           "benchmark_flags": "none", "endemicity": "endemic", "host_stratum": "domestic",
                           "in_scope": "yes", "extractor": "adjudicated"}])
    u = pd.concat([universe, extra], ignore_index=True)
    f = flow_counts(u)
    assert f["candidates_other_route"] == 1
    listed = ((u[["on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule"]] == "yes").any(axis=1))
    bench = (~listed) & (u["benchmark_flags"] != "none")
    assert listed.sum() + bench.sum() + f["candidates_other_route"] == f["n_candidates"] == 8


def test_minor6_g2_table(universe, ratings):
    t = g2_table(apply_g2(ratings, universe))
    assert list(t.columns) == ["disease_id", "g2_applied", "reason"]
    assert t.set_index("disease_id")["g2_applied"].to_dict() == {
        "anthrax": False, "brucellosis": False, "q_fever": False, "rabies": False, "scrub_typhus": True}
    assert "wildlife_vector_only" in t.set_index("disease_id").loc["scrub_typhus", "reason"]


def test_minor6_runner_writes_g2_diseases(tmp_path):
    root = tmp_path / "repo"
    adj = root / "data" / "extraction" / "full" / "adjudicated"
    adj.mkdir(parents=True)
    shutil.copy(FIX / "universe.csv", adj / "universe.csv")
    shutil.copy(FIX / "ratings.csv", adj / "ratings.csv")
    res = subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "10_primary.py"), "--run", "full",
                          "--root", str(root)], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    g = pd.read_csv(root / "outputs" / "full" / "p3_g2_diseases.csv", dtype=str, keep_default_na=False)
    assert g[g["g2_applied"] == "True"]["disease_id"].tolist() == ["scrub_typhus"]


# ---------------------------------------------------------------- fix round 2

def test_n1_out_of_scope_exotic_row_is_not_g1_checked(universe, ratings):
    from importlib import util
    spec = util.spec_from_file_location("prim10", REPO_ROOT / "src" / "10_primary.py")
    mod = util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for r in (ratings,
              pd.concat([ratings, pd.DataFrame([["nipah_exotic", str(d), "aligned", "H=x; A=y; rule=D1",
                                                 "adjudicated", "agreed"] for d in range(1, 10)],
                                               columns=ratings.columns)], ignore_index=True)):
        res = mod.compute(universe, r)
        assert len(res["heatmap"]) == 5
    check_g1(ratings, universe)  # standalone: out-of-scope rows without ratings are not violations


def test_n1_in_scope_benchmark_only_missing_cell_still_stops(universe, ratings):
    r = ratings[~((ratings["disease_id"] == "q_fever") & (ratings["dimension"] == "3"))]
    with pytest.raises(ValueError, match=r"q_fever.*dimension 3.*no rating row"):
        check_g1(r, universe)


def test_n2_ratings_without_disease_id_named_no_traceback(tmp_path, ratings, universe):
    root = tmp_path / "repo"
    adj = root / "data" / "extraction" / "full" / "adjudicated"
    adj.mkdir(parents=True)
    universe.to_csv(adj / "universe.csv", index=False)
    ratings.drop(columns=["disease_id"]).to_csv(adj / "ratings.csv", index=False)
    res = subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "10_primary.py"), "--run", "full",
                          "--root", str(root)], capture_output=True, text=True)
    assert res.returncode != 0 and "disease_id" in res.stderr and "Traceback" not in res.stderr
    assert not (root / "outputs").exists()


def test_extractor_column_required(universe):
    with pytest.raises(ValueError, match="missing.*extractor"):
        flow_counts(universe.drop(columns=["extractor"]))


def test_g1_check_alone_refuses_an_unknown_in_scope_value(universe, ratings):
    """Task 3 N3: check_g1 does not rely on a caller having validated in_scope; anything but yes/no raises."""
    for bad in ("", "not_classified", "maybe", "Yes"):
        u = universe.copy()
        u.loc[u["disease_id"] == "anthrax", "in_scope"] = bad
        with pytest.raises(ValueError, match=r"anthrax.*in_scope"):
            check_g1(ratings, u)


# ---------------------------------------------------------------- plan section 7: blank endemicity stops the run

@pytest.mark.parametrize("mode", ["stop", "exempt"])
@pytest.mark.parametrize("val", ["", "not_classified", "endemic "])
def test_in_scope_endemicity_must_be_classified(universe, val, mode):
    u = _set(universe.copy(), "q_fever", "endemicity", val)
    with pytest.raises(ValueError, match=r"q_fever.*endemicity"):
        flow_counts(u, host_unclassified=mode)


def test_out_of_scope_endemicity_not_checked(universe):
    flow_counts(_set(universe.copy(), "bluetongue", "endemicity", ""))
