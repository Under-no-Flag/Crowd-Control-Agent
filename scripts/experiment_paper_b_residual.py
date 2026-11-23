"""Run or verify the independent Paper B preset, from library preparation through reference scoring."""
import argparse
from pathlib import Path

from build_paper_b_residual_bank import finish, seal, simulate
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT, sha
from run_paper_b_residual_reference import CONFIG, run as reference
from run_paper_b_residual_validation import decide
from score_paper_b_residual_validation import score, score_event, verified_design, verified_prospective, verified_transfer, verify_files


def run(config, *, verify_only=False):
    cfg = load(config)
    bank, out = ROOT/cfg["bank"], ROOT/cfg["output"]
    if verify_only or (out/"score_audit.json").exists():
        return execute(config, cfg, bank, out, verify_only=True)
    import msvcrt
    out.mkdir(parents=True,exist_ok=True)
    with (out/"experiment.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError as error:
            raise RuntimeError(f"A writer already owns the experiment at {out}") from error
        return execute(config,cfg,bank,out,verify_only=(out/"score_audit.json").exists())


def execute(config, cfg, bank, out, *, verify_only):
    if not verify_only:
        seal(bank)
        if not (bank/"bank.json").exists():
            simulate(bank)
            finish(bank)
        if not (out/"public.json").exists():
            reference(config, "public")
        if not (out/"decision_seal.json").exists():
            decide(config)
    # Re-opening signed inputs is mandatory before resuming a stopped run.
    packets, _ = verified_design(out, bank, cfg, config)
    if not verify_only and not (out/"reference.json").exists():
        reference(config, "reference")
    if verify_only:
        prior = load(out/"score_audit.json")
        verify_files(out, prior["outputs"])
        verify_files(ROOT, load(out/"scores.json")["input_hashes"])
        if sha(ROOT/"scripts/score_paper_b_residual_validation.py")!=prior["code"] or sha(config)!=prior["config"]:
            raise ValueError("Scoring code or configuration changed")
        truth={"prospective":verified_prospective(out,cfg,bank,packets), "transfer":verified_transfer(ROOT/cfg["t10"])[0]}
        replay=[score_event(row,truth[row["panel"]][row["event"]],cfg["risk"]["queue_limit_people"],
                            cfg["loss"]["material_person_s"],cfg["loss"]["terminal_pending_s"])
                for row in load(out/"decisions.json") if row["panel"] in truth]
        if replay != load(out/"scored_events.json"):
            raise ValueError("Independent replay differed from the stored score")
    else:
        score(config)
    print(out/"scores.json", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    run(args.config.resolve(), verify_only=args.verify_only)
