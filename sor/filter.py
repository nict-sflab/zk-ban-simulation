from sor.common import Event
from sor.params import *

class SORFilter:
    def __call__(self, row: Event | None) -> bool:
        if row is None or not self.has_content_target(row):
            return False

        if PLATFORM == "tiktok":
            return bool(
                set(row.provision_decisions)
                & ACCOUNT_STOP_PROVISION_DECISIONS
            )

        return self.has_account_stop_or_suspend(row)

    def has_content_target(self, row: Event) -> bool:
        return bool(set(row.content_types) & CONTENT_TARGET_TYPES)

    def has_account_stop_or_suspend(self, row: Event) -> bool:
        return any(
            keyword in value
            for value in row.account_decisions
            for keyword in ACCOUNT_ACTION_KEYWORDS
        )

