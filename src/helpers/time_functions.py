import time
from datetime import UTC, datetime


def get_izoformat_timestamp() -> str:
    """
    Get the current timestamp.

    Returns:
        str: the current timestamp.

    """
    return datetime.now(UTC).isoformat(timespec="milliseconds") + "Z"


def get_unix_timestamp() -> str:
    return str(int(time.time() * 1000))
