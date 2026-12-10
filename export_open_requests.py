"""Export open service requests from a paginated mock API to a CSV file."""

import csv
import sys

START_PATH = "/requests"
OUTPUT_FILE = "open_requests.csv"

# The mock API: each path maps to (HTTP status, JSON body).
MOCK_PAGES = {
    "/requests": (200, {
        "items": [
            {"id": "R1", "title": "Check meter", "status": "open"},
            {"id": "R2", "title": "Close ticket", "status": "closed"},
        ],
        "next": "/requests?page=2",
    }),
    "/requests?page=2": (200, {
        "items": [
            {"id": "R1", "title": "Updated title", "status": "open"},
            {"id": "R3", "title": "Review pump, then log", "status": "open"},
        ],
        "next": None,
    }),
}


def mock_get(path):
    """Mock GET request. Returns (status_code, json_body) for a path."""
    return MOCK_PAGES.get(path, (404, {"error": "not found"}))


class PageError(Exception):
    """Raised when a page does not return HTTP 200."""

    def __init__(self, path, status):
        super().__init__(f"{path} returned HTTP {status}")
        self.path = path
        self.status = status


def fetch_open_requests(get):
    """Read every page and return the open requests as (id, title) pairs.

    Duplicates are removed by id, keeping the first open one, in first-seen order.
    """
    titles_by_id = {}  # a dict remembers the order keys were added in
    path = START_PATH
    while path is not None:
        status, body = get(path)
        if status != 200:
            raise PageError(path, status)
        for item in body["items"]:
            if item["status"] == "open" and item["id"] not in titles_by_id:
                titles_by_id[item["id"]] = item["title"]
        path = body["next"]
    return list(titles_by_id.items())


def write_csv(rows, output_path):
    """Write the id,title rows to a CSV file."""
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["id", "title"])
        writer.writerows(rows)


def main(get=mock_get, output_path=OUTPUT_FILE):
    """Run the export. Returns the exit code: 0 on success, 1 on failure."""
    # Read ALL pages before opening the CSV, so a failed page
    # can never damage a CSV that already exists.
    try:
        rows = fetch_open_requests(get)
    except PageError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    write_csv(rows, output_path)
    print(f"Wrote {len(rows)} open requests to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
