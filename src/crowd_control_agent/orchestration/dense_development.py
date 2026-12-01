"""Development-only native query budgets for the three dense operating grids."""
from copy import deepcopy
import os
from pathlib import Path
from shutil import copyfile

from crowd_control_agent.config.experiment import identifier
from crowd_control_agent.evaluation.scene_sufficiency import archived_cell, certificate
from crowd_control_agent.experiments.publication_benchmark import PublicationBenchmark
from crowd_control_agent.orchestration.conditional_benchmark import prepare
from crowd_control_agent.orchestration.conditional_queries import access
from crowd_control_agent.orchestration.native_capacity import THREADS, queued_worker
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha


class DenseDevelopment:
    def __init__(self,source,config,diagnostic,release):
        self.__dict__.update(vars(source))
        self.source=source
        self.store=source.store.parent/config["id"]
        self.design=deepcopy(source.core.design)
        self.design.update(id=config["id"],budgets=diagnostic["budgets"])
        self.thread_policy={**source.thread_policy,"design":config["id"]}
        self.selected={s:{int(h[1:]):o["0"]["certificate"] for h,o in site["histories"].items()
                          if o["0"]["worlds"]==diagnostic["dense_worlds"][s]} for s,site in release.items()}
        self.reps={k:config[k+"_replicates"] for k in ("search","confirmation")}
        lo,hi=self.reps["search"]
        clo,chi=self.reps["confirmation"]
        if not (lo==0 and hi+1==clo<=chi==self.design["replicates"]-1):
            raise ValueError("The independent confirmation orders must be disjoint from search")

    def task(self,split,site,h):
        if split!="development" or type(h) is not int or h not in self.selected.get(site,{}):
            raise ValueError("Select a registered middle-band development history")
        return self.source.task(split,site,h)

    def validate_state(self,site,state):
        self.source.core.validate_state(site,state)

    def branch(self,split,site,h,state,action):
        # The public past is supplied by the immutable source. Native model queries are
        # separately simulated by Hypothesis with order +32 and the submitted past load.
        self.task(split,site,h)
        cert=certificate(self.source,split,site,f"h{h:02}",0,self.selected[site][h])
        base=self.base["sites"][site]["controls"][0]
        if action!=base or state!=cert["states"][0]:
            raise ValueError("Only the common public issue packet is released to a dense trial")
        row,folder=archived_cell(self.source,split,site,f"h{h:02}",state,0,base,cert["databases"]["0/"+base])
        if digest(read(folder/"observations.json")["0"])!=cert["clean_prefix"]:
            raise ValueError("The public observation history changed")
        return row,folder


def command(args,config):
    if (args.stage not in ("plan","register","query","submit") or args.workers not in (None,1)
            or any((args.initializer,args.policy,args.assessment,args.bank_dir))):
        raise ValueError("Use a development trial with one native worker")
    diagnostic=read(args.workspace/config["diagnostics"])
    source=PublicationBenchmark(args.workspace,args.out,read(args.workspace/diagnostic["source"]))
    prepare(source)
    release=source.store/"release/development.json"
    if sha(release)!=read(args.workspace/diagnostic["evidence"])["releases"]["development"]:
        raise ValueError("The dense sample must come from the registered development library")
    bank=DenseDevelopment(source,config,diagnostic,read(release))
    summary=dict(id=config["id"],development={s:sorted(hs) for s,hs in bank.selected.items()},
                 worlds=diagnostic["dense_worlds"], budgets=bank.design["budgets"], replicates=bank.reps)
    if args.stage=="plan":
        if args.config:
            raise ValueError("The dense development plan does not take a trial request")
        return summary
    if not args.config:
        raise ValueError("Supply the trial request as a JSON file")
    req=read(args.config)
    if not isinstance(req,dict) or not isinstance(req.get("trial"),str):
        raise ValueError("Expected a named development trial")
    trial=identifier(req["trial"])
    with exclusive(bank.store/"registration"):
        gates=read(source.store/"design/gates.json")
        for rel,expected in gates.items():
            src,dst=source.store/rel,bank.store/rel
            dst.parent.mkdir(parents=True,exist_ok=True)
            if not dst.exists():
                try:
                    os.link(src,dst)
                except OSError:
                    copyfile(src,dst)
            if sha(dst)!=expected:
                raise ValueError("Dense budget model differs from its native source")
        freeze(bank.store/"design/registration.json",dict(**summary,protocol=config,source=sha(release),gates=gates,
               source_design=sha(source.store/"design/registration.json"),native_threads=THREADS,
               reference_order_offset=32,implementation=sha(Path(__file__))))
        freeze(bank.store/"evaluation_design/v2/registration.json",
               dict(parent=sha(source.store/"evaluation_design/v2/registration.json"),
                    meter=sha(Path(__file__).with_name("conditional_queries.py"))))
    with exclusive(bank.store/"phases"/trial):
        directory=bank.store/"participants"/trial
        if args.stage=="register":
            result=access(bank,"register",req)
            # Immediate decision experiment. The historical +20 s comparator has its own preset.
            result.pop("inspection_delay_s")
            return dict(**result,decision_s=source.templates[req["site"]]["cut"],query_orders=bank.reps)
        if args.stage=="query":
            if not (directory/"registration.json").exists():
                raise ValueError("Register a development trial first")
            phase=req.pop("phase",None)
            rep=req.get("replicate",0)
            if (phase not in bank.reps or type(rep) is not int or not bank.reps[phase][0]<=rep<=bank.reps[phase][1]
                    or req.get("delay_s",0)!=0):
                raise ValueError("Select an immediate probe and a replicate registered for its phase")
            log=directory/"ledger.json"
            if phase=="search" and log.is_file() and any(
                    item["query"].get("replicate",0)>=bank.reps["confirmation"][0] for item in read(log).values()):
                raise ValueError("Search is sealed once confirmation starts")
            with queued_worker(THREADS):
                return access(bank,"query",req)
        if args.stage=="submit":
            return access(bank,"submit",req)
    raise ValueError("Unknown dense development stage")
