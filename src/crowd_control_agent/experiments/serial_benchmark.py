"""Read sealed earlier histories and execute new same-history pairs in the sixteen-thread edition."""
from copy import deepcopy
from pathlib import Path
from shutil import copyfile

from crowd_control_agent.experiments.amended_benchmark import AmendedBenchmark
from crowd_control_agent.experiments.benchmark_revision import RevisedBenchmark
from crowd_control_agent.experiments.bund_inspection_clock import build_models
from crowd_control_agent.experiments.conditional_test_split import Benchmark
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


def frozen_source(bank):
    profile=read(bank.root / "config/experiments/protocols/trc_execution16.json")
    balanced=isinstance(bank, AmendedBenchmark)
    if balanced:
        frozen_source(bank.parent)
    elif not isinstance(bank, RevisedBenchmark):
        raise ValueError("Unknown original campaign")
    expected=profile["balanced" if balanced else "original"]
    if any(sha(bank.store / f)!=v for f,v in expected.items()):
        raise ValueError(f"Source enrollment differs at {bank.store}")
    if read(bank.store / "curator/test_commitment.json")["schedule"]!=sha(bank.store / "curator/test_schedule.json"):
        raise ValueError("The private source assignment changed")
    gates=read(bank.store / "design/gates.json")
    if any(sha(bank.store / k)!=v for k,v in gates.items()):
        raise ValueError("The original gate models changed")
    bank.assignment = bank.parent.assignment if balanced else read(bank.store / "curator/test_schedule.json")
    if not balanced:
        bank.reuse=(bank.parent.store / "design/registration.json").is_file()
    return profile


class SerialBenchmark(Benchmark):
    def __init__(self, source, name):
        self.__dict__.update(vars(source))
        self.source = source
        self.design = deepcopy(source.design)
        self.design["id"] = name
        self.store = source.store.parent / name
        self.thread_policy = {"design":name, "threads":{"development":16,"test":16},
                              "single_thread_histories":{}}
        self.ordering_store = source.store

    def histories(self, split, site):
        return self.source.histories(split,site)

    def task(self, split, site, h):
        return self.source.task(split,site,h)

    def physical_source(self, split, site, h):
        orders=self.test["replicates"] if split=="test" else [0]
        if all((self.source.store / "case_seals" / split / site / f"h{h:02}" / f"r{r}.json").is_file() for r in orders):
            return self.source
        return None

    def prepare(self):
        from crowd_control_agent.orchestration.native_identity import native_identity
        frozen_source(self.source)
        self.assignment=self.source.assignment
        with exclusive(self.store / "design"):
            zero=self.store / "models/0"
            zero.mkdir(parents=True,exist_ok=True)
            for name in ("both.mm","split.mm"):
                orig=self.source.store / "models/0" / name
                if not (zero/name).is_file():
                    copyfile(orig,zero/name)
                if sha(zero/name)!=sha(orig):
                    raise ValueError("At-issue model changed during execution migration")
            delay=str(self.design["delay_s"])
            build_models(self.source.store/"models/0/both.mm",self.source.store/"models"/delay/"split.mm",
                         self.store/"models"/delay)
            gates={p.relative_to(self.store).as_posix():sha(p) for p in (self.store/"models").glob("*/*.mm")}
            freeze(self.store/"design/gates.json",gates)
            inputs=native_identity(self.root,{"tasks":[self.templates[n] for n in self.design["sites"]]})
            freeze(self.store/"design/registration.json",dict(design=self.design,base=self.base,reference=self.test,
                   parent=sha(self.source.store/"design/registration.json"),native=inputs,gates=gates,
                   threads=self.thread_policy, execution=sha(Path(__file__))))
            freeze(self.store/"curator/test_schedule.json",read(self.source.store/"curator/test_schedule.json"))
            freeze(self.store/"curator/test_commitment.json",dict(schedule=sha(self.store/"curator/test_schedule.json"),
                   manifest=digest(self.test),design=sha(self.store/"design/registration.json")))
