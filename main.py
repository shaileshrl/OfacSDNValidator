import sys
from pathlib import Path

from downloader import download_sdn
from validator import validate_and_clean

SDN_URL = "https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV"
ROOT = Path(__file__).parent
DOWNLOADED = ROOT / "Downloaded"
PROCESSED = ROOT / "Processed"
FAILED = ROOT / "Failed"
FILE_NAME = "SDN.CSV"
CLEANED_TMP_NAME = "SDN.cleaned.csv"


def main() -> int:
    for folder in (DOWNLOADED, PROCESSED, FAILED):
        folder.mkdir(parents=True, exist_ok=True)

    downloaded = download_sdn(SDN_URL, DOWNLOADED / FILE_NAME)
    print("download complete")

    print("performing validations")
    cleaned_tmp = DOWNLOADED / CLEANED_TMP_NAME
    rows, errors = validate_and_clean(downloaded, cleaned_tmp)
    print("validations complete")

    if errors:
        target = FAILED / FILE_NAME
        target.unlink(missing_ok=True)
        downloaded.replace(target)
        cleaned_tmp.unlink(missing_ok=True)
        (FAILED / "errors.log").write_text("\n".join(errors) + "\n", encoding="utf-8")
        print("file validation failed")
        return 1

    target = PROCESSED / FILE_NAME
    target.unlink(missing_ok=True)
    cleaned_tmp.replace(target)
    downloaded.unlink(missing_ok=True)
    (PROCESSED / "results.txt").write_text(f"Rows processed: {rows}\n", encoding="utf-8")
    print("file successfully processed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
