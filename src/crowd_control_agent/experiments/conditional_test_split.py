"""Keep held-out assignments on the curator's machine; export only their commitment."""
from pathlib import Path
from random import SystemRandom

from crowd_control_agent.evaluation.capacity_strata import station_capacity
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from .conditional_sites import ConditionalSites


class Benchmark(ConditionalSites):
    def branch(self, split, site, h, state, action, rep=0, delay=0):
        row, path = super().branch(split, site, h, state, action, rep, delay)
        stage = "sensors" if site == "station" else "audit"
        for mode in ("run", stage):
            manifest = read(path / (mode + "_files.json"))
            for name, expected in manifest.items():
                if sha(path / name) != expected:
                    raise ValueError(f"Native {mode} output changed at {path / name}")
                if name.endswith(".mmdb") and expected != row["database"]:
                    raise ValueError("Native database differs from the scored database")
        if site == "station" and read(path / "capacity.json") != station_capacity(path, self.capacity):
            raise ValueError("Station capacity differs from archived crossings and hall counts")
        return row, path

    def prepare(self):
        super().prepare()
        directory = self.store/"curator"
        with exclusive(directory):
            path = directory/"test_schedule.json"
            if not path.exists():
                rng = SystemRandom()
                schedule = {}
                for i,site in enumerate(self.design["sites"]):
                    n = self.histories("test",site)
                    ids = rng.sample(range(1,n+1),n)
                    seeds = rng.sample(range(100000),n)
                    orders = rng.sample(range(10000),n)
                    schedule[site] = [dict(source=ids[j],seed=self.test["first_history_seed"]+i*100000+seeds[j],
                        order=self.test["first_order"]+i*1000000+100*orders[j]) for j in range(n)]
                freeze(path,schedule)
            freeze(directory/"test_commitment.json",dict(schedule=sha(path),manifest=digest(self.test),
                design=sha(self.store/"design/registration.json"),assignment_code=sha(Path(__file__))))
            self.assignment = read(path)

    def task(self,split,site,h):
        if split!="test":
            return super().task(split,site,h)
        if type(h) is not int or not 1<=h<=self.histories(split,site):
            raise ValueError("Unknown held-out history")
        private = self.assignment[site][h-1]
        task = super().task(split,site,private["source"])
        return {**task,"seed":private["seed"],"order":private["order"]}
