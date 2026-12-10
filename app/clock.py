from datetime import datetime, timezone

# Returns the current timestamp in UTC.
def utc_now() -> datetime:
    return datetime.now(timezone.utc)