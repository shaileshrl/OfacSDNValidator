# OFAC SDN List Validator

A small Python console app that downloads the OFAC SDN.CSV file, validates it, auto-corrects empty cells and non-ASCII characters, and routes the result to a `Processed` or `Failed` folder.

## Requirements

- Python 3.11+
- Install dependencies:

```
pip install -r requirements.txt
```

## Usage

From the project root:

```
python main.py
```

Cross-platform (Windows and macOS).

The app prints these milestone messages:

- `download complete`
- `performing validations`
- `validations complete`
- `file successfully processed` or `file validation failed`

Exit code is `0` on success and `1` on validation failure. Network/HTTP errors propagate as exceptions.

## Folders

- `Downloaded/` - working area where the freshly fetched `SDN.CSV` is written. Existing file is overwritten.
- `Processed/` - on success: the cleaned `SDN.CSV` plus `results.txt` (row count).
- `Failed/` - on failure: the original `SDN.CSV` plus `errors.log` (one line per problem with the offending CSV line number).

## Validation rules

A row is structurally valid if it has exactly 12 columns and the CSV is well-formed. Each cell is then cleaned: non-ASCII characters are stripped, and any cell that becomes empty (or was empty/whitespace) is replaced with `NODATA`. Cleaning never causes failure; only structural problems do.

The very last line of the file is tolerated when it is empty or contains a single invalid/special character (e.g. the OFAC `END OF FILE` trailer). It is dropped from the cleaned output without being reported as an error.

## Project structure

```
main.py            Entry point and orchestration
downloader.py      Streams SDN.CSV from OFAC, overwriting any existing file
validator.py       Row-level cleaning and structural validation
tests/             pytest suite
requirements.txt   Pinned minimum versions of runtime/test deps
```

## Tests

```
pytest
```
