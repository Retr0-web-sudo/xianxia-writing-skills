#!/usr/bin/env python3
"""Run the five existing xianxia checkers as one local manuscript audit.

No network calls, no model calls, and no recalibration. JSON reports contain
checker output (which may quote parts of your draft); treat them as private.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parent
CHAPTER_CHECKERS = {
    "prose": "humanize-prose/scripts/check_prose.py",
    "description": "xianxia-description/scripts/describe_check.py",
    "dialogue": "dialogue-craft/scripts/check_dialogue.py",
}
ARC_CHECKERS = {
    "plot_depth": "plot-depth/scripts/plot_depth.py",
    "story_architecture": "story-architecture/scripts/architecture.py",
}
EXTENSIONS = {".txt", ".md", ".docx"}
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MAX_INPUT_BYTES = 20_000_000
SHORT_SCENE_WORDS = 500  # practical advisory boundary; not a new calibrated threshold


def load_text(path: Path) -> str:
    if path.suffix.lower() not in EXTENSIONS:
        raise ValueError(f"Unsupported chapter format: {path.name}")
    if not path.is_file():
        raise ValueError(f"Chapter is not a regular file: {path}")
    if path.stat().st_size > MAX_INPUT_BYTES:
        raise ValueError(f"Chapter exceeds 20 MB: {path.name}")
    if path.suffix.lower() != ".docx":
        text = path.read_text(encoding="utf-8-sig")
    else:
        with ZipFile(path) as archive:
            info = archive.getinfo("word/document.xml")
            if info.file_size > MAX_INPUT_BYTES:
                raise ValueError(f"Uncompressed DOCX text exceeds 20 MB: {path.name}")
            document = ET.fromstring(archive.read(info))
        paragraphs = []
        for para in document.iter(WORD_NS + "p"):
            runs = []
            for element in para.iter():
                if element.tag == WORD_NS + "t":
                    runs.append(element.text or "")
                elif element.tag == WORD_NS + "tab":
                    runs.append("\t")
                elif element.tag in (WORD_NS + "br", WORD_NS + "cr"):
                    runs.append("\n")
            paragraphs.append("".join(runs))
        text = "\n".join(paragraphs)
    if not text.strip():
        raise ValueError(f"Chapter is empty: {path.name}")
    return text


def natural_sort(path: Path):
    return tuple((0, int(part)) if part.isdigit() else (1, part.casefold())
                 for part in re.split(r"(\d+)", path.name))


def resolve_chapters(arguments: list[str]) -> list[Path]:
    """Explicit files retain their order. Directories expand in natural order."""
    paths = []
    seen = set()
    for name in arguments:
        source = Path(name)
        if source.is_dir():
            candidates = sorted((p for p in source.iterdir() if p.is_file()
                                 and p.suffix.lower() in EXTENSIONS and not p.name.startswith("~$")),
                                key=natural_sort)
            if not candidates:
                raise ValueError(f"No supported chapters in {source}")
        else:
            candidates = [source]
        for path in candidates:
            canonical = path.resolve()
            if canonical in seen:
                raise ValueError(f"Duplicate chapter: {path}")
            seen.add(canonical)
            paths.append(path)
    return paths


def run_checker(relative: str, files: list[Path], labels: list[str], *, arc: bool = False) -> dict:
    command = [sys.executable, str(ROOT / "skills" / relative)]
    if arc:
        command.append("arc")
    command.extend(str(p) for p in files)
    try:
        run = subprocess.run(command, capture_output=True, encoding="utf-8", errors="replace",
                             timeout=120, check=False)
    except subprocess.TimeoutExpired:
        return {"status": "error", "detail": "Checker exceeded 120 seconds"}
    report = run.stdout
    for path, label in zip(files, labels):
        report = report.replace(str(path), label).replace(path.name, label)
    # The scripts print a verdict/table on legitimate style failures. A crash
    # must not masquerade as an out-of-range score, even if it exits with 1.
    status = "error" if run.stderr.strip() or run.returncode not in (0, 1) else (
        "in_range" if run.returncode == 0 else "needs_review")
    result = {"status": status, "detail": report.strip()}
    if run.stderr:
        result["diagnostic"] = run.stderr.strip()
    return result


def audit(paths: list[Path], arc_checks: bool) -> dict:
    # Load every chapter before checking. An invalid input cannot silently turn
    # into a partial arc, and DOCX is normalized with preserved paragraphs.
    texts = [load_text(path) for path in paths]
    report = {
        "schema_version": 1,
        "method": "Existing checker heuristics; not an AI-authorship detector or literary-quality score.",
        "chapters": [],
        "arc": {"status": "not_requested", "checks": {}},
    }
    with tempfile.TemporaryDirectory(prefix="xianxia-audit-") as directory:
        copies = []
        for index, text in enumerate(texts, start=1):
            normal = Path(directory) / f"Ch{index:06d}.txt"
            normal.write_text(text, encoding="utf-8")
            copies.append(normal)
            words = len(text.split())
            chapter = {"file": str(paths[index - 1]), "words": words, "checks": {},
                       "advisory_only": words < SHORT_SCENE_WORDS}
            for name, checker in CHAPTER_CHECKERS.items():
                chapter["checks"][name] = run_checker(checker, [normal], [chapter["file"]])
            report["chapters"].append(chapter)
        if arc_checks:
            if len(copies) < 4:
                report["arc"] = {"status": "insufficient_chapters", "checks": {},
                                 "detail": "At least four chapters are needed for the bundled arc checkers; "
                                           "the reference ranges describe 60-chapter openings."}
            else:
                checks = {name: run_checker(checker, copies, [str(p) for p in paths], arc=True)
                          for name, checker in ARC_CHECKERS.items()}
                report["arc"] = {"status": "scored", "checks": checks,
                                 "reference_chapters": 60,
                                 "advisory_only": len(copies) < 60}
    return report


def exit_status(report: dict) -> int:
    checks = [result for chapter in report["chapters"] for result in chapter["checks"].values()]
    checks += list(report["arc"]["checks"].values())
    if any(result["status"] == "error" for result in checks):
        return 2
    # Short scenes/arc runs still show checker findings without pretending
    # that calibration on full chapters or 60-chapter openings applies to them.
    graded = [result for chapter in report["chapters"] if not chapter["advisory_only"]
              for result in chapter["checks"].values()]
    if not report["arc"].get("advisory_only"):
        graded += list(report["arc"]["checks"].values())
    return int(any(result["status"] == "needs_review" for result in graded))


def print_report(report: dict) -> None:
    print(report["method"])
    for chapter in report["chapters"]:
        note = " (short scene: advisory only)" if chapter["advisory_only"] else ""
        print(f"\n{chapter['file']} — {chapter['words']} words{note}")
        for name, result in chapter["checks"].items():
            print(f"  {name}: {result['status']}")
            print(result["detail"])
            if "diagnostic" in result:
                print(result["diagnostic"], file=sys.stderr)
    arc = report["arc"]
    if arc["status"] != "not_requested":
        print(f"\nArc: {arc['status']}")
        if arc.get("advisory_only"):
            print("Shorter than the reference openings; arc results are advisory only.")
        if "detail" in arc:
            print(arc["detail"])
        for name, result in arc["checks"].items():
            print(f"  {name}: {result['status']}\n{result['detail']}")
            if "diagnostic" in result:
                print(result["diagnostic"], file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapters", nargs="+", help="Ordered chapter files or directories of chapters")
    parser.add_argument("--arc", action="store_true", help="Also evaluate the whole arc")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of human-readable reports")
    args = parser.parse_args(argv)
    try:
        report = audit(resolve_chapters(args.chapters), args.arc)
    except (ValueError, OSError, BadZipFile, KeyError, ET.ParseError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_report(report)
    return exit_status(report)


if __name__ == "__main__":
    sys.exit(main())
