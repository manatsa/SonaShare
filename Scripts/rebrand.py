#!/usr/bin/env python3
"""Scripted rename of the ShareX fork to SonaShare.

Run from the repository root, one step at a time, and build after each step:

    python3 Scripts/rebrand.py structure    # folders, files, projects, namespaces, assemblies
    python3 Scripts/rebrand.py identifiers  # type, member, resource-key names that embed the name
    python3 Scripts/rebrand.py strings      # remaining UI strings, resources, manifests, docs
    python3 Scripts/rebrand.py report       # list what is left (attribution, upstream URLs)

Kept on purpose (attribution and compatibility):
  * LICENSE.txt, Licenses/, NOTICE.md, README.md and this script;
  * the GPL licence header of every source file ("ShareX - A program that allows you ...",
    "Copyright (c) 2007-2026 ShareX Team");
  * every http(s) URL, so links to upstream resources (FFmpeg builds, docs, OAuth callback)
    keep working; SonaShare's own links were rewritten by hand in Links.cs;
  * explicit credits such as "Based on ShareX" and "ShareX (GPL-3.0)";
  * the upstream FFmpeg download repository owner ("ShareX", "FFmpeg").
Third-party libraries do not contain the name and are untouched.
"""

import os
import re
import subprocess
import sys

NAME_RE = re.compile(r"sharex", re.IGNORECASE)

EXCLUDED_FILES = {"LICENSE.txt", "NOTICE.md", "README.md", "Scripts/rebrand.py", "Scripts/LicenseNotice.txt"}
EXCLUDED_DIRS = ("Licenses/",)

PROTECTED_PATTERNS = [
    r"https?://[^\s\"'<>)\]]*",
    r"ShareX - A program that allows you to take screenshots and share any file type",
    r"ShareX Team",
    r"[Bb]ased on ShareX",
    r"ShareX \(GPL-3\.0\)",
    r"Link\(\"ShareX\"",
    r"ShareX_license",
    r"\"ShareX\", \"FFmpeg\"",
    r"firefox@getsharex\.com",  # id of the upstream browser add-on
]
PROTECTED_RE = re.compile("|".join(f"(?:{p})" for p in PROTECTED_PATTERNS))

# Exact replacements done before the generic ones.
SPECIAL = [
    ("com.getsharex.sharex", "com.sonashare.sonashare"),
]

BUILD_FILE_EXT = (".sln", ".slnx", ".csproj", ".props", ".targets", ".pubxml", ".yml", ".yaml", ".iss")
CODE_EXT = (".cs", ".axaml", ".xaml", ".resx", ".json", ".xml", ".config", ".manifest", ".ps1", ".psm1", ".iss",
            ".csproj", ".props", ".targets", ".sln", ".yml", ".yaml")

IDENT = r"[A-Za-z0-9_]"


def case_map(word: str) -> str:
    if word == "ShareX":
        return "SonaShare"
    if word == "sharex":
        return "sonashare"
    if word == "SHAREX":
        return "SONASHARE"
    if word == "Sharex":
        return "Sonashare"
    if word == "shareX":
        return "sonaShare"
    return "SonaShare"


def git_files():
    out = subprocess.run(["git", "ls-files", "-z"], capture_output=True, check=True).stdout
    return [f for f in out.decode().split("\0") if f]


def excluded(path: str) -> bool:
    return path in EXCLUDED_FILES or path.startswith(EXCLUDED_DIRS)


def is_text(path: str) -> bool:
    try:
        with open(path, "rb") as fh:
            chunk = fh.read(8192)
    except OSError:
        return False
    return b"\0" not in chunk


def protected_spans(text: str):
    return [(m.start(), m.end()) for m in PROTECTED_RE.finditer(text)]


def in_spans(pos: int, spans) -> bool:
    for a, b in spans:
        if a <= pos < b:
            return True
    return False


STRUCT_PREFIX = re.compile(r"(?:namespace|using|using:|clr-namespace:|assembly=|avares://|global::|x:Class=\")\s*$")


