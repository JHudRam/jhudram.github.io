#!/usr/bin/env python3
"""Validate essays before the site is built and deployed.

Runs automatically in GitHub Actions before every deployment (see
.github/workflows/pages.yml). If any check fails, the site is NOT deployed
and the previously published version stays live.

It can also be run locally from the repository root:

    python .github/scripts/validate_essays.py
    python .github/scripts/validate_essays.py --commits <old-sha> <new-sha>

Uses only the Python standard library. The rules enforced here are the ones
documented in PUBLISHING.md; keep the two in sync.
"""

import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POSTS = ROOT / "_posts"

FILENAME_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})-([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
FRONT_MATTER_LINE_RE = re.compile(r"^([a-z_]+):[ ]+(.+)$")
ALLOWED_KEYS = {"title", "author"}
REQUIRED_KEYS = {"title"}
MAX_TITLE_LENGTH = 200
MAX_SLUG_LENGTH = 80
EARLIEST_YEAR = 1900

FORBIDDEN_PATTERNS = [
    (re.compile(r"<\s*(script|iframe|object|embed|style|form|link|meta|base)\b", re.I),
     "contains a forbidden HTML element ({0})"),
    (re.compile(r"<[a-z][^>]*\son[a-z]+\s*=", re.I), "contains an HTML event-handler attribute"),
    (re.compile(r"(\]\(\s*<?|href\s*=\s*[\"']?\s*)javascript:", re.I),
     "contains a 'javascript:' link"),
]
LIQUID_RAW_RE = re.compile(r"{%-?\s*raw\s*-?%}.*?{%-?\s*endraw\s*-?%}", re.S)
FENCED_CODE_RE = re.compile(r"^(```|~~~).*?^\1", re.S | re.M)
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)")
FOOTNOTE_REF_RE = re.compile(r"\[\^([^\]\s]+)\](?!:)")
FOOTNOTE_DEF_RE = re.compile(r"^\[\^([^\]\s]+)\]:", re.M)

# Commits whose message starts with one of these prefixes are essay commits
# made by the publishing workflow, and may only touch essay files and images.
ESSAY_COMMIT_PREFIXES = {
    "Publish:": {"A"},       # may only ADD files
    "Revise:": {"A", "M"},   # may add images and MODIFY existing essays
}
ESSAY_COMMIT_PATHS = ("_posts/", "assets/images/")


def parse_front_matter(text):
    """Return (fields, body) or raise ValueError. Accepts only the strict
    subset of YAML used by this site: `key: "double-quoted string"` lines."""
    if not text.startswith("---\n"):
        raise ValueError("must start with a '---' line (front matter)")
    end = text.find("\n---\n", 3)
    if end == -1:
        raise ValueError("front matter is not closed with a '---' line")
    fields = {}
    for number, line in enumerate(text[4:end].split("\n"), start=2):
        if not line.strip():
            continue
        match = FRONT_MATTER_LINE_RE.match(line)
        if not match:
            raise ValueError(f"front matter line {number} is not in the form key: \"value\"")
        key, raw = match.groups()
        if key in fields:
            raise ValueError(f"front matter field '{key}' appears twice")
        if not (raw.startswith('"') and raw.endswith('"') and len(raw) >= 2):
            raise ValueError(f"front matter field '{key}' must be wrapped in double quotes")
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            raise ValueError(
                f"front matter field '{key}' has invalid quoting "
                '(write a double quote inside the value as \\")'
            )
        fields[key] = value
    return fields, text[end + 5:]


def check_essay(path, today):
    errors = []
    name = path.name
    match = FILENAME_RE.match(name)
    if not match:
        return [f"{name}: file name must be YYYY-MM-DD-slug.md "
                "(slug: lowercase letters, numbers and single hyphens)"], None
    year, month, day, slug = match.groups()
    try:
        date = datetime.date(int(year), int(month), int(day))
    except ValueError:
        errors.append(f"{name}: '{year}-{month}-{day}' is not a real calendar date")
        date = None
    if date and date.year < EARLIEST_YEAR:
        errors.append(f"{name}: publication year {date.year} is before {EARLIEST_YEAR}")
    if date and date > today + datetime.timedelta(days=1):
        errors.append(f"{name}: publication date {date} is in the future")
    if len(slug) > MAX_SLUG_LENGTH:
        errors.append(f"{name}: slug is longer than {MAX_SLUG_LENGTH} characters")

    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return errors + [f"{name}: file is not valid UTF-8 text"], slug
    text = text.lstrip("﻿").replace("\r\n", "\n")

    try:
        fields, body = parse_front_matter(text)
    except ValueError as problem:
        return errors + [f"{name}: {problem}"], slug

    for key in sorted(set(fields) - ALLOWED_KEYS):
        errors.append(f"{name}: front matter field '{key}' is not allowed "
                      f"(allowed: {', '.join(sorted(ALLOWED_KEYS))})")
    for key in sorted(REQUIRED_KEYS - set(fields)):
        errors.append(f"{name}: required front matter field '{key}' is missing")
    for key, value in fields.items():
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{name}: front matter field '{key}' is empty")
        elif value != value.strip() or "\n" in value:
            errors.append(f"{name}: front matter field '{key}' has stray spaces or line breaks")
        elif "<" in value or ">" in value:
            errors.append(f"{name}: front matter field '{key}' must not contain < or >")
    if len(fields.get("title", "")) > MAX_TITLE_LENGTH:
        errors.append(f"{name}: title is longer than {MAX_TITLE_LENGTH} characters")

    if not body.strip():
        errors.append(f"{name}: essay body is empty")

    scan = LIQUID_RAW_RE.sub("", body)
    if "{{" in scan or "{%" in scan:
        errors.append(f"{name}: contains '{{{{' or '{{%' outside a {{% raw %}} block "
                      "(see PUBLISHING.md, 'Special characters')")
    prose = FENCED_CODE_RE.sub("", body)
    for pattern, message in FORBIDDEN_PATTERNS:
        found = pattern.search(prose)
        if found:
            errors.append(f"{name}: {message.format(found.group(0).strip())}")

    for src in IMAGE_RE.findall(prose):
        if re.match(r"^[a-z]+:", src, re.I) or src.startswith("//"):
            errors.append(f"{name}: image '{src}' is hosted elsewhere; "
                          "images must be stored in assets/images/")
        elif not src.startswith("/assets/images/"):
            errors.append(f"{name}: image path '{src}' must start with /assets/images/")
        elif not (ROOT / src.lstrip("/")).is_file():
            errors.append(f"{name}: image '{src}' does not exist in the repository")

    refs = set(FOOTNOTE_REF_RE.findall(prose))
    defs = set(FOOTNOTE_DEF_RE.findall(prose))
    for label in sorted(refs - defs):
        errors.append(f"{name}: footnote [^{label}] is used but never defined")
    for label in sorted(defs - refs):
        errors.append(f"{name}: footnote [^{label}] is defined but never used")

    return errors, slug


def check_all_essays():
    errors = []
    today = datetime.datetime.now(datetime.timezone.utc).date()
    slugs = {}
    files = sorted(p for p in POSTS.iterdir() if p.is_file() and p.name != ".gitkeep")
    for path in files:
        if path.suffix != ".md":
            errors.append(f"{path.name}: only .md essay files belong in _posts/")
            continue
        file_errors, slug = check_essay(path, today)
        errors.extend(file_errors)
        if slug:
            slugs.setdefault(slug, []).append(path.name)
    for slug, names in sorted(slugs.items()):
        if len(names) > 1:
            errors.append(f"duplicate URL /essays/{slug}/ used by: {', '.join(names)}")
    for path in POSTS.rglob("*"):
        if path.is_dir():
            errors.append(f"_posts/ must not contain subfolders ({path.relative_to(ROOT)})")
    return errors, len(files)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout


def check_commits(old, new):
    """Essay commits ('Publish:' / 'Revise:') may only touch essays and images."""
    errors = []
    if not old or set(old) == {"0"}:
        return errors
    for sha in git("rev-list", "--no-merges", f"{old}..{new}").split():
        subject = git("log", "-1", "--format=%s", sha).strip()
        prefix = next((p for p in ESSAY_COMMIT_PREFIXES if subject.startswith(p)), None)
        if not prefix:
            continue
        allowed_status = ESSAY_COMMIT_PREFIXES[prefix]
        changes = git("diff-tree", "--no-commit-id", "-r", "--name-status",
                      "--no-renames", sha).splitlines()
        for change in changes:
            status, path = change.split("\t", 1)
            label = f"commit {sha[:7]} \"{subject}\""
            if not path.startswith(ESSAY_COMMIT_PATHS):
                errors.append(f"{label}: changes {path}, which essay commits may not touch")
            elif status[0] not in allowed_status:
                action = {"D": "deletes", "M": "modifies", "A": "adds"}.get(status[0], "changes")
                errors.append(f"{label}: {action} {path}, which a '{prefix}' commit may not do")
    return errors


def main(argv):
    errors, count = check_all_essays()
    if len(argv) == 3 and argv[0] == "--commits":
        errors += check_commits(argv[1], argv[2])
    elif argv:
        print("usage: validate_essays.py [--commits OLD_SHA NEW_SHA]")
        return 2
    if errors:
        print(f"Essay validation FAILED ({len(errors)} problem(s)). The site was not deployed.\n")
        for error in errors:
            print(f"  - {error}")
            print(f"::error::{error}")
        return 1
    print(f"Essay validation passed ({count} essay(s) checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
