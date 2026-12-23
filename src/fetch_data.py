"""Rebuild data/columbus_gas.csv from the public lykmapipo/US-Gas-Prices history.

Run from the project folder: python -m src.fetch_data
Needs git. The prices are AAA's, so check their terms before reusing them.
"""

import csv
import io
import subprocess
import tempfile
from pathlib import Path

SOURCE = "https://github.com/lykmapipo/US-Gas-Prices.git"
FOLDER = "data/metro-daily-averages"
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "columbus_gas.csv"


def git(repo, *args, **kwargs):
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, capture_output=True, **kwargs
    ).stdout


def latest_versions(repo):
    """Map each daily file to its newest contents, including files later removed."""
    log = git(repo, "log", "--no-renames", "--diff-filter=AM", "--format=",
              "--raw", "--no-abbrev", "--", FOLDER).decode()
    blobs = {}
    for line in log.splitlines():  # newest commit first
        meta, path = line.split("\t")
        blobs.setdefault(path, meta.split()[3])
    return blobs


def columbus_price(text):
    for row in csv.DictReader(io.StringIO(text)):
        if row.get("State-Abbreviation") == "OH" and row["Metro-Name"].strip() == "Columbus":
            return row["Regular"].strip().lstrip("$")
    return None


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as repo:
        print("Downloading the price history...")
        subprocess.run(["git", "clone", "--quiet", "--no-checkout", SOURCE, repo], check=True)
        blobs = latest_versions(repo)
        request = "".join(f"{blob}\n" for blob in blobs.values()).encode()
        output = git(repo, "cat-file", "--batch", input=request)

    prices, position = {}, 0
    for path in blobs:
        end = output.index(b"\n", position)
        size = int(output[position:end].split()[2])
        text = output[end + 1:end + 1 + size].decode("utf-8-sig")
        position = end + 2 + size
        price = columbus_price(text)
        if price:
            prices[Path(path).stem] = float(price)

    OUTPUT.parent.mkdir(exist_ok=True)
    with OUTPUT.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["date", "regular_usd_per_gallon"])
        writer.writerows(sorted(prices.items()))
    print(f"Saved {len(prices)} days to {OUTPUT}")


if __name__ == "__main__":
    main()
