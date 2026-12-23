#!/usr/bin/env python3
import re
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_STATUSES = {"HYPOTHESIS", "CONFIRMED", "CALC", "RED FLAG", "DRAFT", "TEMPLATE", "EXCLUDED", "KILLED"}
REQUIRED_FRONTMATTER_PREFIXES = ("protocols/", "docs/procurement/", "docs/logs/")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
GO_CHECKED_RE = re.compile(r"\[x\]\s*GO", re.IGNORECASE)

def parse_frontmatter(text):
    if not text.startswith("---"):
        return None, text, None
    end = text.find("\n---", 3)
    if end == -1:
        return None, text, "unterminated frontmatter"
    try:
        return yaml.safe_load(text[3:end].strip()), text[end + 4:], None
    except yaml.YAMLError as exc:
        return None, text, f"YAML error: {exc}"

def main():
    errors = []
    for md in ROOT.rglob("*.md"):
        rel = md.relative_to(ROOT)
        if ".git" in rel.parts or "raw" in rel.parts:
            continue
        text = md.read_text(encoding="utf-8")
        fm, body, err = parse_frontmatter(text)
        if err:
            errors.append(f"{rel}: {err}")
            continue
        if fm is None:
            if any(rel.as_posix().startswith(p) for p in REQUIRED_FRONTMATTER_PREFIXES):
                errors.append(f"{rel}: missing required frontmatter")
        else:
            st = fm.get("status")
            if st not in ALLOWED_STATUSES:
                errors.append(f"{rel}: invalid status {st!r}")
            if st == "CONFIRMED":
                fid = fm.get("id", "")
                raw_dir = ROOT / "protocols" / "raw" / fid
                if not (raw_dir.exists() and list(raw_dir.glob("*.csv"))):
                    errors.append(f"{rel}: CONFIRMED requires protocols/raw/{fid}/*.csv")
                if not GO_CHECKED_RE.search(body):
                    errors.append(f"{rel}: CONFIRMED requires [x] GO")
            if st == "KILLED" and not re.search(r"(протокол|protocols/)", body):
                errors.append(f"{rel}: KILLED requires protocol reference")

        for m in LINK_RE.finditer(text):
            target = m.group(1).strip().split("#", 1)[0].strip()
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (md.parent / target).resolve().exists():
                errors.append(f"{rel}: broken link -> {target}")

    if errors:
        print(f"Validation failed ({len(errors)}):")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("Validation OK")

if __name__ == "__main__":
    main()
