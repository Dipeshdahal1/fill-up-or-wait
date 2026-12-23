"""Rebuild the price files in data/ from the public lykmapipo/US-Gas-Prices history.

columbus_gas.csv is the city we forecast. midwest_gas.csv has every metro in 11
Midwest states, which the model also learns from.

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
DATA = Path(__file__).resolve().parents[1] / "data"
NO_WINDOW = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}  # for the evening update
MIDWEST = {"OH", "IN", "KY", "MI", "IL", "WI", "MO", "MN", "IA", "PA", "WV"}


def git(repo, *args, **kwargs):
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, capture_output=True, **NO_WINDOW, **kwargs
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


def midwest_prices(text):
    """Yield (state, metro, price) for each Midwest metro in one daily file."""
    for row in csv.DictReader(io.StringIO(text)):
        state, price = row.get("State-Abbreviation"), row["Regular"].strip().lstrip("$")
        if state in MIDWEST and price and float(price) > 0:
            yield state, row["Metro-Name"].strip(), float(price)


def save(name, header, rows):
    DATA.mkdir(exist_ok=True)
    with (DATA / name).open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"Saved {len(rows)} rows to data/{name}")


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as repo:
        print("Downloading the price history...")
        subprocess.run(["git", "clone", "--quiet", "--no-checkout", SOURCE, repo],
                       check=True, **NO_WINDOW)
        blobs = latest_versions(repo)
        request = "".join(f"{blob}\n" for blob in blobs.values()).encode()
        output = git(repo, "cat-file", "--batch", input=request)

    rows, position = [], 0
    for path in blobs:
        end = output.index(b"\n", position)
        size = int(output[position:end].split()[2])
        text = output[end + 1:end + 1 + size].decode("utf-8-sig")
        position = end + 2 + size
        rows += [(Path(path).stem, *found) for found in midwest_prices(text)]

    rows.sort()
    columbus = [(day, price) for day, state, metro, price in rows if (state, metro) == ("OH", "Columbus")]
    save("columbus_gas.csv", ["date", "regular_usd_per_gallon"], columbus)
    save("midwest_gas.csv", ["date", "state", "metro", "regular_usd_per_gallon"], rows)


if __name__ == "__main__":
    main()
