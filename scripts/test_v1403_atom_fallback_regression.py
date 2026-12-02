"""v14.03 regression contract: atom fallback TypeError fix."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
s = (ROOT / "app/main.py").read_text(encoding="utf-8")
assert "STREAMFORGE_GITHUB_ATOM_FALLBACK_V1402" in s
# The bug: atom_versions is a list of strings; dict-style access crashed with
# TypeError (string indices must be integers), 500ing the Main Updates page.
assert 'item["version"] for item in atom_versions' not in s
assert "candidate_version not in atom_versions" in s
print("PASS: v14.03 atom fallback regression contract")
