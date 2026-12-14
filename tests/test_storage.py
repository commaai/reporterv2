import pytest
from fsspec.implementations.memory import MemoryFileSystem

from reporterv2 import storage


class MkvFileSystem(MemoryFileSystem):
  protocol = "mkv"


@pytest.fixture
def mkv_store(monkeypatch):
  fs = MkvFileSystem()
  fs.store.clear()
  fs.pseudo_dirs.clear()
  fs.pseudo_dirs.append("")
  monkeypatch.setattr(storage, "_store", lambda timeout=30.0: (fs, "/root"))
  return fs


def test_mkv_empty_round_trip(mkv_store):
  storage.store_put("runs/a/diff.patch", "")
  assert mkv_store.cat_file("/root/runs/a/diff.patch") == b"\x00"
  assert storage.store_get("runs/a/diff.patch") == b""


@pytest.mark.parametrize("data", [b"diff --git a/x b/x\n", b"\x00\x00", b"0"])
def test_mkv_non_empty_unchanged(mkv_store, data):
  storage.store_put("runs/a/diff.patch", data)
  assert storage.store_get("runs/a/diff.patch") == data
