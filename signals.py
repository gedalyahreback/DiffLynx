"""Convert successful, complete watcher snapshots into neutral change events.

No network, credentials, notifications, or prospect records are handled here.
Call only after the crawler has determined that a scan completed successfully.
"""
from hashlib import sha256
import json

def build_signals(site, previous, current, *, complete=False):
    """Return stable, serializable events; failed scans and baselines emit none."""
    if not complete or previous is None:
        return []
    events = []
    for url in sorted(set(previous) | set(current)):
        old, new = previous.get(url), current.get(url)
        if old == new:
            continue
        kind = "page_added" if old is None else "page_removed" if new is None else "page_changed"
        identity = json.dumps([site, url, kind, old, new], separators=(",", ":"))
        events.append({"event_id": sha256(identity.encode()).hexdigest(),
                       "source_url": url, "site": site, "kind": kind,
                       "previous_hash": old, "current_hash": new,
                       "verification_status": "change_detected"})
    return events
