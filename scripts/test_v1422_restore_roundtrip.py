#!/usr/bin/env python3
"""v14.22: full Main Server backup -> restore round-trip.

Verifies the disaster-recovery path end to end:
  1. _archive() builds a real tar.gz from a live SQLite DB + logo assets.
  2. _validate_main_restore_archive() accepts that archive (the same validator
     all three web restore entry points share).
  3. Extracting the archive reproduces the original DB bytes and logo files.
  4. prepare_restore_archive() decrypts an encrypted copy in place, then the
     decrypted archive still validates.
  5. Negative cases: path traversal, unexpected file, symlink, missing
     required file are all rejected.

Run with venv315 Python (needs hashlib.scrypt + app.main import).
"""
from __future__ import annotations

import hashlib
import io
import os
import sqlite3
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

d = Path(tempfile.mkdtemp(prefix="sf-v1422-restore-"))

# --- environment for a self-contained Main instance ---------------------------
db_path = d / "streamforge.db"
logo_root = d / "logo"
node_logo_root = d / "node-logo"
for root in (logo_root, node_logo_root):
    root.mkdir(parents=True, exist_ok=True)
(logo_root / "main.png").write_bytes(b"\x89PNG\r\n\x1a\n" + os.urandom(64))
(node_logo_root / "node.png").write_bytes(b"\x89PNG\r\n\x1a\n" + os.urandom(64))

os.environ.update(
    STREAMFORGE_DATABASE_PATH=str(db_path),
    STREAMFORGE_DATABASE_URL=f"sqlite:///{db_path}",
    STREAMFORGE_LOGO_ROOT=str(logo_root),
    STREAMFORGE_NODE_LOGO_ROOT=str(node_logo_root),
    STREAMFORGE_HLS_ROOT=str(d / "hls"),
    STREAMFORGE_PANEL_LOGIN_GUARD_DB=str(d / "guard.sqlite3"),
    STREAMFORGE_PANEL_VAULT_GUARD_DB=str(d / "vault.sqlite3"),
    STREAMFORGE_SECRET_KEY="x" * 64,
    STREAMFORGE_ADMIN_USER="admin",
    STREAMFORGE_ADMIN_PASSWORD="Env-Seed-Only-Pass1",
)

# Build a real SQLite DB with known content.
conn = sqlite3.connect(db_path)
conn.execute("CREATE TABLE marker (k TEXT PRIMARY KEY, v TEXT)")
conn.execute("INSERT INTO marker VALUES ('restore-probe', 'roundtrip-ok')")
conn.commit()
conn.close()
db_bytes = db_path.read_bytes()
db_sha = hashlib.sha256(db_bytes).hexdigest()

from app import backup_manager as bm  # noqa: E402
import app.main as m  # noqa: E402

m.metrics_history.path = Path(d) / "metrics-history.jsonl"
bm.ARCHIVE_ROOT = d / "backups"
bm.ARCHIVE_ROOT.mkdir(parents=True, exist_ok=True)
# macOS test sandbox: /var/lib/streamforge needs root; keep the encryption
# key file inside the temp dir (on the server install.sh creates the real one).
bm.BACKUP_ENCRYPTION_FILE = d / "backup-encryption.json"
bm.BACKUP_SECRET_KEY = d / "backups" / "secret.key"

# --- 1. create a real backup --------------------------------------------------
archive = bm._archive()
assert archive.is_file() and archive.stat().st_size > 0, "archive not created"
print(f"[1] archive created: {archive.name} ({archive.stat().st_size} bytes)")

# --- 2. the shared validator accepts it ---------------------------------------
found = m._validate_main_restore_archive(archive)
assert "var/lib/streamforge/streamforge.db" in found, f"db missing from found: {found}"
assert "BACKUP-MANIFEST.txt" in found, f"manifest missing: {found}"
assert "streamforge-assets/ASSET-MANIFEST.json" in found, f"asset manifest missing: {found}"
print(f"[2] validator accepted archive; found {len(found)} files")

