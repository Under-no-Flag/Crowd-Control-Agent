"""Isolated reference scoring and per-site budget curves for sealed cutoff submissions."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import nullcontext
from copy import copy, deepcopy
import csv
from functools import lru_cache
from itertools import product
import os
from pathlib import Path
from shutil import copyfile
from statistics import mean
import sys

from crowd_control_agent.experiments.conditional_test_split import Benchmark
from crowd_control_agent.orchestration.conditional_queries import public_draw
from crowd_control_agent.orchestration.native_capacity import (
    REFERENCE_THREADS, REFERENCE_WORKERS, THREADS, queued_worker, reference_scoring_capacity,
)
from crowd_control_agent.provenance import digest, exclusive, freeze, read, sha
from .inspection_timing import consequence, spatial
from .scene_sufficiency import certificate


@lru_cache(maxsize=8192)
def native_row(folder):
    receipt=read(folder/"branch.json")
    if any(sha(folder/file)!=receipt[key] for file,key in
           (("result.json","result"),("observations.json","public"),("inspection.json","inspection"))):
        raise ValueError(f"Changed reference receipt at {folder}")
    row=read(folder/"result.json")
    stage="sensors" if row["site"]=="station" else "audit"
    for mode in ("run",stage):
        manifest=read(folder/(mode+"_files.json"))
        if any(sha(folder/file)!=expected for file,expected in manifest.items()):
            raise ValueError(f"Changed reference native evidence at {folder}")
        if mode=="run" and not any(k.endswith(".mmdb") and v==row["database"] for k,v in manifest.items()):
            raise ValueError("Missing enrolled reference database")
    config=read(folder/"run_job.json")["config"]
    threads=config.get("simulation_threads",1)
    if (receipt["database"]!=row["database"] or threads!=read(folder/"run_receipt.json").get("simulation_threads",1)):
        raise ValueError("Reference simulator settings differ from the native receipt")
    if row["site"]=="station":
        from .capacity_strata import station_capacity
        criteria=read(Path(__file__).resolve().parents[3]/"config/experiments/protocols/trc_development_strata.json")["station"]
        if read(folder/"capacity.json")!=station_capacity(folder,criteria):
            raise ValueError("Reference station capacity differs from its native crossings")
    return row,threads


def prepare_gate_models(campaign, store):
    for name in ("both.mm", "split.mm"):
        src = campaign.store/"models/0"/name
        dst = store/"models/0"/name
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(src, dst)
            except OSError:
                copyfile(src, dst)
        if sha(src) != sha(dst):
            raise ValueError("Registered reference gate geometry changed")


class Reference:
    def __init__(self,campaign,split,site,h,native_workspace=None):
        self.campaign,self.bank=campaign,campaign.source
        self.split,self.site,self.h=split,site,h
        self.name=f"h{h:02d}"
        self.task=self.bank.task(split,site,h)
        self.base=self.bank.base["sites"][site]["controls"][0]
        self.orders=campaign.cfg["orders"]["reference"][split]
        self.cert={rep:certificate(self.bank,split,site,self.name,rep,campaign.release[split][site]["histories"]
                       [self.name][str(rep)]["certificate"]) for rep in self.orders}
        if any(c["states"]!=self.task["states"] for c in self.cert.values()):
            raise ValueError("The reference states differ from the signed stratification")
        self.actual=self.task["states"].index(public_draw(self.bank,dict(site=site,history=h,split=split)))
        self.sufficiency=self.bank.store.parent/read(campaign.root/campaign.cfg["diagnostics"])["id"]
        core=self.bank.core.source
        self.native_workspace=native_workspace
        self.threads=REFERENCE_THREADS if native_workspace is not None else THREADS
        self.reference_store=campaign.store/f"reference{self.threads}"
        self.stores=[self.reference_store,self.sufficiency/"native16",self.bank.store,self.bank.core.store,
                     core.store,core.parent.store,core.parent.parent.store]
        if native_workspace is not None:
            self.stores=[self.reference_store]
        self.selected_threads=None

    @lru_cache(maxsize=None)
    def candidates(self,index,action,rep):
        state=self.task["states"][index]
        rel=Path(self.split)/self.site/self.name/digest(state)/f"r{rep}"/"t0"/action
        expected=self.cert[rep]["databases"].get(f"{index}/{action}")
        found=[]
        for store in self.stores:
            folder=store/rel
            if not (folder/"branch.json").is_file():
                continue
            row=read(folder/"result.json")
            cap=read(folder/"run_receipt.json").get("simulation_threads",1)
            if (row["history_seed"]!=self.task["seed"] or row["order"]!=self.task["order"]+rep
                    or row["parameters"]!=state or row["control"]!=action):
                continue
            if digest(read(folder/"observations.json")["0"])!=self.cert[rep]["clean_prefix"]:
                continue
            found.append((cap,row["database"]==expected,folder))
        return found

    def enroll_threads(self,arms):
        if self.native_workspace is not None:
            self.selected_threads=self.threads
            return
        if self.campaign.amendment and (self.split,self.site,self.h) in self.campaign.amendment.restarted:
            self.selected_threads=THREADS
            return
        options=[self.candidates(self.actual,arm,rep) for rep,arm in product(self.orders,arms)]
        shared=set.intersection(*[{t for t,_,_ in entries} for entries in options])
        signed={t for entries in options for t,signed,_ in entries if signed}
        self.selected_threads=(next(iter(signed)) if len(signed)==1 and signed<=shared
                               else 16 if 16 in shared else THREADS)

    @lru_cache(maxsize=None)
    def cell(self,index,action,rep):
        options=[(signed,folder) for t,signed,folder in self.candidates(index,action,rep) if t==self.selected_threads]
        if options:
            folder=max(options,key=lambda pair: pair[0])[1]
        else:
            if self.selected_threads!=self.threads:
                raise ValueError("Cannot materialize a new reference at a historical thread setting")
            context,_=self.bank.public_context(self.split,self.site,self.h)
            view=copy(context)
            view.design=deepcopy(context.design)
            view.design["id"]=f"budget_reference{self.threads}"
            view.thread_policy=dict(design=view.design["id"],threads=dict.fromkeys(("development","test"),self.threads),
                                    single_thread_histories={})
            view.store=self.reference_store
            # Only the reference broker has access to the sealed seed and future assignment.
            view.task=self.bank.task
            if self.site=="bund_waterfront" and self.native_workspace is None:
                prepare_gate_models(self.campaign, view.store)
            if self.native_workspace is not None:
                view.root=self.native_workspace
            with queued_worker(THREADS) if self.native_workspace is None else nullcontext():
                _,folder=Benchmark.branch(view,self.split,self.site,self.h,self.task["states"][index],action,rep,0)
        row,t=native_row(folder)
        if t!=self.selected_threads or digest(read(folder/"observations.json")["0"])!=self.cert[rep]["clean_prefix"]:
            raise ValueError("Reference acquisition changed the public cutoff or paired thread setting")
        return row,folder

    def common(self,action,rep):
        cert=self.cert[rep]
        if action==self.base or action=="capacity_alert":
            return None
        if action in cert["common"]:
            return True
        if cert["failures"].get(action):
            return False
        if self.site=="station":
            p=self.sufficiency/"menus"/self.split/self.name/f"r{rep}.json"
            if p.exists():
                if sha(p)!=read(p.with_suffix(".seal")) or read(p)["source_certificate"]!=self.campaign.release[
                        self.split][self.site]["histories"][self.name][str(rep)]["certificate"]:
                    raise ValueError("Station complete-menu supplement changed")
                return all(row[action]["passes"] for row in read(p)["cells"])
        # The classifier can stop after a different positive action. Complete an unknown
        # action with measured pairs until a witness or exhaustive success is obtained.
        from .benchmark import comparison
        for w in range(len(cert["states"])):
            b,_=self.cell(w,self.base,rep)
            r,folder=self.cell(w,action,rep)
            if not spatial(self.site,r,folder) or not comparison(self.site,r,b)["passes"]:
                return False
        return True

    def outcomes(self,actions):
        executable=list(dict.fromkeys([self.base,*[a for a in actions if a!="capacity_alert"]]))
        self.enroll_threads(executable)
        # An unclassified alternative may need additional paired reference draws.
        for rep,a in product(self.orders,executable[1:]):
            cert=self.cert[rep]
            if a not in cert["common"] and not cert["failures"].get(a) and not (
                self.site=="station" and (self.sufficiency/"menus"/self.split/self.name/f"r{rep}.json").exists()):
                self.selected_threads=self.threads
        results={}
        for rep in self.orders:
            b,ordinary=self.cell(self.actual,self.base,rep)
            unit_cost=lambda r: (r["cost_by_terminal_weight"]["60"] if self.site=="bund_waterfront" else
                                 -r["exit"] if self.site=="gorge" else r["cost"])
            for a in actions:
                issued=a not in (self.base,"capacity_alert")
                outcome=dict(harmful=False,active=False,strict=False,completed_change=0,passes=None,
                             spatial=spatial(self.site,b,ordinary),action_database=b["database"])
                row=b
                if issued:
                    row,folder=self.cell(self.actual,a,rep)
                    outcome=consequence(self.site,a,b,ordinary,row,folder,self.bank.spec["gorge"]["spatial"],
                                        self.bank.templates[self.site]["cut"])
                results[rep,a]=dict(replicate=rep,reference_world=self.actual,reference_threads=self.selected_threads,
                    truth_category=self.cert[rep]["category"],alarm_truth=self.cert[rep]["category"]=="all_controls_overloaded",
                    usual_database=b["database"],usual_cost=unit_cost(b),actual_cost=unit_cost(row),
                    cost_change=unit_cost(row)-unit_cost(b),usual_exits=b.get("exit",b.get("exits")),
                    actual_exits=row.get("exit",row.get("exits")),recommended=issued,alarm=a=="capacity_alert",
                    common_pass=self.common(a,rep),**outcome)
        return results


def summarize(rows):
    groups=defaultdict(list)
    for r in rows:
        key=tuple(r[k] for k in ("split","site","error","budget","method","replicate"))
        groups[key].append(r)
    table=[]
    for key,data in groups.items():
        issued=[r for r in data if r["recommended"]]
        harmful=sum(r["harmful"] for r in issued)
        n=len(data)
        found=[r["first_spatial_counterexample"] for r in data if r["first_spatial_counterexample"] is not None]
        table.append(dict(zip(("split","site","error","budget","method","replicate"),key,strict=True),
            histories=n,issued=len(issued),coverage=len(issued)/n,harmful=harmful,
            harm_rate=harmful/len(issued) if issued else None,common_issued=sum(r["common_pass"] is True for r in issued),
            active=sum(r["active"] for r in issued),strict=sum(r["strict"] for r in issued),
            strict_coverage=sum(r["strict"] for r in issued)/n,mean_cost_change=mean(r["cost_change"] for r in data),
            mean_usual_cost=mean(r["usual_cost"] for r in data),mean_actual_cost=mean(r["actual_cost"] for r in data),
            mean_completed_change=mean(r["completed_change"] for r in data),
            alert_tp=sum(r["alarm"] and r["alarm_truth"] for r in data),alert_fp=sum(r["alarm"] and not r["alarm_truth"] for r in data),
            alert_fn=sum(not r["alarm"] and r["alarm_truth"] for r in data),
            mean_calls=mean(r["native_calls"] for r in data),found_spatial=len(found),found_by_6=sum(i<=6 for i in found),
            found_by_12=sum(i<=12 for i in found),mean_first_spatial=mean(found) if found else None,
            prefix_unresolved=sum(r["status"]=="no_compatible_paid_prefix" for r in data)))
    return table


def csv_rows(path,rows):
    with path.open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows({k:("NA" if v is None else v) for k,v in r.items()} for r in rows)


def audit_purchases(campaign,trials):
    from crowd_control_agent.orchestration.budget_methods import branch_identity
    unique={}
    paid=0
    cohort_calls,cohort_branches,cohort_trials=Counter(),Counter(),Counter()
    bindings={}
    for entries in trials.values():
        for r in entries:
            key=r["split"],r["site"],r["history"]
            store=campaign.history_store(*key)
            expected_threads=campaign.participant_threads(*key)
            folder=store/"participants"/r["trial"]
            if store not in bindings:
                bindings[store]=sha(store/"design/registration.json"),sha(store/"evaluation_design/v2/registration.json")
            reg=read(folder/"registration.json")
            ledger=read(folder/"ledger.json") if (folder/"ledger.json").exists() else {}
            if len(ledger)>reg["budget"] or len(ledger)!=r["native_calls"] or (
                    r["method"]=="rule" and ledger) or reg["public"]!=r["public"] or (
                    (reg["design"],reg["rules"])!=bindings[store]):
                raise ValueError("Incorrect public input or native charge")
            cohort_calls[expected_threads]+=len(ledger)
            cohort_trials[expected_threads]+=1
            base_order=campaign.source.task(r["split"],r["site"],r["history"])["order"]
            started_confirmation=False
            for key,entry in ledger.items():
                q=entry["query"]
                rep=q["replicate"]
                if key!=digest([q["state"],q["past_load"],q["control"],rep,0]) or q["trial"]!=r["trial"]:
                    raise ValueError("Ledger query differs from its physical purchase")
                if rep not in range(10) or entry["order"]!=base_order+32+rep or (started_confirmation and rep<8):
                    raise ValueError("Reference leakage or search after confirmation")
                started_confirmation |= rep>=8
                path=(store/"probes"/r["split"][0]/digest(q["past_load"])[:12]/r["site"]/
                      f"h{r['history']:02d}"/digest(q["state"])/f"r{rep}"/"t0"/q["control"])
                if path not in unique:
                    raw,threads=native_row(path)
                    if threads!=expected_threads or raw["order"]!=entry["order"] or raw["database"]!=entry["database"]:
                        raise ValueError("Wrong reference-independent native order or thread count")
                    branch_identity(path,raw["database"],raw["order"],expected_threads)
                    cohort_branches[expected_threads]+=1
                    unique[path]=(raw["database"],digest(entry["response"]))
                if unique[path]!=(entry["database"],digest(entry["response"])):
                    raise ValueError("Two paid requests received different cached native evidence")
                paid+=1
    return dict(charged_calls=paid,distinct_participant_branches=len(unique),
                native_thread_groups={str(t):dict(submissions=cohort_trials[t],charged_calls=cohort_calls[t],
                    distinct_branches=cohort_branches[t]) for t in sorted(cohort_trials)})


def evaluate(args,campaign, *, native_workspace=None):
    from crowd_control_agent.orchestration.budget_trials import schedule, sealed_trial, trial_name
    if args.config:
        raise ValueError("The formal score covers the full registered comparison")
    if args.stage in ("verify","evaluate") and sha(args.reference)!=sha(campaign.root/campaign.cfg["reference"]):
        raise ValueError("Use the registered publication reference")
    folder=campaign.store
    enrolled=read(folder/"decisions.json")
    if enrolled["design"]!=sha(folder/"design/methods.json"):
        raise ValueError("The participant design changed before scoring")
    jobs=list(schedule(campaign))
    if enrolled["count"]!=len(jobs) or set(enrolled["trials"])!={trial_name(*j) for j in jobs}:
        raise ValueError("Expected every registered submission before scoring")
    grouped=defaultdict(list)
    for job in jobs:
        name=trial_name(*job)
        d=campaign.history_store(*job[:3])/"participants"/name
        if read(d/"method.seal")!=enrolled["trials"][name]:
            raise ValueError("Decision changed after the submissions were closed")
        r=sealed_trial(d)
        grouped[job[:3]].append(r)
    out=folder/("scores" if native_workspace is None else "scores_reference8")
    seal=out/"release.json"
    if args.stage in ("report","verify") or seal.exists():
        snapshot=read(seal)
        if snapshot["decisions"]!=sha(folder/"decisions.json") or any(sha(out/k)!=v for k,v in snapshot["files"].items()):
            raise ValueError("Changed score release")
        if args.stage=="verify":
            audit=audit_purchases(campaign,grouped)
            freeze(out/"verification.json",dict(**audit,release=sha(seal)))
            return dict(**snapshot,verification=audit)
        return snapshot
    with exclusive(out):
        def score_history(item):
            (split,site,h),trials = item
            path=out/split/site/f"h{h:02d}.json"
            binding=digest([r["decision"] for r in trials])
            if path.exists() and path.with_suffix(".seal").exists():
                data=read(path)
                if read(path.with_suffix(".seal"))!=sha(path) or data["decisions"]!=binding:
                    raise ValueError("Changed history score")
            else:
                reference=Reference(campaign,split,site,h,native_workspace)
                with worker():
                    truth=reference.outcomes(sorted({r["issued"] for r in trials}))
                history=[]
                for r in trials:
                    for rep in reference.orders:
                        history.append({**{k:r[k] for k in ("trial","split","site","history","error","budget","method",
                            "issued","status","native_calls","first_spatial_counterexample","first_joint_counterexample")},
                            "participant_threads":campaign.participant_threads(split,site,h), **truth[rep,r["issued"]]})
                data=dict(decisions=binding,rows=history)
                freeze(path,data)
                freeze(path.with_suffix(".seal"),sha(path))
                if native_workspace is not None:
                    print(f"Scored {split} {site} h{h:02d}: {len(history)} rows",file=sys.stderr,flush=True)
            return data["rows"]

        if native_workspace is None:
            worker=nullcontext
            histories=list(map(score_history,grouped.items()))
        else:
            from crowd_control_agent.orchestration.comparison import native_identity
            execution=dict(workers=REFERENCE_WORKERS,reference_threads=REFERENCE_THREADS,
                decisions=sha(folder/"decisions.json"), implementation=sha(Path(__file__)),
                native=native_identity(native_workspace,{"tasks":list(campaign.source.templates.values())}))
            freeze(out/"execution.json",execution)
            for split,site,h in grouped:
                Reference(campaign,split,site,h,native_workspace)
            prepare_gate_models(campaign,folder/f"reference{REFERENCE_THREADS}")
            with reference_scoring_capacity() as worker, ThreadPoolExecutor(max_workers=REFERENCE_WORKERS) as pool:
                ordered=sorted(grouped.items(),key=lambda item:item[0][0]!="test")
                futures={pool.submit(score_history,item):item[0] for item in ordered}
                computed={}
                try:
                    for future in as_completed(futures):
                        computed[futures[future]]=future.result()
                except BaseException:
                    for future in futures:
                        future.cancel()
                    raise
            histories=[computed[k] for k in grouped]
        rows=[r for history in histories for r in history]
        table=summarize(rows)
        freeze(out/"outcomes.json",rows)
        csv_rows(out/"scores.csv",table)
        freeze(out/"scores.json",table)
        expected=sum(len(campaign.cfg["orders"]["reference"][j[0]]) for j in jobs)
        if len(rows)!=expected or len({(r["trial"],r["replicate"]) for r in rows})!=expected:
            raise ValueError("Incomplete scoring denominator")
        release=dict(decisions=sha(folder/"decisions.json"),submissions=len(jobs),history_order_rows=expected,
            table_rows=len(table),files={k:sha(out/k) for k in ("outcomes.json","scores.csv","scores.json")})
        if native_workspace is not None:
            release["files"]["execution.json"]=sha(out/"execution.json")
        freeze(seal,release)
        return release
