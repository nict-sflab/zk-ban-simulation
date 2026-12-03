#!/usr/bin/env xonsh
import sys
sys.path.insert(0, "")

from sor.common import PeriodRange
from sor.files import SorFileStream
from sor.params import ZIP_FOLDER, ZIP_NAME_FORMAT

start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
results = []

print("=== SHA-1 Verification Started ===", flush=True)

for i, file in enumerate(SorFileStream(ZIP_FOLDER, ZIP_NAME_FORMAT, PeriodRange()).files(), 1):
    if i < start:
        continue

    sleep 2

    path = file.path()
    url = f"https://transparency.dsa.ec.europa.eu/explore-data/download/{file.name()}.sha1"

    print(f"[{i}] Checking: {path}", flush=True)

    if not path.exists():
        status = "MISSING"
    else:
        expected = $(curl -fsSL @(url)).split()
        actual = $(sha1sum @(path)).split()

        if not expected or not actual:
            status = "ERROR"
        elif expected[0].lower() == actual[0].lower():
            status = "OK"
        else:
            status = "NG"

    results.append((status, path))

    ok = sum(s == "OK" for s, _ in results)
    print(f"[{i}] {status}: {path}", flush=True)
    print(f"Progress: {len(results)} checked, {ok} OK, {len(results) - ok} Failed\n", flush=True)

print("\n=== SHA-1 Verification Results ===")
for status, path in results:
    print(f"{status}: {path}")

ok = sum(status == "OK" for status, _ in results)
print(f"\nTotal: {len(results)}, OK: {ok}, Failed: {len(results) - ok}")

if ok != len(results):
    sys.exit(1)
