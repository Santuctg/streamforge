"""v14.02 GitHub Atom fallback contract."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
s = (ROOT / "app/main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_GITHUB_ATOM_FALLBACK_V1402" in s
assert "releases.atom" in s
assert "releases/tags/v{candidate_version}" in s
# fallback only probes versions NEWER than the list latest
assert "candidate_key > latest_key" in s
print("PASS: v14.02 atom fallback contract")
