"""Builds Adraxz and prepares everything to share it.

    python build.py "what changed"

1. Builds %LOCALAPPDATA%\\Adraxz-build\\dist\\Adraxz with PyInstaller. Adraxz.exe is only launcher.py; Adraxz's own
   code goes next to it as _internal\\adraxz_core.py, so updates stay small.
2. Fills github-updates\\ (manifest.json + files\\): commit and push that folder to your
   GitHub repository and every Adraxz with the update button can update itself.
3. Makes Adraxz.zip for friends (with your Client ID from packaging\\adraxz-config.json) and
   release\\Adraxz-<version>.zip for the public GitHub page (without it).

Raise VERSION in app.py before building an update, or Adraxz will call it the same version.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))


def long(p):
    """Windows' long-path form, so deep folders past 260 characters still work."""
    p = os.path.abspath(p)
    return p if p.startswith("\\\\?\\") else "\\\\?\\" + p


# built outside OneDrive: syncing locks files while PyInstaller replaces them
OUT = os.path.join(os.environ.get("LOCALAPPDATA", HERE), "Adraxz-build", "dist")
DIST = long(os.path.join(OUT, "Adraxz"))
REPO = long(os.path.join(HERE, "github-updates"))
NEVER_SHIP = {"adraxz-config.json", "READ ME FIRST.txt"}  # each copy's own, not part of updates


def imports(path):
    import ast
    names = set()
    for n in ast.walk(ast.parse(open(path, encoding="utf-8").read())):
        if isinstance(n, ast.Import):
            names |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            names.add(n.module)
    return names


def check_imports():
    """app.py may only use modules the exe already carries (listed in launcher.py)."""
    dotnet = ("System", "Microsoft", "AdraxzNative")  # .NET, loaded through clr at run time
    have = imports(os.path.join(HERE, "launcher.py")) | set(sys.builtin_module_names)
    have |= {n.split(".")[0] for n in have}
    missing = sorted(m for m in imports(os.path.join(HERE, "app.py"))
                     if m.split(".")[0] not in dotnet and m not in have and m.split(".")[0] not in have)
    if missing:
        sys.exit(f"app.py imports {missing}: add them to launcher.py (that changes the exe, a bigger update)")


def build():
    check_imports()
    os.environ["PYTHONHASHSEED"] = "1"  # same input, same bytes
    os.environ["SOURCE_DATE_EPOCH"] = "1767225600"  # fixed timestamps (2026-01-01)
    work = tempfile.mkdtemp(prefix="adraxz-build-")
    try:
        shutil.copy(os.path.join(HERE, "app.py"), os.path.join(work, "adraxz_core.py"))
        subprocess.run([
            sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--windowed", "--onedir",
            "--name", "Adraxz", "--icon", os.path.join(HERE, "packaging", "adraxz.ico"),
            "--add-data", f"{os.path.join(HERE, 'ui')};ui",
            "--add-data", f"{os.path.join(work, 'adraxz_core.py')};.",
            "--workpath", os.path.join(work, "build"), "--specpath", work,
            "--distpath", OUT,
            os.path.join(HERE, "launcher.py"),
        ], check=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def make_update(notes):
    ver = version()
    files_dir = os.path.join(REPO, "files")
    manifest, changed = {}, 0
    for folder, _, names in os.walk(DIST):
        for name in names:
            src = os.path.join(folder, name)
            rel = os.path.relpath(src, DIST).replace(os.sep, "/")
            if rel in NEVER_SHIP or "__pycache__" in rel:
                continue
            manifest[rel] = {"size": os.path.getsize(src), "sha256": sha256(src)}
            dst = os.path.join(files_dir, *rel.split("/"))
            if not os.path.exists(dst) or sha256(dst) != manifest[rel]["sha256"]:
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                changed += 1
    # files that are no longer part of Adraxz
    for folder, _, names in os.walk(files_dir):
        for name in names:
            p = os.path.join(folder, name)
            if os.path.relpath(p, files_dir).replace(os.sep, "/") not in manifest:
                os.remove(p)
    with open(os.path.join(REPO, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"version": ver, "notes": notes, "files": manifest}, f, indent=1)
    readme = os.path.join(REPO, "README.md")
    if not os.path.exists(readme):
        with open(readme, "w", encoding="utf-8") as f:
            f.write("# Adraxz updates\n\nAdraxz downloads its updates from here. Made by build.py; don't edit by hand.\n")
    print(f"github-updates: version {ver}, {changed} changed file(s) of {len(manifest)}")


def version():
    return re.search(r'^VERSION = "([^"]+)"', open(os.path.join(HERE, "app.py"), encoding="utf-8").read(), re.M).group(1)


def make_zip(out, extras_dir):
    """The built Adraxz plus the files in extras_dir (READ ME FIRST, and for friends your Client ID)."""
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, _, names in os.walk(DIST):
            for name in names:
                p = os.path.join(folder, name)
                z.write(p, os.path.join("Adraxz", os.path.relpath(p, DIST)))
        for extra in NEVER_SHIP:
            p = os.path.join(extras_dir, extra)
            if os.path.exists(p):
                z.write(p, os.path.join("Adraxz", extra))
    print(f"{os.path.basename(out)}: {os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    build()
    make_update(" ".join(sys.argv[1:]))
    make_zip(os.path.join(HERE, "Adraxz.zip"), os.path.join(HERE, "packaging"))  # for friends: has your Client ID
    os.makedirs(os.path.join(HERE, "release"), exist_ok=True)
    make_zip(os.path.join(HERE, "release", f"Adraxz-{version()}.zip"), os.path.join(HERE, "packaging", "public"))  # for GitHub
