#!/usr/bin/env python3
"""Cache the published PDFs listed in the catalog for same-origin browser reading."""
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

from site_builder import ROOT, release_assets, research_studies


def main():
    for study in research_studies(ROOT):
        for edition in study["versions"]:
            for _, url, path in release_assets(study, edition):
                if path is None or (ROOT / path).is_file():
                    continue
                # Use the public download URL without repository credentials.
                with urlopen(url, timeout=60) as response:
                    data = response.read()
                if not data.startswith(b"%PDF-") or b"%%EOF" not in data[-1024:]:
                    raise ValueError(f"Expected a published PDF from {url}")
                dest = ROOT / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                with NamedTemporaryFile(dir=dest.parent, delete=False) as tmp:
                    tmp.write(data)
                Path(tmp.name).chmod(0o644)
                Path(tmp.name).replace(dest)
                print(f"Added {path}")


if __name__ == "__main__":
    main()
