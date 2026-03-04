import re
import sys
from pathlib import Path


def _clean_factor_name(cell: str) -> str:
    s = cell.strip()
    if s.startswith("**") and s.endswith("**") and len(s) >= 4:
        s = s[2:-2]
    return s


def main() -> int:
    p = Path("run_report.md")
    if not p.exists():
        raise FileNotFoundError("run_report.md not found")
    text = p.read_text(encoding="utf-8")

    if (
        "## Factor Regression Analysis (FF5 + MOM + QMJ)" not in text
        and "## 5. Factor Regression Analysis" not in text
    ):
        raise ValueError("Factor regression section missing")

    m = re.search(r"Data source mode:\s*\*\*([A-Z]+)\*\*", text)
    mode = m.group(1) if m else None
    if mode != "LIVE":
        raise ValueError(f"Expected LIVE data source mode, found: {mode!r}")

    lines = text.splitlines()
    headers = {
        "| Factor Name | Factor Beta (Coefficient) | t-statistic | Significance Level |",
        "| Factor | Beta | t-stat | Significance | Loading Visual |",
    }
    i = None
    for idx, line in enumerate(lines):
        if line.strip() in headers:
            i = idx
            break
    if i is None:
        raise ValueError("Factor table header missing")

    factors = []
    for line in lines[i + 1 :]:
        if not line.strip():
            break
        if line.startswith("| ---"):
            continue
        if not line.startswith("| "):
            continue
        parts = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(parts) < 4:
            continue
        factors.append(_clean_factor_name(parts[0]))

    required = {"Mkt-RF", "SMB", "HML", "RMW", "CMA", "MOM", "QMJ"}
    found = set(factors)
    missing = sorted(required - found)
    if missing:
        raise ValueError(f"Missing factor rows: {missing}")
    if len(factors) < 7:
        raise ValueError(f"Expected >=7 factor rows, found {len(factors)}")

    print(f"RUN_REPORT_VALIDATION_PASS mode={mode} factor_rows={len(factors)}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"RUN_REPORT_VALIDATION_FAIL {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