# --- 3. extract and compare bytes ---------------------------------------------
extract_dir = d / "extracted"
extract_dir.mkdir()
with tarfile.open(archive, "r:gz") as tar:
    tar.extractall(extract_dir)
restored_db = extract_dir / "var/lib/streamforge/streamforge.db"
assert restored_db.is_file(), "restored DB missing"
assert hashlib.sha256(restored_db.read_bytes()).hexdigest() == db_sha, "restored DB bytes differ"
restored_logo = extract_dir / "streamforge-assets/main-logo/main.png"
assert restored_logo.is_file(), "restored logo missing"
assert restored_logo.read_bytes() == (logo_root / "main.png").read_bytes(), "logo bytes differ"
# DB content probe
probe = sqlite3.connect(restored_db)
row = probe.execute("SELECT v FROM marker WHERE k='restore-probe'").fetchone()
probe.close()
assert row and row[0] == "roundtrip-ok", f"restored DB content wrong: {row}"
print("[3] extracted DB + logo byte-identical; SQLite content probe OK")

# --- 4. encrypted round-trip ---------------------------------------------------
from app import backup_crypto as crypto  # noqa: E402

bm.save_backup_encryption_passphrase("a long backup passphrase")
assert bm.backup_encryption_enabled()
enc_copy = d / "enc.tar.gz"
crypto.encrypt_file(archive, enc_copy, "a long backup passphrase")
assert crypto.is_encrypted_backup(enc_copy)
staged = d / "staged.tar.gz"
staged.write_bytes(enc_copy.read_bytes())
assert bm.prepare_restore_archive(staged) is True, "prepare_restore_archive did not decrypt"
assert not crypto.is_encrypted_backup(staged), "staged archive still encrypted"
found2 = m._validate_main_restore_archive(staged)
assert found2 == found, f"decrypted archive members differ: {found2 ^ found}"
print("[4] encrypted backup decrypted in place and still validates")
bm.clear_backup_encryption_passphrase()

# --- 5. negative cases ---------------------------------------------------------
def expect_reject(blob: bytes, label: str) -> None:
    bad = d / "bad.tar.gz"
    bad.write_bytes(blob)
    try:
        m._validate_main_restore_archive(bad)
    except ValueError as exc:
        print(f"[5] rejected ({label}): {exc}")
        return
    raise AssertionError(f"validator accepted a bad archive: {label}")

# path traversal
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tar:
    info = tarfile.TarInfo(name="../etc/passwd")
    info.size = 4
    tar.addfile(info, io.BytesIO(b"evil"))
expect_reject(buf.getvalue(), "path traversal")

# unexpected file
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tar:
    info = tarfile.TarInfo(name="var/lib/streamforge/streamforge.db")
    info.size = 4
    tar.addfile(info, io.BytesIO(b"data"))
    info2 = tarfile.TarInfo(name="etc/shadow")
    info2.size = 4
    tar.addfile(info2, io.BytesIO(b"evil"))
expect_reject(buf.getvalue(), "unexpected file")

# symlink
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tar:
    info = tarfile.TarInfo(name="var/lib/streamforge/streamforge.db")
    info.size = 4
    tar.addfile(info, io.BytesIO(b"data"))
    info2 = tarfile.TarInfo(name="BACKUP-MANIFEST.txt")
    info2.size = 4
    tar.addfile(info2, io.BytesIO(b"mani"))
    link = tarfile.TarInfo(name="link")
    link.type = tarfile.SYMTYPE
    link.linkname = "/etc/passwd"
    tar.addfile(link)
expect_reject(buf.getvalue(), "symlink")

# missing required file (manifest present, db missing)
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tar:
    info = tarfile.TarInfo(name="BACKUP-MANIFEST.txt")
    info.size = 4
    tar.addfile(info, io.BytesIO(b"mani"))
expect_reject(buf.getvalue(), "missing required db")

print("PASS: v14.22 backup -> restore round-trip verified (create, validate, extract, encrypt/decrypt, 4 negative cases)")
