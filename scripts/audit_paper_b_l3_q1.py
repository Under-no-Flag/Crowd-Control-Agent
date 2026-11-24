"""Isolate the Q1 service inequality on each paired native matrix; decisions are already fixed."""
import csv
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from statistics import mean
import subprocess
from tempfile import TemporaryDirectory

from paper_b_pilot import sha
from run_paper_b_bund_direction import load
from run_paper_b_l3_order_bank import paths
from run_paper_b_l3_shared_service import unchanged


FULL,PANEL,OUT,_=paths()
A,W=PANEL["actions"],FULL["worlds"]
BAND,LIMIT=FULL["material_person_s"],FULL["research_limit_people"]


def bounds(matrix,worlds,action):
    base=A[0]
    paired=[matrix[w][action]["total_J"]-matrix[w][base]["total_J"] for w in worlds]
    point=paired[0]
    robust=max(paired)
    unmatched=max(matrix[w][action]["total_J"] for w in worlds)-min(matrix[w][base]["total_J"] for w in worlds)
    if not point<=robust<=unmatched:
        raise ValueError("Invalid Q1 cost bound")
    return point,unmatched,robust


def diagnostics(cells,worlds,limit=LIMIT):
    excess=[]
    counts=dict(histories=len(cells),nondefault_cells=0,point_service_false_accept=0,
                unmatched_service_false_reject=0,point_joint_false_accept=0,unmatched_joint_false_reject=0,
                point_service_affected_histories=0,unmatched_service_affected_histories=0,
                any_world_all_spatially_exceed=0,all_worlds_all_spatially_exceed=0)
    for history,matrix in cells.items():
        any_point=any_unmatched=False
        saturated=[all(max(matrix[w][a]["peaks"])>limit for a in A) for w in worlds]
        counts["any_world_all_spatially_exceed"]+=int(any(saturated))
        counts["all_worlds_all_spatially_exceed"]+=int(all(saturated))
        for a in A[1:]:
            point,unmatched,paired=bounds(matrix,worlds,a)
            local_pass=[max(matrix[w][a]["peaks"])<=limit for w in worlds]
            point_only=point<=BAND<paired
            unmatched_only=paired<=BAND<unmatched
            point_joint=point<=BAND and local_pass[0]
            paired_joint=paired<=BAND and all(local_pass)
            counts["nondefault_cells"]+=1
            counts["point_service_false_accept"]+=int(point_only)
            counts["unmatched_service_false_reject"]+=int(unmatched_only)
            counts["point_joint_false_accept"]+=int(point_joint and not paired_joint)
            counts["unmatched_joint_false_reject"]+=int(unmatched_only and all(local_pass))
            any_point|=point_only
            any_unmatched|=unmatched_only
            excess.append(unmatched-paired)
        counts["point_service_affected_histories"]+=int(any_point)
        counts["unmatched_service_affected_histories"]+=int(any_unmatched)
    counts.update(unmatched_strictly_wider=sum(v>0 for v in excess), unmatched_excess_min=min(excess),
                  unmatched_excess_mean=mean(excess),unmatched_excess_max=max(excess))
    return counts


def paired_changes(cells,limit=LIMIT):
    """Compare a candidate with the incumbent in the same history and future."""
    peak_delta=[]
    service_delta=[]
    newly_over=back_within=0
    for matrix in cells.values():
        for actions in matrix.values():
            base=actions[A[0]]
            baseline_peak=max(base["peaks"])
            for a in A[1:]:
                candidate=actions[a]
                peak=max(candidate["peaks"])
                peak_delta.append(peak-baseline_peak)
                service_delta.append(candidate["total_J"]-base["total_J"])
                newly_over+=int(baseline_peak<=limit<peak)
                back_within+=int(peak<=limit<baseline_peak)
    return dict(comparisons=len(peak_delta),peak_lower=sum(v<0 for v in peak_delta),
                peak_equal=peak_delta.count(0),peak_higher=sum(v>0 for v in peak_delta),
                peak_delta_people=[min(peak_delta),max(peak_delta)],newly_over=newly_over,back_within=back_within,
                service_gain_beyond_band=sum(v < -BAND for v in service_delta),
                service_loss_beyond_band=sum(v > BAND for v in service_delta))


