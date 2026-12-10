#!/usr/bin/env python3
"""Build the public GitHub Pages directory with only website assets."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "_site"


def main():
    subprocess.run([sys.executable, str(ROOT / "scripts/build_projects.py")], check=True)
    OUTPUT.mkdir(exist_ok=True)
    for filename in ("index.html", "projects.html"):
        source = (ROOT / filename).read_text()
        if not (ROOT / "resume.pdf").is_file():
            source = re.sub(r'\s*<a href="resume\.pdf">Résumé</a>', "", source)
        (OUTPUT / filename).write_text(source)
    shutil.copy2(ROOT / "style.css", OUTPUT / "style.css")
    shutil.copytree(ROOT / "images", OUTPUT / "images", dirs_exist_ok=True)
    if (ROOT / "resume.pdf").is_file():
        shutil.copy2(ROOT / "resume.pdf", OUTPUT / "resume.pdf")
    (OUTPUT / ".nojekyll").touch()
    print("Public site assembled in _site/.")


if __name__ == "__main__":
    main()
