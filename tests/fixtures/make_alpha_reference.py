"""Generate tests/fixtures/alpha_reference.json with the PyPI `krippendorff` package.

Run ONCE with a throwaway venv that has `krippendorff` installed (it is not a
project dependency):
    python -m venv C:/Users/hssli/AppData/Local/Temp/kvenv
    C:/Users/hssli/AppData/Local/Temp/kvenv/Scripts/pip install krippendorff
    C:/Users/hssli/AppData/Local/Temp/kvenv/Scripts/python tests/fixtures/make_alpha_reference.py

Dataset: 200 units, 2-3 coders, 5 ordered categories (c0<...<c4), 10% of
individual codes missing, seed 20261206.
"""
import json
import random
from pathlib import Path

import krippendorff
import numpy as np

SEED = 20261206
CATS = [f"c{i}" for i in range(5)]


def make_units():
    rng = random.Random(SEED)
    units = []
    for _ in range(200):
        n_coders = rng.choice([2, 3])
        base = rng.randrange(5)
        row = []
        for _ in range(n_coders):
            # correlated with a per-unit base value so alpha is not near zero
            v = base if rng.random() < 0.6 else rng.randrange(5)
            row.append(None if rng.random() < 0.10 else CATS[v])
        units.append(row)
    return units


def main():
    units = make_units()
    data = np.full((3, len(units)), np.nan)
    for j, row in enumerate(units):
        for i, v in enumerate(row):
            if v is not None:
                data[i, j] = CATS.index(v)
    domain = list(range(5))
    out = {
        "units": units,
        "order": CATS,
        "nominal": krippendorff.alpha(
            reliability_data=data, level_of_measurement="nominal", value_domain=domain
        ),
        "ordinal": krippendorff.alpha(
            reliability_data=data, level_of_measurement="ordinal", value_domain=domain
        ),
        "reference": f"PyPI krippendorff {krippendorff.__version__}"
        if hasattr(krippendorff, "__version__")
        else "PyPI krippendorff",
    }
    path = Path(__file__).with_name("alpha_reference.json")
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(out["nominal"], out["ordinal"])


if __name__ == "__main__":
    main()
