import argparse
import json
import sys
import traceback
from pathlib import Path


def _clean_source(src: str) -> str:
    lines = []
    for raw in src.splitlines():
        s = raw.lstrip()
        if s.startswith("%") or s.startswith("!"):
            continue
        lines.append(raw)
    return "\n".join(lines)


def execute_notebook(path: Path) -> None:
    nb_dir = str(path.resolve().parent)
    cwd = str(Path.cwd().resolve())
    if nb_dir not in sys.path:
        sys.path.insert(0, nb_dir)
    if cwd not in sys.path:
        sys.path.insert(0, cwd)

    nb = json.loads(path.read_text(encoding="utf-8"))
    ns = {"__name__": "__main__"}

    for i, cell in enumerate(nb.get("cells", [])):
        if cell.get("cell_type") != "code":
            continue
        src = "".join(cell.get("source", []))
        src = _clean_source(src)
        if not src.strip():
            continue
        try:
            code = compile(src, f"{path}:cell_{i}", "exec")
            exec(code, ns, ns)
        except Exception:
            print(f"FAILED at code cell index {i}", file=sys.stderr)
            print("-" * 80, file=sys.stderr)
            print(src, file=sys.stderr)
            print("-" * 80, file=sys.stderr)
            traceback.print_exc()
            raise


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("notebook", help="Path to .ipynb file")
    args = p.parse_args()
    execute_notebook(Path(args.notebook))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
