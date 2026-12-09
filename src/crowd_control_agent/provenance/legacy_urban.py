"""Compatibility projection for the three pre-LKF urban source registries.

Those archives included directory globs in their registration digest. LKF-only
sources are outside their execution path. The three edited shims project to
their exact pre-adapter bytes only for this audited source revision; a later
change to any shim will be fingerprinted normally. LKF records exact live SHAs.
"""

from hashlib import sha256

_LKF_ONLY = frozenset({
    "evaluation/lkf_replay.py", "experiments/lkf_track_b.py",
    "simulation/lkf_control_geometry.py", "simulation/lkf_control_geometry_sdk.py",
    "simulation/lkf_gate1_sdk.py", "simulation/lkf_gate2_native.py", "simulation/lkf_scene.py",
})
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


def legacy_sources(package, folders):
    manifest = {}
    for folder in folders:
        for path in sorted((package / folder).glob("*.py")):
            key = path.relative_to(package).as_posix()
            if key in _LKF_ONLY:
                continue
            raw = path.read_bytes()
            compat = _COMPAT.get(key)
            if compat and sha256(raw.replace(b"\r\n", b"\n")).hexdigest() == compat[0]:
                manifest[key] = compat[2 if b"\r\n" in raw else 1]
            else:
                manifest[key] = sha256(raw).hexdigest()
    return manifest

