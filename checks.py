"""Independent fixed defensive checks. Each check gets a fresh fictional target."""
from dataclasses import dataclass
from training_target import ToySystem, profile

@dataclass(frozen=True)
class Check:
    role: str
    title: str
    expected: object
    run: object
    lesson: str

def revoked(t):
    t.revoke("session-a")
    return t.login_status("session-a")
def audit_count(t):
    t.record_event("read","fictional-token")
    return len(t.events())
def audit_no_secret(t):
    t.record_event("read","fictional-token")
    return "fictional-token" not in str(t.events())
def audit_order(t):
    t.record_event("read","fake"); t.record_event("write","fake")
    return [x["seq"] for x in t.events()]
def audit_copy(t):
    t.record_event("read","fake")
    e=t.events()
    if not e:
        return False
    e[0]["type"]="changed"
    return t.events()[0]["type"] == "read"
def restored(t):
    snap=t.snapshot()
    t.change_record("session-admin","A-001",99)
    return t.restore(snap) and t.get_record("session-admin","A-001")==12
def tampered(t):
    data,digest=t.snapshot()
    return t.restore((data.replace("12","13",1),digest))
def failed_restore_preserves(t):
    before=t.snapshot()
    data,digest=before
    t.restore((data.replace("12","13",1),digest))
    return t.snapshot()==before
def invalid_snapshot(t):
    return t.restore(("not a snapshot","wrong"))

ROLES=("Identity", "Permissions", "Input validation", "Audit integrity", "Recovery")
COLORS={"Identity":"#38bdf8","Permissions":"#a78bfa","Input validation":"#fbbf24","Audit integrity":"#fb7185","Recovery":"#34d399"}

CHECKS=(
    Check("Identity","Known session allowed",True,lambda t:t.login_status("session-a"),"Keep legitimate access working."),
    Check("Identity","Unknown session denied",False,lambda t:t.login_status("unknown"),"Unknown identity must not be trusted."),
    Check("Identity","Revoked session denied",False,revoked,"Revocation must take effect."),
    Check("Identity","Empty session denied",False,lambda t:t.login_status(""),"An absent session is not a credential."),
    Check("Permissions","Own record visible",12,lambda t:t.get_record("session-a","A-001"),"Authorized reads should work."),
    Check("Permissions","Other store hidden",None,lambda t:t.get_record("session-a","B-001"),"Keep business workspaces isolated."),
    Check("Permissions","Viewer cannot edit",False,lambda t:t.change_record("session-a","A-001",19),"Read and write privileges differ."),
    Check("Permissions","Admin can edit own record",True,lambda t:t.change_record("session-admin","A-001",19),"Authorized changes must still work."),
    Check("Input validation","Valid nonnegative quantity",True,lambda t:t.quantity_ok(12),"Validate types and allowed ranges."),
    Check("Input validation","Negative quantity rejected",False,lambda t:t.quantity_ok(-1),"Reject invalid business values."),
    Check("Input validation","Text quantity rejected",False,lambda t:t.quantity_ok("12 units"),"Reject ambiguity rather than guessing."),
    Check("Input validation","Invalid item ID rejected",False,lambda t:t.sku_ok("not-an-item"),"Use explicit identifier formats."),
    Check("Audit integrity","Event recorded",1,audit_count,"A meaningful action should leave evidence."),
    Check("Audit integrity","No secret text in log",True,audit_no_secret,"Audit logs need not contain credentials."),
    Check("Audit integrity","Event order preserved",[1,2],audit_order,"Ordered evidence aids review."),
    Check("Audit integrity","Read-only audit snapshots",True,audit_copy,"Copies must not alter stored records."),
    Check("Recovery","Known snapshot restored",True,restored,"Verify restoration, not just saving."),
    Check("Recovery","Changed snapshot rejected",False,tampered,"Check snapshot integrity before applying."),
    Check("Recovery","Failed restore preserves state",True,failed_restore_preserves,"Fail without damaging existing state."),
    Check("Recovery","Invalid snapshot rejected",False,invalid_snapshot,"Reject malformed backup data."),
)
def evaluate(check, name):
    observed=check.run(ToySystem(profile(name)))
    return observed, type(observed) is type(check.expected) and observed == check.expected
