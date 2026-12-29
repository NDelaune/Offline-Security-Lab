"""An in-memory fictional system. No network, subprocesses, credentials or user files."""
from dataclasses import dataclass
from hashlib import sha256
import json
import re

@dataclass(frozen=True)
class Controls:
    identity: bool = True
    ownership: bool = True
    validation: bool = True
    audit: bool = True
    recovery: bool = True

def profile(name):
    if name == "Learning baseline":
        return Controls(False, False, False, False, False)
    if name == "Hardened fixture":
        return Controls()
    raise ValueError("Unknown fixture")

class ToySystem:
    """Only built-in example users and records; never accepts an external target."""
    def __init__(self, controls):
        self.controls = controls
        self.records = {"A-001": ("store-a", 12), "B-001": ("store-b", 8)}
        self._events = []
        self._active = {"session-a": ("viewer", "store-a"), "session-admin": ("admin", "store-a")}
    def login_status(self, token):
        return token in self._active if self.controls.identity else True
    def revoke(self, token):
        self._active.pop(token, None)
    def get_record(self, token, record):
        if record not in self.records or token not in self._active:
            return None
        role, store = self._active[token]
        owner, qty = self.records[record]
        if self.controls.ownership and store != owner:
            return None
        return qty
    def change_record(self, token, record, amount):
        if token not in self._active or record not in self.records:
            return False
        role, store = self._active[token]
        owner, _ = self.records[record]
        if self.controls.ownership and (role != "admin" or store != owner):
            return False
        if not self.quantity_ok(amount):
            return False
        self.records[record] = (owner, amount)
        return True
    def quantity_ok(self, value):
        return type(value) is int and 0 <= value <= 100_000 if self.controls.validation else type(value) in (int, str)
    def sku_ok(self, value):
        return isinstance(value, str) and re.fullmatch(r"[A-Z]-[0-9]{3}", value) is not None if self.controls.validation else isinstance(value, str)
    def record_event(self, action, token):
        # Deliberately incomplete learning-baseline log, not a real secret sink.
        if self.controls.audit:
            self._events.append({"type": action, "seq": len(self._events) + 1, "actor": "fictional operator"})
    def events(self):
        return tuple(dict(event) for event in self._events)
    def snapshot(self):
        payload = json.dumps(self.records, sort_keys=True, separators=(",", ":"))
        return payload, sha256(payload.encode()).hexdigest()
    def restore(self, snapshot):
        payload, digest = snapshot
        if self.controls.recovery and sha256(payload.encode()).hexdigest() != digest:
            return False
        try:
            obj = json.loads(payload)
            if set(obj) != {"A-001", "B-001"}:
                return False
            if any(not isinstance(v, list) or len(v) != 2 or v[0] not in ("store-a","store-b") or type(v[1]) is not int for v in obj.values()):
                return False
            self.records = {k: tuple(v) for k, v in obj.items()}
            return True
        except (ValueError, TypeError):
            return False