def is_structural(text: str, start: int, end: int, path: str) -> bool:
    before = text[max(0, start - 1):start]
    after = text[end:end + 2]
    if path.endswith(BUILD_FILE_EXT):
        return True
    if re.match(IDENT, before or " "):
        return False
    if len(after) == 2 and after[0] == "." and re.match(r"[A-Za-z]", after[1]):
        return True
    if after[:1] in ("\\", "/"):
        return True
    if STRUCT_PREFIX.search(text[max(0, start - 20):start]):
        return True
    return False


def is_identifier(text: str, start: int, end: int) -> bool:
    before = text[max(0, start - 1):start]
    after = text[end:end + 1]
    return bool(re.match(IDENT, before or " ")) or bool(re.match(IDENT, after or " "))


def rewrite(text: str, path: str, step: str, extra=None) -> str:
    if step == "identifiers":
        for old, new in SPECIAL:
            text = text.replace(old, new)
    if extra:
        for old, new in extra:
            text = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(old)}(?![A-Za-z0-9_])", new, text)
    spans = protected_spans(text)
    out = []
    last = 0
    for m in NAME_RE.finditer(text):
        s, e = m.start(), m.end()
        if in_spans(s, spans):
            continue
        if step == "structure":
            ok = is_structural(text, s, e, path)
        elif step == "identifiers":
            ok = path.endswith(CODE_EXT) and is_identifier(text, s, e)
        else:
            ok = True
        if ok:
            out.append(text[last:s])
            out.append(case_map(m.group(0)))
            last = e
    out.append(text[last:])
    return "".join(out)


def rename_paths():
    """Rename every tracked path component containing the name. Returns (old, new) basenames."""
    renames = []
    files = [f for f in git_files() if not excluded(f)]
    dirs = set()
    for f in files:
        parts = f.split("/")
        for i in range(1, len(parts)):
            dirs.add("/".join(parts[:i]))
    # Deepest first so parents are renamed after their children.
    candidates = sorted({p for p in list(dirs) + files if NAME_RE.search(p.split("/")[-1])},
                        key=lambda p: -p.count("/"))
    for p in candidates:
        if not os.path.exists(p):
            continue
        base = p.split("/")[-1]
        new_base = NAME_RE.sub(lambda m: case_map(m.group(0)), base)
        if new_base == base:
            continue
        new_path = "/".join(p.split("/")[:-1] + [new_base])
        subprocess.run(["git", "mv", p, new_path], check=True)
        renames.append((base, new_base))
    return renames


def rewrite_files(step: str, extra=None):
    changed = 0
    for f in git_files():
        if excluded(f) or not os.path.isfile(f) or not is_text(f):
            continue
        with open(f, "rb") as fh:
            raw = fh.read()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        new = rewrite(text, f, step, extra)
        if new != text:
            with open(f, "wb") as fh:
                fh.write(new.encode("utf-8"))
            changed += 1
    print(f"{step}: rewrote {changed} files")


def report():
    hits = {}
    for f in git_files():
        if not os.path.isfile(f) or not is_text(f):
            continue
        try:
            text = open(f, encoding="utf-8").read()
        except UnicodeDecodeError:
            continue
        n = len(NAME_RE.findall(text))
        if n:
            hits[f] = n
    for f, n in sorted(hits.items(), key=lambda x: -x[1]):
        print(f"{n:6d}  {f}")
    print(f"{sum(hits.values())} matches in {len(hits)} files")


def main():
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "structure":
        renames = rename_paths()
        print(f"structure: renamed {len(renames)} paths")
        # File references to renamed files (icons, resources, scripts) follow the rename.
        extra = sorted({(o, n) for o, n in renames if "." in o}, key=lambda x: -len(x[0]))
        rewrite_files("structure", extra)
    elif step in ("identifiers", "strings"):
        rewrite_files(step)
    elif step == "report":
        report()
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
