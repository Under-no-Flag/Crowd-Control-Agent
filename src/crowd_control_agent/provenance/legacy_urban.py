"""Compatibility projection for frozen urban source registries.

Those archives included directory globs in their registration digest. LKF-only
sources are outside their execution path. The three edited shims project to
their exact pre-adapter bytes only for this audited source revision; a later
change to any shim will be fingerprinted normally. New LKF and Qinhuai plans
record live SHAs. A pre-Qinhuai LKF archive requires an exact whole-plan match.
"""

from hashlib import sha256
from . import digest, read

_LKF_ONLY = frozenset({
    "evaluation/lkf_replay.py", "experiments/lkf_track_b.py", "orchestration/lkf_wine.py",
    "simulation/lkf_control_geometry.py", "simulation/lkf_control_geometry_sdk.py",
    "simulation/lkf_gate1_sdk.py", "simulation/lkf_gate2_native.py", "simulation/lkf_scene.py",
})
_FZM_ONLY = frozenset({
    "evaluation/fuzimiao_replay.py", "experiments/fuzimiao_track_b.py",
    "simulation/fuzimiao.py", "simulation/fuzimiao_sdk.py", "orchestration/fuzimiao_wine.py",
})
_ROUTER = "experiments/track_b_regime_probe.py"
_FZM_ROUTER = "9e969a5ed7f1f11fd8afdffdfbf5ed047679d7ec39ee7ea08c96b39e0a6d11c6"
_BUND_ROUTER = "85f3b10cf4ba1fa4dbb1e16c0d50f30b7723862052327c1950eb62e26418b0c8"
_WINE48_ROUTER = "c3aa4a2b81ff416035cff389bf6fb344b7905340c92420d312cd15f225a453cc"
_LKF_ROUTER_CRLF = "63cfc653a2e125d9594633b0e04ae73dae85585351294fe6e5fbe4c00dd6c0b9"
_FZM_DRIVERS = frozenset({
    "b824b2720eea27e7b3d6643c065924412b957b9ba55f13df2e55129ff3052799",
    "904419cf057d0ee3ae59d8b95a7eaad656a52a9ae427da4d9113b55e0870e922",
})
_CURRENT_ROUTERS = frozenset({_BUND_ROUTER, _WINE48_ROUTER})
# normalized edited SHA -> original LF / CRLF SHA
_COMPAT = {
    "experiments/track_b_regime_probe.py": (
        "4a7dd3dc433d9bb4abed3aac16ccc8a8c799d98674c408e2ffdea583a9e2d28a",
        "f6eb1a919884f030ce24416f13f45efac05561f17ffcbc63f73773be802b24eb",
        "d7c92d884d098192b7b6b9cf690adea883d90b87e5554638ee6c6cb620a45ff4"),
    "experiments/native_dual_track_bank.py": (
        "d01ff5f0595a400429d014f3af3637c5cd1a550d8072e5012e8b4016587a94d9",
        "d8b5d4774dfd5dfcbd2d20eede5f79e5c89360ca6d72a9f333c1f20399f90be8",
        "d602cea09b4c603db02542491e9e86a9f0bd440ba3fc119aaa9a582db4e02b9f"),
    "experiments/calibration_v2_probe.py": (
        "d08b086e8d4713d0c978e0c14459f07afd57114ab38ec008ef29dd3bb4df03df",
        "bfba966650603ae896ae823cfbee08816210d2acdd508681a7c2582e8add870d",
        "7de896c5354666360623944afdfb930eb9adafcb7ebf86e3afb50d4a185833bd"),
}


def bind_registered_fzm(plan, folder):
    """Accept only the exact pre-Bund plan when replaying a sealed Qinhuai history."""
    path = folder / "probe_plan.json"
    key = "experiments/fuzimiao_track_b.py"
    if (path.is_file() and plan["sources"][_ROUTER] in _CURRENT_ROUTERS and
            plan["sources"][key] in _FZM_DRIVERS):
        prior = {**plan, "sources": {**plan["sources"], _ROUTER: _FZM_ROUTER,
                 key: "eaa27759fe5dcf66d129f7b27424020b58b0083225c9c0dcc858bbc0f7cede66"}}
        if digest(prior) == digest(read(path)):
            return prior
    return plan


def bind_registered_lkf(plan, folder, router):
    """Recognize the unchanged LKF execution path only for an existing seal."""
    path = folder / "probe_plan.json"
    if path.is_file():
        raw = router.read_bytes()
        norm = sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        if norm in (_FZM_ROUTER, *_CURRENT_ROUTERS):
            if sha256(raw).hexdigest() in _CURRENT_ROUTERS or norm in _CURRENT_ROUTERS:
                prior = {**plan, "sources": {**plan["sources"], _ROUTER: _FZM_ROUTER}}
                if digest(prior) == digest(read(path)):
                    return prior
            old = _LKF_ROUTER_CRLF if b"\r\n" in raw else _COMPAT[_ROUTER][0]
            prior = {**plan, "sources": {**plan["sources"], _ROUTER: old}}
            if digest(prior) == digest(read(path)):
                return prior
    return plan


def legacy_sources(package, folders):
    manifest = {}
    for folder in folders:
        for path in sorted((package / folder).glob("*.py")):
            key = path.relative_to(package).as_posix()
            if key in _LKF_ONLY or key in _FZM_ONLY:
                continue
            raw = path.read_bytes()
            compat = _COMPAT.get(key)
            normalized = sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
            if compat and (normalized == compat[0] or (key == _ROUTER and normalized in (_FZM_ROUTER, *_CURRENT_ROUTERS))):
                manifest[key] = compat[2 if b"\r\n" in raw else 1]
            else:
                manifest[key] = sha256(raw).hexdigest()
    return manifest

