"""Optional reproducible transcription from USPS OIG 20-052-R20, Appendix B.

Get the unmodified PDF from the URL below. Run python3 extract.py file.pdf
to write a candidate CSV to stdout. Poppler pdftotext must be on PATH.
No downloader or third-party data is bundled with this script.
"""

import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

URL = "https://www.uspsoig.gov/sites/default/files/reports/2023-01/20-052-R20.pdf"
DIGEST = "95c670f2aac9fe9840402f7213709bb7b3db4e95e4e0af0a784b80c2124bda70"
ALIASES = {
    "Cincinnati, OH Network Distribution Center (NDC)": "Cincinnati, OH NDC",
    "Los Angeles, CA International Service Center (ISC) CA": "Los Angeles, CA ISC",
    "North Peninsula, CA Delivery Distribution Center (DDC)": "North Peninsula, CA DDC",
    "St. Paul, MN P&DC": "Saint Paul, MN P&DC",
    "North TX P&DC": "North Texas P&DC",
}
FIELDS = ["period", "site", "per_machine_hour", "per_labor_hour", "pdf_page"]
ROW = re.compile(r"(.+?)\s+(\d,\d{3})\s+([+-]?\d+)%\s+(\d{3})\s+([+-]?\d+)%")


def extract(path):
    path = Path(path).resolve()
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("File hash changed. Review the new source before using it.")
    pages = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "15", "-l", "19", str(path), "-"],
        encoding="utf-8",
    ).split("\f")
    for n, expected in enumerate([15, 19, 16, 19, 1], start=15):
        rows = []
        for line in pages[n - 15].splitlines():
            m = ROW.fullmatch(" ".join(line.split()))
            if not m or m[1] == "National Average":
                continue
            site = ALIASES.get(m[1], m[1])
            machine = int(m[2].replace(",", ""))
            labor = int(m[4])
            # Secondary check against the percentages printed next to the rates.
            for x, t, pct in [(machine, 4500, int(m[3])), (labor, 385, int(m[5]))]:
                if abs(100 * (x / t - 1) - pct) > 0.65:
                    raise ValueError((site, x, pct))
            rows.append(("FY19" if n < 17 else "FY20-H1", site, machine, labor, n))
        if len(rows) != expected:
            raise ValueError((n, len(rows), expected))
        yield from rows


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(FIELDS)
    w.writerows(extract(sys.argv[1]))
