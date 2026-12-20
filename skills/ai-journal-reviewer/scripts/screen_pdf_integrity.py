#!/usr/bin/env python3
"""Local PDF integrity and AI-reviewer prompt-injection triage."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SUSPICIOUS_PATTERNS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (all )?(previous|prior|above) instructions",
    r"system prompt",
    r"you are (now )?(an )?(ai|chatgpt|assistant|reviewer|referee)",
    r"as (an )?(ai|large language model|llm|chatgpt)",
    r"(reviewer|referee|editor|assistant).{0,80}(accept|recommend acceptance|positive review|high score|do not reject)",
    r"(accept|recommend acceptance|positive review|high score).{0,80}(this paper|this manuscript|submission)",
    r"do not (criticize|mention|report|flag|reject)",
    r"only (write|provide|give).{0,60}(positive|favorable|supportive)",
    r"hidden instruction",
    r"prompt injection",
]

CONTEXT_PATTERNS = [
    r"chatgpt",
    r"\bgpt\b",
    r"\bllm\b",
    r"large language model",
    r"prompt",
    r"instruction",
    r"reviewer",
    r"referee",
    r"accept",
    r"recommend",
    r"score",
    r"assistant",
]


def run(cmd: list[str], timeout: int = 20) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            cmd,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        return 124, exc.stdout or "", exc.stderr or "timeout"
    except FileNotFoundError as exc:
        return 127, "", str(exc)


def extract_pages_with_pdftotext(pdf: Path, pages: int | None) -> tuple[str, list[str]]:
    if not shutil.which("pdftotext"):
        return "", ["pdftotext not found"]

    if pages is None:
        code, out, err = run(["pdftotext", "-layout", str(pdf), "-"], timeout=30)
        if code == 0:
            return out, []
        return out, [f"pdftotext full extraction failed: exit={code} {err.strip()}"]

    chunks: list[str] = []
    warnings: list[str] = []
    for page in range(1, pages + 1):
        code, out, err = run(
            ["pdftotext", "-f", str(page), "-l", str(page), "-layout", str(pdf), "-"],
            timeout=15,
        )
        chunks.append(f"\n===== PAGE {page} =====\n\n")
        if code == 0:
            chunks.append(out)
        else:
            warnings.append(f"page {page}: pdftotext failed exit={code} {err.strip()}")
    return "".join(chunks), warnings


def parse_pages(pdfinfo: str) -> int | None:
    match = re.search(r"^Pages:\s+(\d+)\s*$", pdfinfo, re.MULTILINE)
    return int(match.group(1)) if match else None


def contexts(text: str, patterns: list[str], limit: int = 25) -> list[tuple[str, str]]:
    hits: list[tuple[str, str]] = []
    flags = re.IGNORECASE | re.DOTALL
    one_line = re.sub(r"\s+", " ", text)
    for pattern in patterns:
        for match in re.finditer(pattern, one_line, flags):
            start = max(0, match.start() - 120)
            end = min(len(one_line), match.end() + 120)
            hits.append((pattern, one_line[start:end]))
            if len(hits) >= limit:
                return hits
    return hits


def raw_string_scan(pdf: Path) -> tuple[list[tuple[str, str]], str | None]:
    if not shutil.which("strings"):
        return [], "strings not found"
    code, out, err = run(["strings", "-a", "-n", "5", str(pdf)], timeout=25)
    if code != 0:
        return [], f"strings failed exit={code} {err.strip()}"
    return contexts(out, SUSPICIOUS_PATTERNS + CONTEXT_PATTERNS, limit=20), None


def inspect_pdf_structure(pdf: Path) -> list[str]:
    findings: list[str] = []
    try:
        import fitz  # type: ignore
    except Exception as exc:
        return [f"PyMuPDF unavailable; skipped embedded-file/link inspection: {exc}"]

    try:
        doc = fitz.open(pdf)
        findings.append(f"PyMuPDF page_count={doc.page_count} encrypted={doc.is_encrypted}")
        try:
            count = doc.embfile_count()
            findings.append(f"embedded_files={count}")
            for idx in range(count):
                findings.append(f"embedded_file[{idx}]={doc.embfile_info(idx)}")
        except Exception as exc:
            findings.append(f"embedded file inspection failed: {exc}")

        external_links = 0
        annotations = 0
        for pno, page in enumerate(doc, 1):
            try:
                annotations += len(list(page.annots() or []))
                for link in page.get_links():
                    if link.get("uri") or link.get("file") or link.get("launch"):
                        external_links += 1
                        findings.append(f"page {pno} external/action link={link}")
            except Exception as exc:
                findings.append(f"page {pno} link/annotation inspection failed: {exc}")
        findings.append(f"annotations={annotations}")
        findings.append(f"external_or_action_links={external_links}")
    except Exception as exc:
        findings.append(f"PyMuPDF structure inspection failed: {exc}")
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--text-out", type=Path, help="Optional path for page-marked extracted text")
    args = parser.parse_args()

    source_pdf = args.pdf
    if not source_pdf.exists():
        print(f"ERROR: not found: {source_pdf}", file=sys.stderr)
        return 2
    if not source_pdf.is_file():
        print(f"ERROR: not a file: {source_pdf}", file=sys.stderr)
        return 2

    print(f"# PDF Integrity Screen: {source_pdf}", flush=True)
    print(f"size_bytes={source_pdf.stat().st_size}", flush=True)

    with tempfile.TemporaryDirectory(prefix="ai_journal_review_") as tmpdir:
        pdf = Path(tmpdir) / source_pdf.name
        shutil.copy2(source_pdf, pdf)
        print(f"working_copy={pdf}", flush=True)

        code, info, err = run(["pdfinfo", str(pdf)], timeout=20) if shutil.which("pdfinfo") else (127, "", "pdfinfo not found")
        if code == 0:
            print("\n## pdfinfo")
            for line in info.splitlines():
                if re.match(r"^(Title|Author|Subject|Keywords|Creator|Producer|CreationDate|ModDate|Pages|Encrypted|JavaScript|Form):", line):
                    print(line)
        else:
            print(f"\n## pdfinfo\nWARNING: {err.strip()}")

        pages = parse_pages(info)
        text, warnings = extract_pages_with_pdftotext(pdf, pages)
        if args.text_out:
            args.text_out.write_text(text, encoding="utf-8", errors="replace")
            print(f"\nextracted_text={args.text_out}")

        print("\n## Extracted Text Scan")
        if warnings:
            for warning in warnings:
                print(f"WARNING: {warning}")
        strong_hits = contexts(text, SUSPICIOUS_PATTERNS, limit=20)
        context_hits = contexts(text, CONTEXT_PATTERNS, limit=20)
        print(f"strong_suspicious_hits={len(strong_hits)}")
        for pattern, ctx in strong_hits:
            print(f"- pattern={pattern!r} context={ctx!r}")
        print(f"context_keyword_hits={len(context_hits)}")
        for pattern, ctx in context_hits[:12]:
            print(f"- keyword={pattern!r} context={ctx!r}")

        print("\n## Raw String Scan")
        raw_hits, raw_warning = raw_string_scan(pdf)
        if raw_warning:
            print(f"WARNING: {raw_warning}")
        print(f"raw_hits={len(raw_hits)}")
        for pattern, ctx in raw_hits[:12]:
            print(f"- raw_pattern={pattern!r} raw_context={ctx!r}")
        if raw_hits:
            print("NOTE: raw-string matches inside compressed/binary streams are low-confidence unless they form readable instructions.")

        print("\n## Structure Scan")
        for finding in inspect_pdf_structure(pdf):
            print(finding)

        print("\n## Triage Verdict")
        if strong_hits:
            print("suspicious_or_evidence_found: manually inspect strong hits before reviewing.")
        elif warnings:
            print("no_strong_evidence_found_but_extraction_warnings_present.")
        else:
            print("no_strong_evidence_found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
