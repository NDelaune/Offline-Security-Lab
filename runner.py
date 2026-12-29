"""Bounded concurrent workers, event stream, cancellation and result collection."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from time import perf_counter
from threading import Event
from checks import CHECKS, ROLES, evaluate

@dataclass(frozen=True)
class Result:
    role: str
    check: str
    status: str
    expected: object
    observed: object
    lesson: str
    elapsed_ms: float
    utc: str
def run_lab(name, emit, cancel=None, pacing=0.35):
    cancel=cancel or Event()
    def worker(role):
        for check in CHECKS:
            if check.role!=role:
                continue
            if cancel.is_set():
                break
            emit(("running",role,check.title))
            if cancel.wait(pacing):
                break
            start=perf_counter()
            try:
                observed, success=evaluate(check,name)
                status="PASS" if success else "FAIL"
            except Exception as err:
                observed=type(err).__name__
                status="ERROR"
            emit(("result",Result(role,check.title,status,check.expected,observed,check.lesson,round((perf_counter()-start)*1000,3),datetime.now(timezone.utc).isoformat())))
    with ThreadPoolExecutor(max_workers=3,thread_name_prefix="defensive-role") as pool:
        futures=[pool.submit(worker,role) for role in ROLES]
        for f in futures:
            f.result()
    emit(("finished",cancel.is_set()))
