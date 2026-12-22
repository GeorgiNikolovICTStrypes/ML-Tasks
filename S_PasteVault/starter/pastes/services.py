"""Business operation boundaries: implement atomically, not in the API layer."""
from datetime import date
from .models import Paste

def create_paste(*, author, payload: dict) -> Paste:
    """Create a paste and one audit event in the SAME transaction."""
    raise NotImplementedError('Candidate: create paste and exactly one audit event')

def update_paste(*, paste: Paste, actor, changes: dict) -> Paste:
    """Require ownership; validate expiration and rejected system fields."""
    raise NotImplementedError('Candidate: update paste and audit atomically')

def delete_paste(*, paste: Paste, actor) -> None:
    """Retain the UUID in audit history after the paste is deleted."""
    raise NotImplementedError('Candidate: delete paste and audit atomically')

def daily_activity(*, user, from_date: date, to_date: date) -> list[dict]:
    """SQL aggregation with explicit zero days; no per-day DB query."""
    raise NotImplementedError('Candidate: aggregate activity per UTC date')