def decision_audit():
    from evaluate_paper_b_l3_full import verify

    verify(OUT/"decision_seal.json")
    rows=load(OUT/"confirmation.json")
    work={w:{a:dict(total_J=mean(r["total_J"] for r in rows if r["world"]==w and r["action"]==a),
                    peaks=[mean(r["peaks"][j] for r in rows if r["world"]==w and r["action"]==a) for j in range(2)])
             for a in A} for w in W}
    decisions=load(OUT/"q1_decisions.json")
    for r in decisions:
        if "bounds" in r:
            tested_worlds=W[:1] if r["method"]=="point" else W
            if r["bounds"][A[0]]!=0:
                raise ValueError("The incumbent must have zero additional service loss")
            for a in A[1:]:
                p,u,b=bounds(work,W,a)
                if abs(r["bounds"][a]-dict(point=p,unpaired=u,paired=b)[r["method"]])>1e-6:
                    raise ValueError("Frozen Q1 policy differs from reconstructed native cell means")
            menu=[a for a in A if r["bounds"][a]<=BAND and all(max(work[w][a]["peaks"])<=LIMIT for w in tested_worlds)]
            if menu!=r["menu"] or (menu and r["action"] not in menu) or (not menu and r["action"] is not None):
                raise ValueError("Frozen Q1 menu differs from reconstructed joint constraints")
        elif r["menu"] or r["action"] is not None:
            raise ValueError("Unsupported history produced a Q1 recommendation")
    return diagnostics({"work":work},W)


def residual_audit():
    designs=load(OUT/"decisions.json")
    src={p["trace"]:p["digest"] for p in designs if p["method"]=="residual"}
    residuals={}
    for path,digest in src.items():
        if sha(Path(path))!=digest:
            raise ValueError("Signed query receipt changed")
        trace=load(Path(path))
        for r in trace["search"]["trace"]:
            if abs(r["dJ"]-r["coarse_dJ"]-r["residual_dJ"])>1e-6 or any(
                    abs(g-c-z)>1e-6 for g,c,z in zip(r["g"],r["coarse_g"],r["residual_g"],strict=True)):
                raise ValueError("Incorrect microscopic residual")
            key=r["world"],r["action"],r["seed"]
            values=r["residual_g"],r["residual_dJ"]
            if key in residuals and residuals[key]!=values:
                raise ValueError("Same native observation produced inconsistent residuals")
            residuals[key]=values
    if not residuals:
        return None
    g=[z for local,cost in residuals.values() for z in local]
    cost=[v for local,v in residuals.values()]
    return dict(distinct_work_queries=len(residuals),observed_spatial_residual_people=[min(g),max(g)],
                paired_service_residual_person_s=[min(cost),max(cost)])


def control_audit(panels):
    """Count measured route changes across unique simulations, including the incumbent."""
    files=set()
    counts={}
    for phase,rows in panels.items():
        rerouted_controls=rerouted_incumbents=controls=violations=0
        minimum=None
        for c in rows:
            path=Path(c["database"]).resolve()
            if path in files:
                raise ValueError(f"Native branch counted in two study cells: {path}")
            files.add(path)
            report=load(path.parent/"run_report.json")
            changed=path.parent.name!=A[0]
            measured=sum(report["rerouted"])>0
            controls+=int(changed)
            rerouted_controls+=int(changed and measured)
            rerouted_incumbents+=int(not changed and measured)
            violations+=report["observed_gate_violations"]
            minimum=c["minimum"] if minimum is None else min(minimum,c["minimum"])
        counts[phase]=dict(branches=len(rows),nondefault_branches=controls,
                           nondefault_with_rerouting=rerouted_controls,incumbent_with_rerouting=rerouted_incumbents,
                           observed_gate_violations=violations,minimum_population=minimum)
    return counts


