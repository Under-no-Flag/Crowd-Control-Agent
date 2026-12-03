"""Publish the verified Paper B tables and a portable, pseudonymous purchase ledger."""
import csv
import json
import math
from collections import defaultdict
from runpy import run_path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from crowd_control_agent.provenance import digest, read, sha, write


STEM="2026-12-02_八方法同预算"
LABELS={"station":"双端车站","gorge":"窄桥景区","bund_waterfront":"常规外滩"}
UNITS={"station":"闸前人秒","gorge":"负离园人数","bund_waterfront":"加权受阻人秒"}
METHOD_TITLES={"rule":"Threshold rule","point":"Single scenario","mean":"Mean cost","unpaired":"Unpaired worst case",
               "blackbox":"Neural surrogate","uniform":"Uniform sampling","ocba":"Fixed-pool OCBA","residual":"Residual search"}


def json_line(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"


def archive_entry(archive,name,content):
    info=ZipInfo(name,date_time=(2026,12,2,0,0,0))
    info.compress_type=ZIP_DEFLATED
    archive.writestr(info,content.encode("utf-8"))


def dense_budget_totals(table):
    """Pool history counts within one development order. Keep site-specific costs in their own units."""
    totals={}
    for r in table:
        if r["split"]!="development":
            continue
        if r["replicate"]!=0:
            raise ValueError("Expected one enrolled development reference order")
        key=r["method"],r["error"],r["budget"]
        cell=totals.setdefault(key,dict(histories=0,issued=0,harmful=0,found_spatial=0,calls=0))
        for field in ("histories","issued","harmful","found_spatial"):
            cell[field]+=r[field]
        cell["calls"]+=round(r["mean_calls"]*r["histories"])
    return totals


def record_tables(campaign,table,verified,manifest):
    lookup={(r["split"],r["site"],r["budget"],r["error"],r["method"],r["replicate"]):r for r in table}
    cfg=campaign.cfg
    lines=["## 已封存评测结果","",
        f"全部 {manifest['submissions']:,} 份方法决策已封存并完成 {manifest['history_order_rows']:,} 行评分。各方法合计扣费 "
        f"{verified['charged_calls']:,} 次，复用后对应 {verified['distinct_participant_branches']:,} 个独立的参与方原生分支。"
        "留出的两个次序对应同一份决策。下表以原始人数给出有害建议的分子分母，代价按照每段历史实际执行后的差值取平均。",
        "",f"[全部分场景、误差、预算与次序的评分表](assets/{STEM}分场景评分.csv) · "
        f"[逐题决策、购买顺序、原生回执摘要及独立评分](assets/{STEM}逐题证据.zip) · "
        f"[完整性核验摘要](assets/{STEM}评测结果.json)",""]
    attempts=manifest["verification"]
    lines.extend(["### 仿真线程与历史分组","",
        "每段历史的八种方法、两种误差和全部预算共享参与方线程设置。独立评分另外记录生成实际后果的线程数，同一段历史的两种未来次序和措施对照使用同一设置。原封存情景库提供共同达标和全措施超载的参照标签。","",
        "| 样本 | 场景 | 参与方线程 | 历史数 | 独立评分线程（历史数） |",
        "| --- | --- | ---: | ---: | --- |"])
    for group in manifest["cohorts"]:
        refs="、".join(f"{t}（{n}）" for t,n in group["reference_threads"].items())
        sample="常规留出" if group["split"]=="test" else "中档开发"
        lines.append(f"| {sample} | {LABELS[group['site']]} | {group['participant_threads']} | {group['histories']} | {refs} |")
    lines.extend(["",f"[分线程、分场景的完整评分表](assets/{STEM}分线程评分.csv) · "
        "[线程分组登记与旧 h07 排除清单摘要](assets/2026-12-03_八方法同预算线程分组登记.json)",""])
    lines.extend([f"参与方原生档案包含 {attempts['all_native_probe_runs']:,} 个完成审计的物理分支，独立评分另补 "
                  f"{attempts['new_scoring_simulations']:,} 个分支。原生程序另有 {attempts['interrupted_native_runs']} 次运行和 "
                  f"{attempts['interrupted_native_audits']} 次输出审计在取得完整回执前中断。中断尝试单列计算，每种方法仍按取得的有效查询逐笔扣费。",""])
    def harm(r):
        return f"{r['harmful']}/{r['issued']}" if r["issued"] else "NA（0 次推荐）"
    lines.extend(["### 39 段常规留出的推荐总数与有害建议","",
        "同一份建议在两个未来次序上分别评分。表内的有害和严格受益数均按次序 0、1 排列，每个计数轨道的覆盖率分母均为 39 段。各场景不同单位的物理代价见后面的分场景结果。",""])
    for budget in cfg["budgets"]["test"]:
        lines.extend([f"**每段最多 {budget} 次查询**","",
            "| 方法 | 零误差推荐 | 零误差有害 / 推荐 | 零误差严格受益 | ±15% 推荐 | ±15% 有害 / 推荐 | ±15% 严格受益 |",
            "| --- | ---: | --- | ---: | ---: | --- | ---: |"])
        for method in cfg["methods"]:
            cells=[method]
            for error in cfg["errors"]:
                orders=[]
                for rep in (0,1):
                    panel=[lookup["test",site,budget,error,method,rep] for site in LABELS]
                    orders.append({k:sum(r[k] for r in panel) for k in ("histories","issued","harmful","strict")})
                a,b=orders
                if (a["histories"],a["issued"])!=(b["histories"],b["issued"]) or a["histories"]!=sum(cfg["histories"]["test"].values()):
                    raise ValueError("Both references must score the same submitted actions on every main history")
                cells.extend([f"{a['issued']}/{a['histories']}",f"{harm(a)}、{harm(b)}" if a["issued"] else "NA",
                              f"{a['strict']}、{b['strict']}"])
            lines.append("| "+" | ".join(cells)+" |")
        lines.append("")
    for site,label in LABELS.items():
        lines.extend([f"### {label}常规留出",""])
        for budget in cfg["budgets"]["test"]:
            for error in cfg["errors"]:
                pair="±15%" if error else "零误差"
                lines.extend([f"<details><summary>预算 {budget} 次，{pair}</summary>","",
                    f"| 方法 | 推荐 / 历史 | 有害建议 r0、r1 | 实际严格收益数 r0、r1 | 平均代价变化（{UNITS[site]}）r0、r1 | 告警命中 / 误报 / 漏报 r0、r1 | 平均实耗 |",
                    "| --- | ---: | --- | ---: | ---: | --- | ---: |"])
                for m in cfg["methods"]:
                    a,b=[lookup["test",site,budget,error,m,k] for k in (0,1)]
                    alarms=lambda r: f"{r['alert_tp']}/{r['alert_fp']}/{r['alert_fn']}"
                    lines.append(f"| {m} | {a['issued']}/{a['histories']} | {harm(a)}、{harm(b)} | "
                        f"{a['strict']}、{b['strict']} | {a['mean_cost_change']:.2f}、{b['mean_cost_change']:.2f} | "
                        f"{alarms(a)}、{alarms(b)} | {a['mean_calls']:.1f} |")
                lines.extend(["","</details>",""])
    lines.extend(["### 中档查询效率","",
        "每格依次列零误差和 ±15% 下，预算内从非常规措施实测到空间越限的历史数。图表和逐题查询顺序使用相同的参与方计量记录。",
        "",f"![中档各方法实际发现空间反例的段数](assets/{STEM}中档反例发现.png)","",
        "| 场景 | 方法 | B=6 | B=12 | B=18 | B=24 | B=36 |","| --- | --- | ---: | ---: | ---: | ---: | ---: |"])
    for site,label in LABELS.items():
        for m in cfg["methods"]:
            pairs=[]
            for budget in cfg["budgets"]["development"]:
                a,b=[lookup["development",site,budget,e,m,0] for e in cfg["errors"]]
                pairs.append(f"{a['found_spatial']}、{b['found_spatial']}")
            lines.append("| "+" | ".join((f"{label}（{a['histories']} 段）",m,*pairs))+" |")
    totals=dense_budget_totals(table)
    lines.extend(["","### 中档预算、推荐与有害建议","",
        "图中每个点汇总同一预算和计数误差下的 15 段开发历史。覆盖率为发出非常规建议的段数除以 15，有害率为有害建议数除以实际推荐数。零次推荐的有害率为 NA，曲线在该预算留空。",
        "",f"![八种方法的中档预算、推荐覆盖率和推荐中有害率](assets/{STEM}中档预算曲线.png)","",
        f"[可编辑矢量图](assets/{STEM}中档预算曲线.svg)",""])
    for error in cfg["errors"]:
        lines.extend(["<details><summary>"+("±15% 计数误差" if error else "零计数误差")+"的中档预算明细</summary>","",
            "| 方法 | 每段上限 | 推荐 / 历史 | 有害 / 推荐 | 实测到空间反例的历史数 | 实际扣费 / 总上限 |",
            "| --- | ---: | ---: | ---: | ---: | ---: |"])
        for method in cfg["methods"]:
            for budget in cfg["budgets"]["development"]:
                r=totals[method,error,budget]
                lines.append(f"| {method} | {budget} | {r['issued']}/{r['histories']} | {harm(r)} | "
                             f"{r['found_spatial']}/{r['histories']} | {r['calls']}/{budget*r['histories']} |")
        lines.extend(["","</details>",""])
    path=campaign.root/"doc/record/2026-12-02_论文B八方法同预算主库与中档评测.md"
    body=path.read_text(encoding="utf-8").split("\n## 已封存评测结果\n")[0]
    path.write_text(body.rstrip()+"\n\n"+"\n".join(lines)+"\n",encoding="utf-8")


def efficiency_figure(path,table,config):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    import numpy as np

    font=next((f for f in ("Microsoft YaHei","Noto Sans CJK SC","SimHei") if f in
               {x.name for x in matplotlib.font_manager.fontManager.ttflist}),None)
    if font:
        plt.rcParams["font.family"]=font
    rows={(r["site"],r["error"],r["method"],r["budget"]):r for r in table if r["split"]=="development"}
    methods=config["methods"]
    budgets=config["budgets"]["development"]
    palette=LinearSegmentedColormap.from_list("witness",["#f7faf9","#d5e6e1","#6d9e92","#15534e"])
    fig,axes=plt.subplots(2,3,figsize=(9.3,6.1),layout="constrained")
    for i,error in enumerate(config["errors"]):
        for j,site in enumerate(LABELS):
            ax=axes[i,j]
            cells=[[rows[site,error,method,b] for b in budgets] for method in methods]
            data=np.array([[r["found_spatial"]/r["histories"] for r in line] for line in cells])
            ax.imshow(data,vmin=0,vmax=1,cmap=palette,aspect="auto",interpolation="nearest")
            for iy,line in enumerate(cells):
                for ix,r in enumerate(line):
                    ax.text(ix,iy,str(r["found_spatial"]),ha="center",va="center",fontsize=8,
                            color="white" if data[iy,ix]>.64 else "#162724")
            ax.set_title(f"{LABELS[site]}（{cells[0][0]['histories']} 段） · "+("零误差" if error==0 else "±15%"),fontsize=10)
            ax.set_xticks(range(len(budgets)),budgets)
            ax.set_yticks(range(len(methods)),methods if j==0 else [""]*len(methods))
            ax.tick_params(length=0,labelsize=8)
            if i==1:
                ax.set_xlabel("查询预算",fontsize=9)
            for spine in ax.spines.values():
                spine.set_visible(False)
    fig.suptitle("中档历史中，方法在预算内实测到非常规措施空间超限的段数",fontsize=13)
    fig.savefig(path,dpi=600,facecolor="white")
    plt.close(fig)


def budget_frontier(campaign,table,png,svg):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    style=run_path(str(campaign.root/"Writing/figures/experiment_style.py"))
    totals=dense_budget_totals(table)
    budgets=campaign.cfg["budgets"]["development"]
    colors={"issued":"#226b67","harmful":"#986224"}
    tracks={0:("-","o"),.15:("--","s")}
    with plt.style.context(style["STYLE_PATH"]),plt.rc_context({"svg.hashsalt":"paper-b-budget-frontier"}):
        fig,axes=plt.subplots(2,4,figsize=style["figure_size"]("full",102),sharex=True,sharey=True)
        for panel,method in zip(axes.flat,campaign.cfg["methods"],strict=True):
            any_issued=False
            for error in campaign.cfg["errors"]:
                linestyle,marker=tracks[error]
                rows=[totals[method,error,b] for b in budgets]
                any_issued |= any(r["issued"] for r in rows)
                for numerator,denominator in (("issued","histories"),("harmful","issued")):
                    values=[100*r[numerator]/r[denominator] if r[denominator] else math.nan for r in rows]
                    panel.plot(budgets,values,linestyle=linestyle,marker=marker,color=colors[numerator],
                               markerfacecolor="none" if error else colors[numerator],markersize=3.8 if error else 2.6,
                               markeredgewidth=style["MARKER"]["edge"])
            if not any_issued:
                panel.text(.5,.53,"Harm rate NA",transform=panel.transAxes,ha="center",va="center",
                           color=style["INK"]["muted"],fontsize=style["FONT"]["note"])
            panel.set_title(METHOD_TITLES[method])
            panel.set_xticks(budgets,budgets)
            panel.set_yticks([0,50,100])
            panel.set_ylim(-7,107)
            panel.grid(axis="y")
        for panel in axes[:,0]:
            panel.set_ylabel("Rate (%)")
        for panel in axes[-1]:
            panel.set_xlabel("Query budget")
        legend=[Line2D([],[],color=colors[k],label=s) for k,s in (("issued","Coverage"),("harmful","Harm among issued"))]
        for error,(linestyle,marker) in tracks.items():
            legend.append(Line2D([],[],color=style["INK"]["muted"],linestyle=linestyle,marker=marker,
                markerfacecolor="none" if error else style["INK"]["muted"],label="±15% error" if error else "Zero error"))
        fig.legend(handles=legend,loc="lower center",ncol=4,bbox_to_anchor=(.5,.006))
        fig.subplots_adjust(left=.1,right=.988,bottom=.22,top=.92,wspace=.2,hspace=.43)
        fig.savefig(png,dpi=600)
        fig.savefig(svg,metadata={"Date":None})
        plt.close(fig)
    svg.write_bytes(svg.read_bytes().replace(b"\r\n",b"\n"))


def check_released_packets(campaign,queries,outcomes):
    from crowd_control_agent.evaluation.budget_methods import Reference
    from crowd_control_agent.evaluation.inspection_native_verification import engine_log
    fields={"station":["cost","peak","exit"],"gorge":["cost","streak","exit"],
            "bund_waterfront":["blocked","terminal_blocked","entrance_peaks","local_streaks",
                               "cost_by_terminal_weight","spatial_pass","exits"]}
    for item in queries.values():
        q,site=item["query"],item["site"]
        store=campaign.history_store(item["split"],site,item["history"])
        cell=(store/"probes"/item["split"][0]/digest(q["past_load"])[:12]/site/
              f"h{item['history']:02d}"/digest(q["state"])/f"r{q['replicate']}"/"t0"/q["control"])
        row=read(cell/"result.json")
        engine_log(cell,site,item["participant_threads"])
        expected={k:row[k] for k in fields[site]}
        if site=="station":
            expected["capacity"]=read(cell/"capacity.json")
        expected["simulated_at_issue"]=read(cell/"observations.json")["0"]
        if expected!=item["response"] or row["database"]!=item["database"]:
            raise ValueError("Exported participant response differs from the signed native measurements")
    histories={}
    checked=set()
    fresh=set()
    for r in outcomes:
        key=r["split"],r["site"],r["history"]
        if key not in histories:
            histories[key]=Reference(campaign,*key),read(campaign.anchor(*key)/"observations.json")
        reference,public=histories[key]
        arms=[(reference.base,r["usual_database"])]
        if r["recommended"]:
            arms.append((r["issued"],r["action_database"]))
        for arm,database in arms:
            tag=(*key,r["replicate"],arm,database)
            if tag in checked:
                continue
            options=(folder for t,_,folder in reference.candidates(reference.actual,arm,r["replicate"])
                     if t==r["reference_threads"])
            source=next((folder for folder in options if read(folder/"branch.json")["database"]==database),None)
            if source is None or read(source/"observations.json")!=public:
                raise ValueError("A scored control failed to reproduce both enrolled sensor tracks")
            checked.add(tag)
            if source.is_relative_to(reference.reference_store):
                fresh.add(source)
    reference_store=next(iter(histories.values()))[0].reference_store
    stores={campaign.history_store(*key) for key in histories}
    native_probes,excluded=0,0
    unfinished={"run":0,"audit":0}
    def count_unfinished(paths):
        for folder in paths:
            if (folder/"run_job.json").is_file():
                unfinished["run"]+=1
            elif (folder/"audit_job.json").is_file() or (folder/"sensors_job.json").is_file():
                unfinished["audit"]+=1
    for store in stores:
        probes=store/"probes"
        for history in probes.glob("*/*/*/h*"):
            tag,_,site,h=history.relative_to(probes).parts
            key={"d":"development","t":"test"}[tag],site,int(h[1:])
            n=sum(1 for _ in history.glob("*/r*/t0/*/branch.json"))
            if key in histories and store==campaign.history_store(*key):
                native_probes+=n
                count_unfinished(history.glob("*/r*/t0/*/interrupted_*"))
            else:
                excluded+=n
    new_references=sum(1 for _ in reference_store.glob("*/*/*/*/r*/t0/*/branch.json"))
    count_unfinished(reference_store.glob("*/*/*/*/r*/t0/*/interrupted_*"))
    if native_probes<len(queries) or new_references<len(fresh):
        raise ValueError("Incomplete native archive at export")
    return dict(native_responses=len(queries),participant_engine_logs=len(queries),all_native_probe_runs=native_probes,
                excluded_native_probe_runs=excluded,
                reference_branches_with_both_tracks=len(checked),new_scoring_simulations=new_references,
                realized_reference_branches_from_new_runs=len(fresh),interrupted_native_runs=unfinished["run"],
                interrupted_native_audits=unfinished["audit"])


def thread_groups(outcomes):
    from crowd_control_agent.evaluation.budget_methods import summarize
    by_threads,by_history=defaultdict(list),{}
    for r in outcomes:
        t=r["participant_threads"]
        key=r["split"],r["site"],r["history"]
        pair=t,r["reference_threads"]
        if by_history.setdefault(key,pair)!=pair:
            raise ValueError("Thread settings differ within a history's paired comparisons")
        by_threads[t].append(r)
    counts=defaultdict(lambda:defaultdict(int))
    for (split,site,_),(t,ref) in by_history.items():
        counts[split,site,t][ref]+=1
    cohorts=[dict(split=s,site=site,participant_threads=t,histories=sum(refs.values()),
                  reference_threads={str(k):v for k,v in sorted(refs.items())})
             for (s,site,t),refs in sorted(counts.items())]
    rows=[dict(participant_threads=t,**cell) for t,values in sorted(by_threads.items()) for cell in summarize(values)]
    return cohorts,rows


def export(campaign,release):
    from crowd_control_agent.orchestration.budget_trials import schedule,trial_name
    cfg=campaign.cfg
    score=campaign.store/"scores"
    verified=read(score/"verification.json")
    if verified["release"]!=sha(score/"release.json"):
        raise ValueError("A verified score release is required for publication")
    assets=campaign.root/"doc/record/assets"
    assets.mkdir(parents=True,exist_ok=True)
    table=read(score/"scores.json")
    csv_path=assets/(STEM+"分场景评分.csv")
    outcomes=read(score/"outcomes.json")
    cohorts,stratified=thread_groups(outcomes)
    stratified_path=assets/(STEM+"分线程评分.csv")
    for path,data in ((csv_path,table),(stratified_path,stratified)):
        with path.open("w",newline="",encoding="utf-8-sig") as f:
            writer=csv.DictWriter(f,fieldnames=[*data[0],"cost_unit"],lineterminator="\n")
            writer.writeheader()
            for r in data:
                writer.writerow({**{k:("NA" if v is None else v) for k,v in r.items()},"cost_unit":UNITS[r["site"]]})
    zip_path=assets/(STEM+"逐题证据.zip")
    decisions,queries={},{}
    seals=read(campaign.store/"decisions.json")["trials"]
    for job in schedule(campaign):
        name=trial_name(*job)
        seal=seals[name]
        folder=campaign.history_store(*job[:3])/"participants"/name
        threads=campaign.participant_threads(*job[:3])
        if sha(folder/"method.json")!=seal:
            raise ValueError("A sealed submission changed during export")
        method=read(folder/"method.json")
        items=read(folder/"ledger.json") if (folder/"ledger.json").exists() else {}
        references=[]
        for item in items.values():
            q={k:v for k,v in item["query"].items() if k!="trial"}
            public=dict(split=method["split"],site=method["site"],history=method["history"],query=q,
                        database=item["database"],response=item["response"],participant_threads=threads)
            key=digest(public)
            queries.setdefault(key,public)
            references.append(key)
        decisions[name]={**method,"participant_threads":threads,"ordered_query_ids":references,"submission_sha256":seal}
    packets=check_released_packets(campaign,queries,outcomes)
    physical=[{k:v for k,v in row.items() if k!="reference_world"} for row in outcomes]
    if len(queries)!=verified["distinct_participant_branches"] or sum(len(r["ordered_query_ids"]) for r in
        decisions.values())!=verified["charged_calls"] or len(physical)!=release["history_order_rows"]:
        raise ValueError("Public evidence and independent verification disagree")
    with ZipFile(zip_path,"w") as z:
        archive_entry(z,"decisions.jsonl","".join(json_line(v) for v in decisions.values()))
        archive_entry(z,"purchases.jsonl","".join(json_line({"id":k,**v}) for k,v in sorted(queries.items())))
        archive_entry(z,"outcomes.jsonl","".join(map(json_line,physical)))
        archive_entry(z,"verification.json",json.dumps({**verified,**packets},ensure_ascii=False,indent=2))
        if campaign.amendment:
            archive_entry(z,"thread_cohorts.json",(campaign.store/"design/thread_cohorts.json").read_text(encoding="utf8"))
    with ZipFile(zip_path) as z:
        if z.testzip() is not None:
            raise ValueError("The portable evidence archive failed its CRC check")
    fig=assets/(STEM+"中档反例发现.png")
    efficiency_figure(fig,table,cfg)
    frontier=assets/(STEM+"中档预算曲线.png")
    vector=frontier.with_suffix(".svg")
    budget_frontier(campaign,table,frontier,vector)
    manifest=dict(**release,verification={**verified,**packets},cohorts=cohorts,
                  public_files={p.name:sha(p) for p in (csv_path,stratified_path,zip_path,fig,frontier,vector)})
    write(assets/(STEM+"评测结果.json"),manifest)
    record_tables(campaign,table,verified,manifest)
    return manifest


def command(args,config):
    from crowd_control_agent.orchestration.budget_methods import Campaign
    from crowd_control_agent.orchestration.budget_trials import execute
    if args.config or args.workers not in (None,1) or any((args.assessment,args.initializer,args.policy,args.bank_dir)):
        raise ValueError("The report publishes the full verified cohort")
    campaign=Campaign(args.workspace.resolve(),args.out,config)
    return export(campaign,execute(args,campaign))
