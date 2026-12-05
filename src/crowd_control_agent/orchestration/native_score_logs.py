"""Retain lossless engine startup logs independently of temporary native databases."""
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Event, Thread
import time
import zlib

from ..provenance import digest, exclusive, freeze, read, sha


LOGS = ("gate1.log", "UrbanODLog.txt")


def capture(out, seen):
    archive = out/"launch_logs"
    archive.mkdir(parents=True, exist_ok=True)
    for domain in ("pilot", "temporary_native"):
        for manifest in (out/domain).glob("**/gate1_launch.json"):
            if manifest in seen:
                continue
            try:
                refs = read(manifest)
                for name in LOGS:
                    target = archive/(refs[name] + ".zlib")
                    if target.exists():
                        continue
                    content = (manifest.parent/name).read_bytes()
                    if sha256(content).hexdigest() != refs[name]:
                        raise ValueError("Startup log differs from the sealed native launch")
                    with NamedTemporaryFile(dir=archive, delete=False) as temp:
                        temp.write(zlib.compress(content))
                    Path(temp.name).replace(target)
                seen.add(manifest)
            except FileNotFoundError:
                # A certified temporary directory can disappear between scans.
                # The immutable score receipt is checked against the archive below.
                continue


def verify(out, reference=None):
    from ..evaluation.frozen_native_scores import committed

    if reference is None:
        paths = (out/"scores").glob("c*/o*/w*.json")
    else:
        triples = (tuple(map(int, key.split("/"))) for key in read(reference)["score_digests"])
        paths = (out/"scores"/f"c{ci:03}"/f"o{oi}"/f"w{wi:03}.json" for ci, oi, wi in triples)
    checked = set()
    complete = missing = admissible_missing = 0
    for path in paths:
        group = committed(path)
        for row in group["audited_receipts"]:
            available = True
            for name in LOGS:
                key = row["launch"][name]
                if key not in checked:
                    log = out/"launch_logs"/(key + ".zlib")
                    if not log.is_file():
                        available = False
                        continue
                    content = zlib.decompress(log.read_bytes())
                    if sha256(content).hexdigest() != key:
                        raise ValueError("Archived startup log differs from its original digest")
                    checked.add(key)
            complete += available
            missing += not available
            admissible_missing += not available and group["scores"] is not None
    return {"engine_log_pairs_verified": complete, "engine_log_pairs_missing": missing,
            "admissible_branch_log_pairs_missing": admissible_missing, "all_engine_logs_available": missing == 0}


def audit_snapshot(out, reference):
    from ..evaluation import frozen_native_scores as scores

    if reference.resolve() != (out/"release.json").resolve():
        raise ValueError("Use the existing cohort registration for a live certification audit")
    with exclusive(out/"audits"):
        index = scores._index(out, sha(reference))
        capture(out, set())
        rows = scores._read_rows(out, index)
        snapshot = scores._snapshot(out, rows, index)
        path = out/"snapshots"/(digest(snapshot) + ".json")
        freeze(path, snapshot)
        incomplete_with_issue = sum(
            any((ci, 0, wi) in rows and rows[ci, 0, wi]["scores"] is None for wi in range(index["size"]))
            and any((ci, 0, wi) not in rows for wi in range(index["size"]))
            for ci in range(len(index["cases"]))
        )
        audit = {"score_snapshot": path.relative_to(out).as_posix(),
                 "incomplete_first_order_candidates_with_quality_issue": incomplete_with_issue,
                 **scores.report(out, path), **verify(out, path)}
        record = out/"audits"/(digest(audit) + ".json")
        freeze(record, audit)
        return {**audit, "audit_file": str(record)}


def attach(out):
    if not (out/"scoring_index.json").is_file():
        raise ValueError("Open an existing native scoring run to capture its startup logs")
    seen = set()
    with exclusive(out/"log_capture"):
        while True:
            capture(out, seen)
            try:
                with exclusive(out):
                    break
            except RuntimeError:
                time.sleep(1)
        capture(out, seen)
        return verify(out)


@contextmanager
def retaining(out):
    import win32crypt

    if not (out/"release.json").is_file():
        raise ValueError("Register the frozen native cohort before collecting it")
    challenge = b"native scoring evidence"
    sealed = win32crypt.CryptProtectData(challenge, "Evidence store preflight", None, None, None, 1)
    if win32crypt.CryptUnprotectData(sealed, None, None, None, 1)[1] != challenge:
        raise RuntimeError("This Windows session cannot verify its native score evidence")
    stop, failures, seen = Event(), [], set()

    def monitor():
        try:
            while not stop.wait(1):
                capture(out, seen)
        except Exception as error:
            failures.append(error)

    thread = Thread(target=monitor, name="native-startup-logs", daemon=True)
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()
        capture(out, seen)
        if failures:
            raise failures[0]
        verify(out)