def order_realization(work_rows, archive, reference):
    """Compare measured service histories after application order changes."""
    def fingerprint(cell):
        folder=Path(cell["database"]).parent
        cut=load(folder.parent.parent/"effective_config.json")["cutoff_s"]
        with (folder/"frames.csv").open(newline="") as source:
            rows=[(int(r["second"]),int(r["up_arrivals"]),int(r["down_arrivals"]),int(r["unfinished_first_trips"]))
                  for r in csv.DictReader(source) if cut<int(r["second"])<=cut+FULL["horizon_s"]]
        if [row[0] for row in rows]!=list(range(cut+1,cut+FULL["horizon_s"]+1)):
            raise ValueError("Incomplete service history in the order audit")
        return hashlib.sha256(json.dumps(rows).encode("ascii")).digest()

    groups={}
    for r in work_rows:
        groups.setdefault((r["world"],r["action"]),set()).add(fingerprint(r))
    distinct=[len(v) for v in groups.values()]
    differences=[fingerprint(c)!=fingerprint(archive[h][w][a]) for h,m in reference.items()
                 for w,actions in m.items() for a,c in actions.items()]
    return dict(working_world_action_groups=len(groups),distinct_work_histories_per_group=[min(distinct),max(distinct)],
                reference_branches=len(differences),reference_changed_service_history=sum(differences))


def issue_occupancy():
    """Measure the state just before the policy could act, using the primary SDK grid."""
    from evaluate_paper_b_l3_full import CONSOLE, F, READER, reference_prefix

    histories=[FULL["working_template"],*[r["seed"] for r in load(F/"public.json")["histories"]]]
    results={}
    with TemporaryDirectory() as temporary:
        work=Path(temporary)
        requests=[]
        for h in histories:
            branch=reference_prefix(h)
            frame=load(branch.parent.parent/"effective_config.json")["cutoff_s"]-1
            db=(branch/"behavior.mmdb").resolve()
            digest=sha(db)
            changes=work/(h+"_floors.json")
            with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as con:
                rows=con.execute("select AgentID, FirstFrame, CurrentFloor from CurrentFloorStatesRTree "
                                 "where FirstFrame<=? order by FirstFrame", (frame,))
                changes.write_text(json.dumps(rows.fetchall()),encoding="utf8")
            requests.append(dict(database=str(db),sha256=digest,cell_m=FULL["cell_m"],frames=[frame],
                                 floor_changes=str(changes),output=str(work/(h+".json"))))
        req=work/"tasks.json"
        req.write_text(json.dumps(requests),encoding="utf8")
        completed=subprocess.run([str(CONSOLE),"--project",str(CONSOLE.parent/"Examples/Journey_Simple.mm"),
                                  "--scriptfile",str(READER)],env=dict(os.environ,L3_FLOOR_PEAK_TASK=str(req)),
                                 cwd=work,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW)
        if completed.returncode:
            raise RuntimeError(completed.stdout[-1500:].decode(errors="replace")+completed.stderr[-1500:].decode(errors="replace"))
        for h,r in zip(histories,requests,strict=True):
            v=load(Path(r["output"]))
            if v["source"]!=r["sha256"] or v["cell_m"]!=FULL["cell_m"] or [row[0] for row in v["rows"]]!=r["frames"]:
                raise ValueError("Incorrect issue-time source, resolution or frame")
            _,p1,p2,_,_=v["rows"][0]
            results[h]=dict(maximum_cell_people=max(p1,p2),exceeds=max(p1,p2)>LIMIT,source=r["sha256"])
    return results


