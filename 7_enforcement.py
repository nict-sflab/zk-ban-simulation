#!/usr/bin/env python3

import csv
from datetime import date
from io import BytesIO, TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

from sor.common import PeriodRange
from sor.db import EventResultSelector
from sor.files import CSVFilesStream
from sor.params import (
    ENFORCEMENT_OUTPUT_FILE, ID_COL, PLATFORM,
    ZIP_FOLDER, ZIP_NAME_FORMAT,
)


def zip_rows(path):
    with ZipFile(path) as archive:
        for name in archive.namelist():
            if name.endswith(".zip"):
                yield from zip_rows(BytesIO(archive.read(name)))
            elif name.endswith(".csv"):
                with archive.open(name) as f:
                    yield from csv.DictReader(TextIOWrapper(f, encoding="utf-8-sig", newline=""))


def source_rows(period):
    for day in period.range():
        files = list(CSVFilesStream(PeriodRange(day, day)).files())
        if files:
            for file in files:
                with file.path().open(encoding="utf-8-sig", newline="") as f:
                    yield from csv.DictReader(f)
        else:
            path = Path(ZIP_FOLDER) / ZIP_NAME_FORMAT.format(day.isoformat())
            if path.is_file():
                yield from zip_rows(path)
            else:
                raise FileNotFoundError(f"Missing DSA data: {day}")


period = PeriodRange(date(2025, 7, 1), date(2025, 12, 31))
if PLATFORM != "twitch":
    count = sum(
        count for revoke, _, count in EventResultSelector().rows
        if period.contains(revoke)
    )
else:
    uuids = set()

    for row in source_rows(period):
        if row[ID_COL]:
            uuids.add(row[ID_COL])
    count = len(uuids)

if not count:
    raise ValueError(f"No EU actions found for {PLATFORM} in {period.start} - {period.end}")

with open(ENFORCEMENT_OUTPUT_FILE, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["period_start", "period_end", "count"])
    writer.writerow([period.start, period.end, count])

date_type = "revocation dates" if PLATFORM != "twitch" else "folder dates"
print(f"Period ({date_type}, inclusive): {period.start} - {period.end}")
label = "Suspensions" if PLATFORM == "tiktok" else "Enforcements"
print(f"{label}: {count:,}")
print(f"wrote: {ENFORCEMENT_OUTPUT_FILE}")
