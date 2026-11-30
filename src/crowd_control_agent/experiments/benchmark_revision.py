"""Version operating envelopes while retaining verifiable, identical development simulations."""
from pathlib import Path

from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from .conditional_test_split import Benchmark


class RevisedBenchmark(Benchmark):
    def __init__(self, root, out, revision):
        super().__init__(root, out)
        self.parent = Benchmark(root, out)
        if revision["parent"] != self.design["id"] or revision["id"] == self.design["id"]:
            raise ValueError("Expected a distinct revision of the registered design")
        self.design["id"] = revision["id"]
        self.design["revision"] = revision
        self.store = self.store.parent / self.design["id"]
        self.test = read(root / revision["reference"])
        if self.test["development"] != self.design["id"]:
            raise ValueError("Test split belongs to another revision")
        for site, changes in revision["revisions"].items():
            cfg = self.design["sites"][site]
            for band, settings in changes.items():
                group = int(band)
                if group not in range(3) or set(settings) - {"load", "axes"}:
                    raise ValueError("Invalid operating band revision")
                if "load" in settings:
                    cfg["load_levels"][group] = settings["load"]
                axes = settings.get("axes", {})
                if set(axes) - set(cfg["prior"]) or any(not v for v in axes.values()):
                    raise ValueError("Unknown or empty scenario axis")
                cfg["bands"][group].update(axes)

    def prepare(self):
        super().prepare()
        old = self.parent.store / "design/registration.json"
        self.reuse = old.is_file()
        if self.reuse:
            before = read(old)
            current = read(self.store / "design/registration.json")
            if (any(before[k] != current[k] for k in ("base","native","adapters","capacity"))
                    or read(self.parent.store/"design/gates.json") != read(self.store/"design/gates.json")):
                raise ValueError("Parent physical inputs differ from revision; use a fresh output root")
        with exclusive(self.store/"revision"):
            freeze(self.store/"revision/registration.json", dict(revision=self.design["revision"],
                   code=sha(Path(__file__)),parent_physical_design=sha(old) if self.reuse else None))

    def branch(self, split, site, h, state, action, rep=0, delay=0):
        if split=="development" and self.reuse:
            old = self.parent.task(split,site,h)
            new = self.task(split,site,h)
            effective_delay = 0 if action==self.base["sites"][site]["controls"][0] else delay
            cell = Path(split)/site/f"h{h:02d}"/digest(state)/f"r{rep}"/f"t{effective_delay}"/action
            if ((self.parent.store/cell/"branch.json").is_file() and
                    all(old[k]==new[k] for k in ("seed","order","level","overrides"))):
                row,folder = self.parent.branch(split,site,h,state,action,rep,delay)
                with exclusive(self.store/cell):
                    freeze(self.store/cell/"inherited.json", dict(
                        source=str(folder.relative_to(self.store.parent).as_posix()),
                        receipt=sha(folder/"branch.json"),database=row["database"]))
                return row, folder
        return super().branch(split,site,h,state,action,rep,delay)
