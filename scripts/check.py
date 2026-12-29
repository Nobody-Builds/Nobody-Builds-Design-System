"""Checks the kit before it reaches main. Standard library only.

    python3 scripts/check.py                # everything that needs no history
    python3 scripts/check.py --base origin/main   # also: VERSION must be higher than in that commit
    python3 scripts/check.py --notes        # print this version's changelog entry, for the release
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://github.com/Nobody-Builds/Nobody-Builds-Design-System"
problems = []


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def number(text):
    if not re.fullmatch(r"\d+\.\d+\.\d+", text.strip()):
        sys.exit(f"✗ not a version number: {text.strip()!r}")
    return tuple(int(n) for n in text.strip().split("."))


# Version: one number everywhere, with a changelog entry.
version = read("VERSION").strip()
number(version)
for name in ("package.json", "package-lock.json"):
    if json.loads(read(f"site/{name}"))["version"] != version:
        problems.append(f"site/{name} does not say {version}")
entries = re.findall(rf"^## {re.escape(version)} \(.*?\)\n(.*?)(?=^## |\Z)", read("docs/changelog.md"), re.M | re.S)
if len(entries) != 1 or not entries[0].strip():
    problems.append(f"docs/changelog.md needs exactly one filled entry for {version}")
elif "--notes" in sys.argv:
    print(re.sub(r"\]\(([a-z-]+\.md)", rf"]({REPO}/blob/v{version}/docs/\1", entries[0].strip()))
    sys.exit()
if f"Version [{version}]" not in read("README.md"):
    problems.append(f"README.md does not say version {version}")
if "--base" in sys.argv:
    base = sys.argv[sys.argv.index("--base") + 1]
    known = subprocess.run(["git", "cat-file", "-e", f"{base}^{{commit}}"], cwd=ROOT, capture_output=True)
    if known.returncode:
        problems.append(f"cannot compare versions: {base} is not a known commit")
    old = subprocess.run(["git", "show", f"{base}:VERSION"], cwd=ROOT, capture_output=True, text=True)
    # A commit from before versions existed has no VERSION file, and anything is higher than that.
    if old.returncode == 0 and number(version) <= number(old.stdout):
        problems.append(f"VERSION {version} is not higher than {old.stdout.strip()} on {base}")

# Agent guides are one document with two names.
if read("AGENTS.md") != read("CLAUDE.md"):
    problems.append("AGENTS.md and CLAUDE.md differ")

# Tokens: the committed files are exactly what the script would write. Nothing is written here.
built = subprocess.run([sys.executable, "scripts/build-tokens.py", "--check"], cwd=ROOT, capture_output=True, text=True)
if built.returncode:
    problems.append(built.stderr.strip())

# Links between files.
for page in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md"), *(ROOT / "mascot").glob("*.md")]:
    for link in re.findall(r"\]\(([^)#\s]+)", page.read_text(encoding="utf-8")):
        if not re.match(r"[a-z]+:", link) and not (page.parent / link).exists():
            problems.append(f"{page.relative_to(ROOT)}: broken link {link}")

# Examples take every colour from the tokens.
for page in (ROOT / "examples").rglob("*.*ss"):
    for value in re.findall(r"#[0-9a-fA-F]{3,8}\b", page.read_text(encoding="utf-8")):
        problems.append(f"{page.relative_to(ROOT)}: typed-in colour {value}")

# Every guide is on the site.
sync = read("site/scripts/sync-kit.mjs")
for page in (ROOT / "docs").glob("*.md"):
    if f"'{page.name}'" not in sync:
        problems.append(f"docs/{page.name} is not published by site/scripts/sync-kit.mjs")

print("\n".join(f"✗ {p}" for p in problems) or f"✓ Kit {version}: all checks pass")
sys.exit(bool(problems))
