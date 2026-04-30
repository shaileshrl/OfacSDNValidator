from pathlib import Path

import requests

CHUNK_SIZE = 64 * 1024


def download_sdn(url: str, dest: Path) -> Path:
    """Download URL to dest, overwriting if it exists. Returns dest."""
    if dest.exists():
        dest.unlink()
    dest.parent.mkdir(parents=True, exist_ok=True)

    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()
        with dest.open("wb") as fh:
            for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                if chunk:
                    fh.write(chunk)

    return dest