def write_result_tables(audit, issue):
    """Update only the generated results block in the study record."""
    from paper_b_pilot import ROOT

    panels = ("factorial", "reference")
    scores = {}
    mechanisms = {}
    decision_seal = sha(OUT / "decision_seal.json")
    for name in panels:
        result = load(OUT / f"{name}_scores.json")
        mechanisms[name] = load(OUT / f"{name}_mechanisms.json")
        if result["decision_seal"] != decision_seal or result["inventory"] != audit[name+"_hash"]:
            raise ValueError("Decision or inventory differs between the Q1 audit and study scores")
        scores[name] = result["summary"]

    controls = audit["native_controls"]
    total = sum(c["branches"] for c in controls.values())
    changed = sum(c["nondefault_branches"] for c in controls.values())
    applied = sum(c["nondefault_with_rerouting"] for c in controls.values())
    violations = sum(c["observed_gate_violations"] for c in controls.values())
    minimum = min(c["minimum_population"] for c in controls.values())
    lines = ["## 原生仿真结果", "",
             f"共核对 {total} 个不同的原生措施分支。情景库 {controls['factorial']['branches']} 个，"
             f"搜索 {controls['search']['branches']} 个，终审 {controls['confirmation']['branches']} 个，"
             f"封存后参考 {controls['reference']['branches']} 个。全程最低在场 {minimum:,} 人。"
             f"{applied}/{changed} 个方向组织分支记录到实际改道，通行方向违规记录为 {violations}。"
             "[扩展情景库索引](../../artifacts/paper_b_baselines/l3_service_factorial_20261124_v1/full/factorial_inventory.json) · "
             "[参考分支索引](../../artifacts/paper_b_baselines/l3_service_factorial_20261124_v1/full/reference_inventory.json) · "
             "[决策封存](../../artifacts/paper_b_baselines/l3_service_factorial_20261124_v1/full/decision_seal.json)", ""]
    public = [v for h,v in issue.items() if h != FULL["working_template"]]
    work = issue[FULL["working_template"]]
    lines.append(f"措施启用前的最后一帧，{sum(v['exceeds'] for v in public)}/{len(public)} 段评估历史超过研究空间上限。"
                 f"工作模板该帧的最大单格人数为 {work['maximum_cell_people']}。评价窗内记录的是绝对空间超限，"
                 "措施的相对服务影响另按同一未来的代价差计算。"
                 "[截点复核](../../artifacts/paper_b_baselines/l3_service_factorial_20261124_v1/full/issue_spatial_audit.json)")
    order=audit["order_realization"]
    low,high=order["distinct_work_histories_per_group"]
    distinct=str(low) if low==high else f"{low} 至 {high}"
    lines.extend(["", f"对照评价窗内逐秒的双向首次完成数和未完成数，{order['working_world_action_groups']} 个工作世界与措施组合中，"
                  f"每个组合的七个随机次序产生 {distinct} 种不同的服务轨迹。封存后的新次序有 "
                  f"{order['reference_changed_service_history']}/{order['reference_branches']} 个参考分支的服务轨迹与同历史、同世界、同措施的既有次序不同。"])
    residual = audit["actual_residual"]
    if residual:
        lo, hi = residual["observed_spatial_residual_people"]
        low_cost, high_cost = residual["paired_service_residual_person_s"]
        lines.extend(["", f"完整法在 {residual['distinct_work_queries']} 个不同的搜索分支上用原生输出减去守恒底数。"
                      f"空间残差范围为 {lo:,.1f} 至 {hi:,.1f} 人，同情景相对服务损失的残差范围为 "
                      f"{low_cost:,.1f} 至 {high_cost:,.1f} 人秒。"])
    lines.extend(["", "### 两种匿名场景判据在 L3 的复验", "",
                  "互斥要求两个世界各有达标措施且可行集合无交集。严格折中要求三个措施共同达标、局部最优不同，"
                  "且最小化最坏后悔会选出异于等权平均最优、在两个世界均未排第一的措施。各行可以复用同一段历史。", "",
                  "| 历史与相容世界 | 历史数 | 出现互斥 | 出现严格折中 | 两个世界里全部措施均超过研究空间上限 |",
                  "|---|---:|---:|---:|---:|"])
    pairs = [("factorial", "hidden_timing", "只改变需求次序"), ("factorial", "hidden_dwell", "只改变驻留"),
             ("factorial", "hidden_timing_with_dwell", "延后驻留后改变需求次序"),
             ("factorial", "hidden_dwell_with_timing", "改变需求次序后延后驻留"),
             ("factorial", "joint", "历史扩展库，两因素同时改变"), ("reference", "joint", "封存后参考，两因素同时改变")]
    for panel, pair, label in pairs:
        family = mechanisms[panel]["signatures"][pair]
        blocked = audit[panel][pair]["all_worlds_all_spatially_exceed"]
        lines.append(f"| {label} | {len(family)} | {sum(r['disjoint'] for r in family)} | "
                     f"{sum(r['strict_compromise'] for r in family)} | {blocked} |")

    lines.extend(["", "按同一历史、同一未来对照非常规措施与常规措施，逐次计算两楼层最大单格人数的差。"
                  "同一次比较的峰值可能落在不同格子。下表将峰值变化、研究门槛穿越和服务差异分别计数。", "",
                  "| 数据 | 措施对照数 | 峰值下降 / 持平 / 上升 | 峰值差范围（人） | 由达标转超限 / 由超限转达标 | 服务改善 / 损失超过 2,000 人秒 |",
                  "|---|---:|---:|---:|---:|---:|"])
    for panel, label in (("factorial", "扩展库全部四个世界"), ("reference", "封存后参考两个世界")):
        c=audit["paired_changes"][panel]
        lo,hi=c["peak_delta_people"]
        lines.append(f"| {label} | {c['comparisons']} | {c['peak_lower']} / {c['peak_equal']} / {c['peak_higher']} | "
                     f"{lo:+d} 至 {hi:+d} | {c['newly_over']} / {c['back_within']} | "
                     f"{c['service_gain_beyond_band']} / {c['service_loss_beyond_band']} |")

    lines.extend(["", "### Q1 的服务损失上界与实际判别", "",
                  "每格是一项非常规措施在一段历史上的判别。以同情景配对的最坏服务增量为准，"
                  "单点误收指单点通过但配对超限，非配对多拒指配对通过但非配对超限。“联合”同时检查服务和空间门槛。"
                  "末列为非配对上界减去配对上界的范围，单位为人秒。", "",
                  "| 数据与隐藏因素 | 措施格 | 服务单点误收 | 服务非配对多拒 | 联合单点误收 | 联合非配对多拒 | 上界差范围 |",
                  "|---|---:|---:|---:|---:|---:|---:|"])
    comparisons = [("终审工作模板，两因素", audit["working_confirmation"])]
    comparisons.extend((label, audit[panel][pair]) for panel,pair,label in pairs)
    for label, c in comparisons:
        lines.append(f"| {label} | {c['nondefault_cells']} | {c['point_service_false_accept']} | "
                     f"{c['unmatched_service_false_reject']} | {c['point_joint_false_accept']} | "
                     f"{c['unmatched_joint_false_reject']} | {c['unmatched_excess_min']:,.1f} 至 {c['unmatched_excess_max']:,.1f} |")

    lines.extend(["", "### 签发建议与执行后果", "",
                  "在六段已知历史中，签发使用工作数据，评分用各段自己的两个相容世界。误收和漏收按措施项累计，"
                  "执行超限包含回退常规措施的后果。", "",
                  "| 已知历史的判法 | 直接签发 | 实际改变 | 误收菜单项 | 漏收菜单项 | 执行任一指标超限 |",
                  "|---|---:|---:|---:|---:|---:|"])
    for label,key in (("Q1 单点", "Q1/point"), ("Q1 非配对", "Q1/unpaired"),
                      ("Q1 配对", "Q1/paired"), ("主预算完整法", "primary/residual")):
        s = scores["factorial"][key]
        lines.append(f"| {label} | {s['issued']}/{s['histories']} | {s['new_histories']}/{s['histories']} | "
                     f"{s['false_accept']} | {s['missed']} | {s['all_harms']}/{s['worlds']} |")

    lines.extend(["",
                  "封存后参考包含两段已知历史，每段一个新随机次序和两个相容世界。两段共用同一个新次序种子。"
                  "每法有四个按实际行动评分的后果。改变措施按历史计，执行空间超限和服务超限按后果计。"
                  "仅实施新措施的条件超限率以实际改变措施的后果为分母。工作查询可被不同方法和历史复用。", "",
                  "| 方法 | 预算 | 两段历史直接签发 | 实际改变 | 执行空间超限 | 执行服务超限 | 新措施条件超限 | 工作查询数 |",
                  "|---|---|---:|---:|---:|---:|---:|---:|"])
    labels = dict(rule="固定规则", point="单点", mean="等权平均", unpaired="非配对区间", blackbox="黑箱代理",
                  uniform="均匀分配", ocba="OCBA 预算分配", residual="守恒底数＋微观残差", paired="同情景配对")
    registered = load(ROOT / FULL["parent"])["methods"]
    for budget, methods in (("Q1", ("point", "unpaired", "paired")), ("primary", registered), ("limited", registered)):
        for method in methods:
            s = scores["reference"][f"{budget}/{method}"]
            condition = f"{s['new_harms']}/{s['new_den']}" if s["new_den"] else "NA（0 个后果）"
            count = "共用终审数据" if budget=="Q1" else str(s["calls"])
            name = {"Q1":"Q1 固定信息", "primary":"主", "limited":"低"}[budget]
            lines.append(f"| {labels[method]} | {name} | {s['issued']}/{s['histories']} | {s['new_histories']}/{s['histories']} | "
                         f"{s['density_exceed']}/{s['worlds']} | {s['service_exceed']}/{s['worlds']} | {condition} | {count} |")
    lines.extend(["", "两组评分分别保留历史级的签发、默认行动以及各世界的执行后果。"
                  "[历史扩展库评分](../../artifacts/paper_b_baselines/l3_service_factorial_20261124_v1/full/factorial_scores.json) · "
                  "[封存后参考评分](../../artifacts/paper_b_baselines/l3_service_factorial_20261124_v1/full/reference_scores.json) · "
                  "[Q1 复算和措施核验](../../artifacts/paper_b_baselines/l3_service_factorial_20261124_v1/full/q1_inequality_audit.json)"])
    document = ROOT / "doc/record/2026-11-24_外滩L3观测相容情景与Q1原生检验.md"
    start, end = "<!-- L3_RESULTS_BEGIN -->", "<!-- L3_RESULTS_END -->"
    old = document.read_text(encoding="utf8")
    if old.count(start) != old.count(end) or old.count(start) > 1 or (start in old and old.index(start)>old.index(end)):
        raise ValueError("Invalid generated results markers in the study record")
    before, _, tail = old.partition(start)
    after = tail.partition(end)[2] if tail else "\n"
    updated = before.rstrip()+"\n\n"+start+"\n\n"+"\n".join(lines)+"\n\n"+end+after
    if updated != old:
        temporary = document.with_suffix(".md.partial")
        with temporary.open("w", encoding="utf8") as stream:
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.replace(document)


