"""Channel No. global ordering contract (source-level; local Python lacks app deps)."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")

def test_contract():
    models = read("app/models.py")
    assert "channel_no: Mapped[Optional[int]]" in models
    ordering = read("app/playlist_ordering.py")
    assert "def channel_number(" in ordering
    assert "def ordered_globally(" in ordering
    assert "channel_no" in ordering
    print("PASS: channel no contract")


if __name__ == "__main__":
    test_contract()
