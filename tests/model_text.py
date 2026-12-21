"""What the model reads, as the audit of 2026-11-25 collects it.

Every string literal in src/ that is not a docstring, and every string in src's
JSON files (the method spec): the prompts, rubrics, focus lines and fact labels
the steps are built from. Shared by tests/test_model_text_audit.py and
scripts/audit_model_text.py.

The three held-out-case readings the two-reader evaluation found in the model's
text, and the seven more the audit after it found, had passed every name, score
and quotation scan: they were a case's reading or conduct stated as a rule or
credited to Homm, and selections by a case's industry words."""
import ast
import json
import re
from pathlib import Path
from typing import Iterator, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
CASE_PDFS = frozenset(range(36, 42))     # course-pdf-36 to 41: the held-out case studies
REPORT_ONLY = ("exporters",)             # render the finished report; no prompt is built there

HOMM = re.compile(r"\bHomm\b")
CITATION = re.compile(r"course-pdf-?(\d+)|\bS\d+(?:\.\d+)+\b")
CASE_CITATION = re.compile(r"course-pdf-?(?:3[6-9]|4[01])\b|\bPDFs? ?(?:3[6-9]|4[01])\b", re.I)
# A step file's docstring table of where each case covers the step ("LMT  p.48  course-pdf-37.pdf").
PAGE_TABLE_LINE = re.compile(r"^\s*[A-Z0-9]{2,5}\s+p\.\s?\d+(?:-\d+)?\s+course-pdf-\d+\.pdf\s*$")
# A comment that records what was taken out and when.
REMOVAL_RECORD = re.compile(
    r"\b[Uu]ntil 20\d\d-\d\d-\d\d\b|\bleft (?:this|here|the)\b|\bwithdrawn\b|\bremoved\b|\b(?:is|are) gone\b")
# The six held-out cases' industries in their own words: defence, uranium, outdoor
# advertising, games, oat drinks, spine surgery -- and one case's programme.
CASE_INDUSTRY_WORDS = re.compile(
    r"defen[cs]e|aerospace|military|weapon|uranium|nuclear|\boats?\b|oat[- ]?(?:milk|drink)|plant[- ]based"
    r"|co-?_?packer|\bspin(?:e|al)\b|surgical|out-of-home|outdoor advertis|billboard|\bgam(?:e|es|ing)\b"
    r"|f-?_?35\b", re.I)


def _docstring_ids(tree: ast.AST) -> set:
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if (body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant)
                    and isinstance(body[0].value.value, str)):
                ids.add(id(body[0].value))
    return ids


def literals(source: str) -> Iterator[Tuple[int, str]]:
    """(line, text) of every string literal in a module that is not a docstring;
    an f-string's literal parts one by one."""
    tree = ast.parse(source)
    skip = _docstring_ids(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skip:
            yield node.lineno, node.value


def json_strings(obj) -> Iterator[str]:
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from json_strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from json_strings(value)


def model_text(src: Path = SRC, with_report: bool = False) -> Iterator[Tuple[str, int, str]]:
    """(path relative to the repository, line, text) for every piece of text in src/."""
    for path in sorted(src.rglob("*.py")):
        if not with_report and any(part in REPORT_ONLY for part in path.parts):
            continue
        for line, text in literals(path.read_text(encoding="utf-8")):
            yield path.relative_to(ROOT).as_posix(), line, text
    for path in sorted(src.rglob("*.json")):
        for text in json_strings(json.loads(path.read_text(encoding="utf-8"))):
            yield path.relative_to(ROOT).as_posix(), 0, text


def sentences(text: str) -> List[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def normalized(text: str) -> str:
    return " ".join(text.split())


def cites_method_or_theory(sentence: str) -> bool:
    """A course PDF other than a held-out case, or one of his sections (S4.1.10)."""
    return any(m.group(1) is None or int(m.group(1)) not in CASE_PDFS for m in CITATION.finditer(sentence))


def homm_sentences(src: Path = SRC) -> Iterator[Tuple[str, int, str]]:
    """Every sentence of the model's text that names Homm."""
    for path, line, text in model_text(src):
        for sentence in sentences(text):
            if HOMM.search(sentence):
                yield path, line, normalized(sentence)


def case_citation_lines(src: Path = SRC) -> Iterator[Tuple[str, int, str, bool]]:
    """(path, line number, line, is a removal record or a page table) for every line
    of src/ -- comments and docstrings included -- that cites a held-out case."""
    for path in sorted(list(src.rglob("*.py")) + list(src.rglob("*.json"))):
        lines = path.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if not CASE_CITATION.search(line):
                continue
            allowed = bool(PAGE_TABLE_LINE.match(line))
            if not allowed and line.strip().startswith("#"):
                start = end = i
                while start > 0 and lines[start - 1].strip().startswith("#"):
                    start -= 1
                while end + 1 < len(lines) and lines[end + 1].strip().startswith("#"):
                    end += 1
                allowed = bool(REMOVAL_RECORD.search(" ".join(lines[start:end + 1])))
            yield path.relative_to(ROOT).as_posix(), i + 1, line.strip(), allowed


def case_industry_word_counts(src: Path = SRC) -> dict:
    """How often the case industries' words occur in each file's text."""
    counts: dict = {}
    for path, _line, text in model_text(src, with_report=True):
        n = len(CASE_INDUSTRY_WORDS.findall(text))
        if n:
            counts[path] = counts.get(path, 0) + n
    return dict(sorted(counts.items()))