def run():
    result=dict(working_confirmation=decision_audit(),actual_residual=residual_audit(),paired_changes={})
    panels={role:load(OUT/(role+".json")) for role in ("search","confirmation")}
    inventories={}
    for panel in ("factorial","reference"):
        cells=load(OUT/(panel+"_inventory.json"))
        inventories[panel]=cells
        info=load(OUT/(panel+"_mechanisms.json"))
        if sha(OUT/(panel+"_inventory.json"))!=info["inventory_hash"]:
            raise ValueError("Evaluated native inventory changed")
        pairs=dict(joint=W)
        if panel=="factorial":
            pairs.update(PANEL["pairs"])
        result[panel]={name:diagnostics(cells,worlds) for name,worlds in pairs.items()}
        result["paired_changes"][panel]=paired_changes(cells)
        result[panel+"_hash"]=info["inventory_hash"]
        panels[panel]=[c for matrix in cells.values() for actions in matrix.values() for c in actions.values()]
    result["native_controls"]=control_audit(panels)
    result["order_realization"]=order_realization(panels["search"]+panels["confirmation"],
                                                inventories["factorial"],inventories["reference"])
    unchanged(OUT/"q1_inequality_audit.json",result)
    issue=issue_occupancy()
    unchanged(OUT/"issue_spatial_audit.json",issue)
    write_result_tables(result,issue)


if __name__=="__main__":
    run()
