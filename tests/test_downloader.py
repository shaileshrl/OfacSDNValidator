from pathlib import Path

import downloader


class _FakeResponse:
    def __init__(self, chunks: list[bytes], status_code: int = 200):
        self._chunks = chunks
        self.status_code = status_code

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"status {self.status_code}")

    def iter_content(self, chunk_size: int):
        yield from self._chunks


def _patch_get(monkeypatch, response: _FakeResponse) -> list[dict]:
    calls: list[dict] = []

    def fake_get(url, stream, timeout):
        calls.append({"url": url, "stream": stream, "timeout": timeout})
        return response

    monkeypatch.setattr(downloader.requests, "get", fake_get)
    return calls


def test_download_writes_file(tmp_path: Path, monkeypatch):
    dest = tmp_path / "subdir" / "SDN.CSV"
    chunks = [b"hello,", b"world\n"]
    calls = _patch_get(monkeypatch, _FakeResponse(chunks))

    result = downloader.download_sdn("http://example/SDN.CSV", dest)

    assert result == dest
    assert dest.read_bytes() == b"hello,world\n"
    assert calls == [{"url": "http://example/SDN.CSV", "stream": True, "timeout": 60}]


def test_download_overwrites_existing_file(tmp_path: Path, monkeypatch):
    dest = tmp_path / "SDN.CSV"
    dest.write_bytes(b"OLD CONTENT")
    _patch_get(monkeypatch, _FakeResponse([b"NEW"]))

    downloader.download_sdn("http://example/SDN.CSV", dest)

    assert dest.read_bytes() == b"NEW"


def test_download_propagates_http_error(tmp_path: Path, monkeypatch):
    dest = tmp_path / "SDN.CSV"
    _patch_get(monkeypatch, _FakeResponse([], status_code=500))

    try:
        downloader.download_sdn("http://example/SDN.CSV", dest)
    except RuntimeError as exc:
        assert "500" in str(exc)
    else:
        raise AssertionError("expected RuntimeError")

    assert not dest.exists()
