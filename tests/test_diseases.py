import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh.diseases import UnmappedDisease, canonical, canonicalise_column

SYN_PATH = REPO_ROOT / "data" / "disease_synonyms.csv"


@pytest.fixture(scope="module")
def syn():
    return pd.read_csv(SYN_PATH, dtype=str, keep_default_na=False)


def test_canonical_variants(syn):
    assert canonical("JE", syn) == "japanese_encephalitis"
    assert canonical("  Japanese  Encephalitis ", syn) == "japanese_encephalitis"
    assert canonical(
        "Highly pathogenic avian influenza and low pathogenic avian influenza in poultry", syn
    ) == "avian_influenza"


def test_unmapped_raises(syn):
    with pytest.raises(UnmappedDisease):
        canonical("Unknown fever", syn)


def test_canonicalise_column_reports_unmapped(syn):
    df = pd.DataFrame({"disease": ["JE", "Unknown fever", "Rabies"]})
    out, unmapped = canonicalise_column(df, "disease", syn)
    assert unmapped == ["Unknown fever"]
    assert out.loc[0, "disease_id"] == "japanese_encephalitis"
    assert out.loc[2, "disease_id"] == "rabies"


def test_synonym_table_is_unambiguous_and_sourced(syn):
    """No normalised variant may point to two disease_ids; every row names a registered source."""
    from zrh.diseases import normalise
    assert list(syn.columns) == ["disease_id", "name_variant", "source_id"]
    ids_per_variant = syn.assign(key=syn["name_variant"].map(normalise)).groupby("key")["disease_id"].nunique()
    assert ids_per_variant.max() == 1, ids_per_variant[ids_per_variant > 1].index.tolist()
    reg = pd.read_csv(REPO_ROOT / "data" / "source_register.csv", dtype=str, keep_default_na=False)
    assert set(syn["source_id"]) <= set(reg["source_id"])
    assert (syn["disease_id"].str.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)*")).all()
