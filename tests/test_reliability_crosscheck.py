"""Cross-check of zrh.reliability.krippendorff_alpha against a reference.

The reference values in fixtures/alpha_reference.json were produced once by the
PyPI `krippendorff` package (see fixtures/make_alpha_reference.py). This test
only reads the JSON, so it needs no extra package. The R `irr::kripp.alpha`
confirmation is pending: the R library drive was not attached when written.
"""
import json
from pathlib import Path

import pytest

from zrh.reliability import krippendorff_alpha

REF = json.loads((Path(__file__).parent / "fixtures" / "alpha_reference.json").read_text("utf-8"))


def test_matches_reference_implementation():
    assert len(REF["units"]) == 200
    nominal = krippendorff_alpha(REF["units"], level="nominal")
    ordinal = krippendorff_alpha(REF["units"], level="ordinal", order=REF["order"])
    assert nominal == pytest.approx(REF["nominal"], abs=1e-9)
    assert ordinal == pytest.approx(REF["ordinal"], abs=1e-9)
