#!/usr/bin/env python3
from sor.db import EventResultSelector


revoke, auth, _ = max(
    EventResultSelector().rows, key=lambda row: row[0] - row[1]
)

print(f"authentication_date: {auth}")
print(f"revocation_date: {revoke}")
print(f"days: {(revoke - auth).days}")
