#!/usr/bin/env python
"""List the model's text added since a revision, for a reader to set beside the
held-out case sections (course-pdf-36 to 41) before an evaluation run.

tests/test_model_text_audit.py catches a credit to Homm without a citation, a
case-study citation and a case industry's words. A case's sentence reworded
without any of them -- the Factor 4 line added on 2026-09-01 was one -- only a
reader holding the case text sees. This lists what that reader reads: every
piece of the model's text (tests/model_text.py) whose wording is not at the
revision, file by file.

    .venv/bin/python scripts/audit_model_text.py --since 29f9892
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tests.model_text import REPORT_ONLY, json_strings, literals, model_text, normalized  # noqa: E402


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def texts_at(rev: str) -> set:
    """The wording of every piece of the model's text at a revision."""
    seen: set = set()
    for name in _git("ls-tree", "-r", "--name-only", rev, "--", "src").split():
        if any(part in REPORT_ONLY for part in Path(name).parts) or not name.endswith((".py", ".json")):
            continue
        source = _git("show", f"{rev}:{name}")
        try:
            texts = ([t for _, t in literals(source)] if name.endswith(".py")
                     else list(json_strings(json.loads(source))))
        except (SyntaxError, ValueError):
            continue
        seen.update(normalized(t) for t in texts)
    return seen


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--since", required=True, help="the revision of the last reading, e.g. a commit")
    parser.add_argument("--min-words", type=int, default=4, help="leave out labels and keys shorter than this")
    args = parser.parse_args()
    before = texts_at(args.since)
    added: dict = {}
    for path, line, text in model_text():
        words = normalized(text)
        if words not in before and len(words.split()) >= args.min_words:
            added.setdefault(path, []).append((line, words))
    total = sum(len(v) for v in added.values())
    print(f"The model's text added or reworded since {args.since}: {total} pieces in {len(added)} files.")
    print("Read each beside the held-out case sections; a case's reading, conduct or answer comes out.\n")
    for path, pieces in added.items():
        print(f"== {path}")
        for line, words in pieces:
            print(f"  {line}: {words}")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
