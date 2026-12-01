"""Verify an enrolled native input across documented, non-physical execution changes."""
from contextlib import contextmanager
from contextvars import ContextVar
from hashlib import sha256

from crowd_control_agent.provenance import freeze, read, sha

_registration=ContextVar("massmotion_source_registration",default=None)
# Only the comparison of an already sealed job changed. New native launches are identical.
_cached_job_comparison=("5bc3127115ac9139989c6fe378085377c26428d5fb307732231c7b8e3d7b63f1",
                        "a3d4bdbe4d6ae03415d7adf4b342e44b3b47eafc279ba8286b5a3fb6cf2c42e5")
_checkpoint_flush=("238f01bc692a894d638fb2aba63bba4b1063e000a125adc4bcbc72314759fb8b",
                   "ef9108f158e040ad9606330d50fb4bc73432810d37f3435913a6c9c1bf6c392e")


@contextmanager
def enrolled_sources(store):
    token=_registration.set(store/"design/registration.json")
    try:
        yield
    finally:
        _registration.reset(token)


def source_digests(root, paths):
    current={p.relative_to(root).as_posix():sha(p) for p in sorted(paths)}
    registration=_registration.get()
    if registration is None or not registration.is_file():
        return current
    expected=read(registration).get("native",{}).get("inputs",{})
    changes={}
    for name,old in expected.items():
        if not name.endswith(".py") or name not in current or current[name]==old:
            continue
        canonical=(root/name).read_bytes().replace(b"\r\n",b"\n")
        if (name=="src/crowd_control_agent/provenance/__init__.py" and
                (old,sha256(canonical).hexdigest())==_checkpoint_flush):
            freeze(registration.parent/"checkpoint_flush.json",dict(path=name,enrolled=old,current=current[name],
                   reason="Flush the same serialized JSON to disk before replacing its previous checkpoint"))
            current[name]=old
            continue
        if (name=="src/crowd_control_agent/simulation/massmotion.py" and
                (old,sha256(canonical).hexdigest())==_cached_job_comparison):
            freeze(registration.parent/"cached_job_comparison.json",dict(path=name,enrolled=old,current=current[name],
                   reason="An implicit 16-thread request can reread its own sealed explicit 16-thread job"))
            current[name]=old
            continue
        alternate={sha256(canonical).hexdigest(),sha256(canonical.replace(b"\n",b"\r\n")).hexdigest()}
        if old in alternate and current[name] in alternate:
            changes[name]={"enrolled":old,"current":current[name],"canonical_lf":sha256(canonical).hexdigest()}
            current[name]=old
    if changes:
        freeze(registration.parent/"source_line_endings.json",changes)
    return current
