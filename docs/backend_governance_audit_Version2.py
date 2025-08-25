"""
Audit logging helper.

Usage:
    audit("calendar_noarb", "detect", meta={"ccy":"EUR",...}, hash_payload=list_of_dicts)

hash_payload: Any JSON-serializable object; converted to canonical JSON and SHA256 hashed.
"""

from __future__ import annotations
import json, hashlib, sqlite3
from datetime import datetime, timezone
from typing import Any, Optional
from core.config import settings

def _conn():
    c = sqlite3.connect(settings.DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c

def _now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

def _canonical_hash(payload: Any) -> str:
    try:
        data = json.dumps(payload, sort_keys=True, separators=(",",":"))
    except Exception:
        data = str(payload)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()

def audit(component: str, action: str, meta: dict, hash_payload: Optional[Any] = None):
    h = _canonical_hash(hash_payload) if hash_payload is not None else None
    record = {
        "ts": _now(),
        "component": component,
        "action": action,
        "hash": h,
        "meta_json": json.dumps(meta, separators=(",",":"))
    }
    with _conn() as c, c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
              id INTEGER PRIMARY KEY,
              ts TEXT NOT NULL,
              component TEXT NOT NULL,
              entity_id INTEGER,
              action TEXT NOT NULL,
              hash TEXT,
              meta_json TEXT
            )
        """)
        c.execute("""
            INSERT INTO audit_log (ts,component,action,hash,meta_json)
            VALUES (:ts,:component,:action,:hash,:meta_json)
        """, record)