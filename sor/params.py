import os

PLATFORM = os.environ.get("PLATFORM", "twitch").lower()

VERSION = "light"

ANALYSIS_OUTPUT_FILE = f"{PLATFORM}_result.csv"
ANALYSIS_SUMMARY_FILE = f"{PLATFORM}_result_summary.csv"
AGGREGATION_OUTPUT_FILE = f"{PLATFORM}_daily_counts.csv"
ENFORCEMENT_OUTPUT_FILE = f"{PLATFORM}_enforcement.csv"
WORLD_OUTPUT_FILE = f"{PLATFORM}_world_t.csv"
WORLD_ENFORCEMENTS = {"twitch": 41843297 + 1217325, "tiktok": 118_618_399 + 22_226_542 + 3_728_628 + 147_716_518 + 23_875_879 + 3_215_411}

# https://safety.twitch.tv/s/article/H2-2025-Transparency-Report?language=en_US
# https://www.tiktok.com/safety/en/transparency/cg-report

ZIP_FOLDER = f"./dsa_data_{PLATFORM}"
CSV_FOLDER = f"./dsa_data_csv_{PLATFORM}"

ANALYSIS_START = "2025-04-01"
ANALYSIS_END = "2026-09-30"

PERIOD_UNIT = 1

ENCODING = "utf-8-sig"
BATCH_SIZE = 20000

DB_FILE = f"./{PLATFORM}.sqlite"
FILE_NAME = f"sor-{PLATFORM}-{{}}-light"

CSV_NAME_TEMPLATE =  f"{FILE_NAME}"
ZIP_NAME_FORMAT = f"{FILE_NAME}.zip"


# Date when the moderated content was originally created or posted.
AUTH_COL = "content_date"

# Date when the moderation action or revocation decision was applied.
REVOKE_COL = "application_date"

# Unique identifier of the SOR record.
ID_COL = "uuid"


# Decision about visibility of the content, such as removal or disabling.
VISIBILITY_COL = "decision_visibility"

# Decision about the user account, such as suspension or termination.
ACCOUNT_COL = "decision_account"

# Decision about the provision of the service, such as partial suspension.
PROVISION_COL = "decision_provision"

# Monetary decision, such as demonetization. This parser keeps it excluded.
MONETARY_COL = "decision_monetary"


# Type of content affected by the decision, such as text, image, video, or other.
CONTENT_TYPE_COL = "content_type"

# Free-text content type used when content_type is "other".
CONTENT_TYPE_OTHER_COL = "content_type_other"


# Decision columns that are collected but not used to build decision_text.
EXCLUDE_DECISION_COLS = (
)


# Columns describing the alleged violation or legal/policy basis.
VIOLATION_COLS = (
    "category",
    "category_specification",
    "illegal_content_legal_ground",
    "illegal_content_explanation",
    "incompatible_content_ground",
    "incompatible_content_explanation",
)


# Visibility decisions that mean the content itself was removed or disabled.
CONTENT_REVOCATION_DECISIONS = {
    "DECISION_VISIBILITY_CONTENT_REMOVED",
    "DECISION_VISIBILITY_CONTENT_DISABLED",
}


# Provision decisions that mean service provision was partially stopped.
ACCOUNT_STOP_PROVISION_DECISIONS = {
    "DECISION_PROVISION_PARTIAL_SUSPENSION",
}


# Keywords that indicate an account-level enforcement action.
ACCOUNT_ACTION_KEYWORDS = (
    "ACCOUNT_SUSPEND",
    "ACCOUNT_SUSPENDED",
    "ACCOUNT_SUSPENSION",
    "ACCOUNT_TERMINATE",
    "ACCOUNT_TERMINATED",
    "ACCOUNT_TERMINATION",
    "ACCOUNT_DISABLE",
    "ACCOUNT_DISABLED",
    "ACCOUNT_DEACTIVATE",
    "ACCOUNT_DEACTIVATED",
    "ACCOUNT_DELETE",
    "ACCOUNT_DELETED",
    "ACCOUNT_REMOVE",
    "ACCOUNT_REMOVED",
    "ACCOUNT_BLOCK",
    "ACCOUNT_BLOCKED",
)


# Values treated as empty or missing in SOR fields.
NULL_LIKE = {"", "[]", "null", "none", "nan", "na", "n/a", "undefined"}

CONTENT_TARGET_TYPES = {
    "CONTENT_TYPE_TEXT",
    "CONTENT_TYPE_VIDEO",
    "CONTENT_TYPE_IMAGE",
    "CONTENT_TYPE_AUDIO",
}
