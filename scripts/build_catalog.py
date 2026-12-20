#!/usr/bin/env python3
"""Validate every skill and regenerate the catalog files.

Outputs:
  site/catalog.json               read by the catalog web page
  site/catalog.js                 same data as a script, so the page also opens from file://
  .claude-plugin/marketplace.json Claude Code plugin marketplace
  README.md                       table between the CATALOG markers

Usage:
  python scripts/build_catalog.py          # validate and write outputs
  python scripts/build_catalog.py --check  # validate and fail if outputs are stale
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
REPO = "DSBA-Lab/skill_hub"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
STATUSES = ("curated", "experimental")
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
README_START = "<!-- CATALOG:START -->"
README_END = "<!-- CATALOG:END -->"


def load_categories() -> list[dict]:
    return json.loads((ROOT / "categories.json").read_text(encoding="utf-8"))


def read_examples(skill_dir: Path, where: str) -> tuple[list[dict], list[str]]:
    """Read optional examples.yaml: a list of {title, prompt, result?}."""
    path = skill_dir / "examples.yaml"
    if not path.is_file():
        return [], []
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    except yaml.YAMLError as exc:
        return [], [f"{where}/examples.yaml: YAML 오류: {exc}"]
    if not isinstance(data, list):
        return [], [f"{where}/examples.yaml: 예시 목록(- title: ...)이어야 합니다"]
    examples, errors = [], []
    for i, item in enumerate(data, 1):
        if not isinstance(item, dict) or not item.get("title") or not item.get("prompt"):
            errors.append(f"{where}/examples.yaml: {i}번째 예시에 title과 prompt가 필요합니다")
            continue
        examples.append({
            "title": str(item["title"]).strip(),
            "prompt": str(item["prompt"]).strip(),
            "result": str(item.get("result", "")).strip(),
        })
    return examples, errors


def read_skill(skill_dir: Path, category_ids: set[str]) -> tuple[dict | None, list[str]]:
    errors: list[str] = []
    where = skill_dir.relative_to(ROOT).as_posix()
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return None, [f"{where}: SKILL.md가 없습니다"]

    match = FRONTMATTER_RE.match(skill_md.read_text(encoding="utf-8"))
    if not match:
        return None, [f"{where}/SKILL.md: 맨 앞에 --- 로 감싼 frontmatter가 필요합니다"]
    try:
        fm = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        return None, [f"{where}/SKILL.md: frontmatter YAML 오류: {exc}"]

    name = str(fm.get("name", ""))
    description = str(fm.get("description", "")).strip()
    meta = fm.get("metadata") or {}

    if not NAME_RE.match(name) or len(name) > 64:
        errors.append(f"{where}: name '{name}'은 소문자, 숫자, 하이픈만 쓰고 64자 이하여야 합니다")
    if name != skill_dir.name:
        errors.append(f"{where}: name '{name}'이 폴더 이름 '{skill_dir.name}'과 다릅니다")
    if not description or len(description) > 1024:
        errors.append(f"{where}: description은 1~1024자여야 합니다")
    if not isinstance(meta, dict):
        errors.append(f"{where}: metadata는 key: value 형식이어야 합니다")
        meta = {}
    if meta.get("category") not in category_ids:
        errors.append(f"{where}: metadata.category는 {sorted(category_ids)} 중 하나여야 합니다")
    if meta.get("status") not in STATUSES:
        errors.append(f"{where}: metadata.status는 {list(STATUSES)} 중 하나여야 합니다")
    if not meta.get("owner"):
        errors.append(f"{where}: metadata.owner(GitHub 아이디)가 필요합니다")

    files = sorted(
        p.relative_to(skill_dir).as_posix()
        for p in skill_dir.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    )
    examples, example_errors = read_examples(skill_dir, where)
    errors += example_errors
    entry = {
        "name": name,
        "description": description,
        "category": meta.get("category"),
        "status": meta.get("status"),
        "owner": meta.get("owner"),
        "version": str(meta.get("version", "")),
        "compatibility": fm.get("compatibility", ""),
        "path": where,
        "files": files,
        "examples": examples,
    }
    return entry, errors


def build_marketplace(skills: list[dict], categories: list[dict]) -> dict:
    plugins = []
    for cat in categories:
        members = [s for s in skills if s["category"] == cat["id"]]
        if members:
            plugins.append({
                "name": f"dsba-{cat['id']}",
                "description": f"{cat['name']}: {cat['description']}",
                "source": "./",
                "strict": False,
                "skills": [f"./{s['path']}" for s in members],
            })
    return {
        "name": "dsba-skill-hub",
        "owner": {"name": "DSBA Lab"},
        "metadata": {"description": "DSBA 연구실 공용 에이전트 스킬", "version": "1.0.0"},
        "plugins": plugins,
    }


def build_readme_table(skills: list[dict], categories: list[dict]) -> str:
    lines = [README_START, ""]
    for cat in categories:
        members = [s for s in skills if s["category"] == cat["id"]]
        if not members:
            continue
        lines += [f"### {cat['name']} ({cat['id']})", "", "| 스킬 | 설명 | 예시 | 상태 | 담당 |", "|---|---|---|---|---|"]
        for s in members:
            desc = s["description"].replace("|", "\\|").replace("\n", " ")
            if len(desc) > 140:
                desc = desc[:137] + "..."
            ex = f"[{len(s['examples'])}개]({s['path']}/examples.yaml)" if s["examples"] else "-"
            lines.append(f"| [{s['name']}]({s['path']}/SKILL.md) | {desc} | {ex} | {s['status']} | @{s['owner']} |")
        lines.append("")
    lines.append(README_END)
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="파일을 쓰지 않고 최신 상태인지 확인")
    args = parser.parse_args()

    categories = load_categories()
    category_ids = {c["id"] for c in categories}
    skills, errors = [], []
    for skill_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
        entry, errs = read_skill(skill_dir, category_ids)
        errors += errs
        if entry:
            skills.append(entry)

    if errors:
        print("스킬 검사 실패:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    catalog = {"repo": REPO, "categories": categories, "skills": skills}
    catalog_json = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    outputs = {
        ROOT / "site" / "catalog.json": catalog_json,
        ROOT / "site" / "catalog.js": "window.SKILL_CATALOG = " + catalog_json.rstrip("\n") + ";\n",
        ROOT / ".claude-plugin" / "marketplace.json":
            json.dumps(build_marketplace(skills, categories), ensure_ascii=False, indent=2) + "\n",
    }
    readme_path = ROOT / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    start, end = readme.index(README_START), readme.index(README_END) + len(README_END)
    outputs[readme_path] = readme[:start] + build_readme_table(skills, categories) + readme[end:]

    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if args.check:
        if stale:
            print("카탈로그가 최신이 아닙니다. python scripts/build_catalog.py 를 실행해 주세요:", file=sys.stderr)
            for p in stale:
                print(f"  - {p.relative_to(ROOT)}", file=sys.stderr)
            return 1
        print(f"스킬 {len(skills)}개 검사 통과, 카탈로그 최신")
        return 0

    for p in stale:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(outputs[p], encoding="utf-8")
    print(f"스킬 {len(skills)}개 검사 통과, 갱신한 파일 {len(stale)}개")
    return 0


if __name__ == "__main__":
    sys.exit(main())
