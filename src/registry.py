"""Only the registered IDs and renderer flags measured in a clean Java 1.21.1 client."""

from csv import DictReader
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "items-1.21.1.tsv"


def meta():
    with DATA.open(encoding="utf8") as f:
        rows = list(DictReader(f, delimiter="\t"))
    ids = {r["id"].removeprefix("minecraft:"): r for r in rows if r["empty"] == "false"}
    if (
        len(rows) != 1333
        or len(ids) != 1332
        or "air" in ids
        or any(r["missingModel"] != "false" for r in ids.values())
    ):
        raise ValueError("Missing or invalid 1.21.1 renderer measurements")
    return ids
