"""Refresh the Aube source archive when mise updates its release pin."""

import hashlib
import re
import tomllib
import urllib.request
from pathlib import Path

config = tomllib.loads(Path("mise.toml").read_text())
version = config["tasks"]["aube:version"]["tools"]["github:aubepkg/aube"]
if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
    raise SystemExit(f"Expected a stable Aube release, got {version!r}")

formula = Path("Formula/aube.rb")
source = formula.read_text()
base = "https://github.com/aubepkg/aube/archive/refs/tags/v"
url = f"{base}{version}.tar.gz"
pattern = rf'^  url "({re.escape(base)}[0-9.]+\.tar\.gz)"\n  sha256 "[a-f0-9]{{64}}"$'
current = re.search(pattern, source, re.MULTILINE)
if not current:
    raise SystemExit("Could not locate the Aube archive and checksum")
if current[1] != url:
    with urllib.request.urlopen(url, timeout=60) as archive:
        digest = hashlib.file_digest(archive, "sha256").hexdigest()
    formula.write_text(source[:current.start()] + f'  url "{url}"\n  sha256 "{digest}"' + source[current.end():])
