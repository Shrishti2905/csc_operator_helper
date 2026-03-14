from api_client import sync_logs
from database import get_unsynced, mark_synced


def sync_pending() -> None:
    rows = get_unsynced()
    if not rows:
        return

    if sync_logs(rows):
        for row in rows:
            row_id = row[0]
            print(f"Synced log id={row_id}")
            mark_synced(row_id)
