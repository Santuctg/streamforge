"""Channel No. global ordering contract (source-level + behavioral runtime checks)."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace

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


def load_ordering():
    spec = importlib.util.spec_from_file_location("playlist_ordering", ROOT / "app/playlist_ordering.py")
    ordering = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ordering)
    return ordering


def make_channel(ordering, channel_id, name, channel_no, category):
    return SimpleNamespace(
        id=channel_id,
        name=name,
        category=category,
        categories=[],
        channel_no=channel_no,
    )


def test_behavior():
    ordering = load_ordering()

    # channel_number: valid ints pass through; invalid/empty/non-positive go to the sentinel.
    assert ordering.channel_number(SimpleNamespace(channel_no=1)) == 1
    assert ordering.channel_number(SimpleNamespace(channel_no="7")) == 7
    for value in (None, "", "bad", 0, -3):
        assert ordering.channel_number(SimpleNamespace(channel_no=value)) == ordering.CHANNEL_NO_SENTINEL, value

    news = SimpleNamespace(id=1, name="News", sort_order=10)
    sports = SimpleNamespace(id=2, name="Sports", sort_order=20)

    # Deliberately shuffled: global category sort order, then channel_no, then
    # lowercased name, then id. Unnumbered channels sort last inside their group.
    channels = [
        make_channel(ordering, 10, "News Ten", 2, news),
        make_channel(ordering, 20, "Sports Two", 5, sports),
        make_channel(ordering, 12, "Unnumbered", None, news),
        make_channel(ordering, 21, "Sports One", 3, sports),
        make_channel(ordering, 11, "News One", 1, news),
        make_channel(ordering, 22, "sports no-num", None, sports),
        make_channel(ordering, 13, "Also Zero", 0, news),
        make_channel(ordering, 15, "dup", 3, news),
        make_channel(ordering, 14, "AAA", 1, news),
        make_channel(ordering, 16, "DUP", 3, news),
    ]

    ordered = ordering.ordered_globally(channels)
    # News (category sort_order 10) forms the first group; Sports (20) the second.
    assert ordered[0].category.id == 1
    assert ordered[-1].category.id == 2
    assert [channel.id for channel in ordered] == [14, 11, 10, 15, 16, 13, 12, 21, 20, 22]
    # Reversing the input must produce byte-for-byte identical output.
    assert [channel.id for channel in ordering.ordered_globally(list(reversed(channels)))] == [
        channel.id for channel in ordered
    ]
    print("PASS: channel no behavior contract")


if __name__ == "__main__":
    test_contract()
    test_behavior()
