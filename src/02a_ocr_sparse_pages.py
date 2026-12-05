"""OCR image-only pages of every archived PDF in data/source_register.csv.

Writes data_local/text/<source_id>/pNNN.ocr.txt for pages whose native text is sparse
(native pNNN.txt files are never touched) and prints a per-source count.

Run: python -I src/02a_ocr_sparse_pages.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.quotes import ocr_sparse_pages  # noqa: E402


# IHR Annex 2 (physical p. 47) is a flowchart image under a 300-character text header, so the
# default 50-character test misses it; a higher threshold for this source OCRs it too.
MIN_CHARS = {"who_ihr_2005_consolidated": 400}


def main() -> int:
    reg = pd.read_csv(REPO_ROOT / "data" / "source_register.csv", keep_default_na=False)
    text_dir = REPO_ROOT / "data_local" / "text"
    total = 0
    for _, r in reg.iterrows():
        lf = r["local_file"]
        if not lf or not lf.lower().endswith(".pdf"):
            continue
        pdf = REPO_ROOT / lf
        if not pdf.exists():
            print(f"{r['source_id']}: file missing, skipped")
            continue
        pages = ocr_sparse_pages(r["source_id"], pdf, text_dir,
                                 MIN_CHARS.get(r["source_id"], 50))
        total += len(pages)
        print(f"{r['source_id']}: {len(pages)} page(s) OCR'd" + (f" {pages[:12]}" if pages else ""))
    print(f"total OCR'd pages: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
