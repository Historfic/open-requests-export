# Open requests export

Reads a paginated mock `GET /requests` API and writes the open requests to `open_requests.csv`.

Needs Python 3 only. No packages to install.

## Run the script

```
python export_open_requests.py
```

Expected output: `Wrote 2 open requests to open_requests.csv`, and the file contains:

```
id,title
R1,Check meter
R3,"Review pump, then log"
```

## Run the checks

```
python -m unittest -v
```

Expected result: 2 tests, both `ok`.

| Test | What it checks |
| --- | --- |
| `test_writes_expected_csv` | The CSV has exactly the rows above: closed `R2` is left out, the duplicate `R1` keeps its first title, and order is first seen. |
| `test_page_2_returns_503` | When page 2 returns HTTP 503, the script reports `/requests?page=2` and `503`, returns a nonzero exit code, and an existing CSV is left unchanged. |

The tests write to a temporary folder, so they never touch a real `open_requests.csv`.

## How it works

- `mock_get(path)` is the mock API. It returns a status code and a JSON body for each path.
- The script starts at `/requests` and follows `next` until it is `null`.
- It keeps a record only if `status` is exactly `open`, and only the first open record for each `id`.
- All pages are read before the CSV is opened. If any page is not HTTP 200, the script prints the failing path and status, exits with code 1, and never opens the CSV.
