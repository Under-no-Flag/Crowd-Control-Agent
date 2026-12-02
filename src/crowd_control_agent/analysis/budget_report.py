"""Publish the verified Paper B tables and a portable, pseudonymous purchase ledger."""
import csv
import json
import math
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
    lines.extend([f"参与方原生档案包含 {attempts['all_native_probe_runs']:,} 个完成审计的物理分支，独立评分另补 "
                  f"{attempts['new_scoring_simulations']:,} 个分支。原生程序另有 {attempts['interrupted_native_runs']} 次运行和 "
                  f"{attempts['interrupted_native_audits']} 次输出审计在取得完整回执前中断。中断尝试单列计算，每种方法仍按取得的有效查询逐笔扣费。",""])
    def harm(r):
        return f"{r['harmful']}/{r['issued']}" if r["issued"] else "NA（0 次推荐）"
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
    fields={"station":["cost","peak","exit"],"gorge":["cost","streak","exit"],
            "bund_waterfront":["blocked","terminal_blocked","entrance_peaks","local_streaks",
                               "cost_by_terminal_weight","spatial_pass","exits"]}
    for item in queries.values():
        q,site=item["query"],item["site"]
        cell=(campaign.store/"probes"/item["split"][0]/digest(q["past_load"])[:12]/site/
              f"h{item['history']:02d}"/digest(q["state"])/f"r{q['replicate']}"/"t0"/q["control"])
        row=read(cell/"result.json")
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
            if source.is_relative_to(campaign.store/"reference16"):
                fresh.add(source)
    native_probes=sum(1 for _ in (campaign.store/"probes").glob("*/*/*/*/*/r*/t0/*/branch.json"))
    new_references=sum(1 for _ in (campaign.store/"reference16").glob("*/*/*/*/r*/t0/*/branch.json"))
    if native_probes<len(queries) or new_references<len(fresh):
        raise ValueError("Incomplete native archive at export")
    unfinished={"run":0,"audit":0}
    for name,prefix in (("probes","*/*/*/*/*"),("reference16","*/*/*/*")):
        for folder in (campaign.store/name).glob(prefix+"/r*/t0/*/interrupted_*"):
            if folder.is_dir():
                if (folder/"run_job.json").is_file():
                    unfinished["run"]+=1
                elif (folder/"audit_job.json").is_file() or (folder/"sensors_job.json").is_file():
                    unfinished["audit"]+=1
    return dict(native_responses=len(queries),all_native_probe_runs=native_probes,
                reference_branches_with_both_tracks=len(checked),new_scoring_simulations=new_references,
                realized_reference_branches_from_new_runs=len(fresh),interrupted_native_runs=unfinished["run"],
                interrupted_native_audits=unfinished["audit"])


def export(campaign,release):
    cfg=campaign.cfg
    score=campaign.store/"scores"
    verified=read(score/"verification.json")
    if verified["release"]!=sha(score/"release.json"):
        raise ValueError("A verified score release is required for publication")
    assets=campaign.root/"doc/record/assets"
    assets.mkdir(parents=True,exist_ok=True)
    table=read(score/"scores.json")
    csv_path=assets/(STEM+"分场景评分.csv")
    with csv_path.open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.DictWriter(f,fieldnames=[*table[0],"cost_unit"],lineterminator="\n")
        writer.writeheader()
        for r in table:
            writer.writerow({**{k:("NA" if v is None else v) for k,v in r.items()},"cost_unit":UNITS[r["site"]]})
    zip_path=assets/(STEM+"逐题证据.zip")
    decisions,queries={},{}
    for name,seal in read(campaign.store/"decisions.json")["trials"].items():
        folder=campaign.store/"participants"/name
        if sha(folder/"method.json")!=seal:
            raise ValueError("A sealed submission changed during export")
        method=read(folder/"method.json")
        items=read(folder/"ledger.json") if (folder/"ledger.json").exists() else {}
        references=[]
        for item in items.values():
            q={k:v for k,v in item["query"].items() if k!="trial"}
            public=dict(split=method["split"],site=method["site"],history=method["history"],query=q,
                        database=item["database"],response=item["response"])
            key=digest(public)
            queries.setdefault(key,public)
            references.append(key)
        decisions[name]={**method,"ordered_query_ids":references,"submission_sha256":seal}
    outcomes=read(score/"outcomes.json")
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
    with ZipFile(zip_path) as z:
        if z.testzip() is not None:
            raise ValueError("The portable evidence archive failed its CRC check")
    fig=assets/(STEM+"中档反例发现.png")
    efficiency_figure(fig,table,cfg)
    frontier=assets/(STEM+"中档预算曲线.png")
    vector=frontier.with_suffix(".svg")
    budget_frontier(campaign,table,frontier,vector)
    manifest=dict(**release,verification={**verified,**packets},
                  public_files={p.name:sha(p) for p in (csv_path,zip_path,fig,frontier,vector)})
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
