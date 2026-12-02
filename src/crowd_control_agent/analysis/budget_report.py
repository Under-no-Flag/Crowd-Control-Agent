"""Publish the verified Paper B tables and a portable, pseudonymous purchase ledger."""
import csv
import json
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from crowd_control_agent.provenance import digest, read, sha, write


STEM="2026-12-02_八方法同预算"
LABELS={"station":"双端车站","gorge":"窄桥景区","bund_waterfront":"常规外滩"}
UNITS={"station":"闸前人秒","gorge":"负离园人数","bund_waterfront":"加权受阻人秒"}


def json_line(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"


def archive_entry(archive,name,content):
    info=ZipInfo(name,date_time=(2026,12,2,0,0,0))
    info.compress_type=ZIP_DEFLATED
    archive.writestr(info,content.encode("utf-8"))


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
        writer=csv.DictWriter(f,fieldnames=[*table[0],"cost_unit"])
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
    physical=[{k:v for k,v in row.items() if k!="reference_world"} for row in read(score/"outcomes.json")]
    if len(queries)!=verified["distinct_participant_branches"] or sum(len(r["ordered_query_ids"]) for r in
        decisions.values())!=verified["charged_calls"] or len(physical)!=release["history_order_rows"]:
        raise ValueError("Public evidence and independent verification disagree")
    with ZipFile(zip_path,"w") as z:
        archive_entry(z,"decisions.jsonl","".join(json_line(v) for v in decisions.values()))
        archive_entry(z,"purchases.jsonl","".join(json_line({"id":k,**v}) for k,v in sorted(queries.items())))
        archive_entry(z,"outcomes.jsonl","".join(map(json_line,physical)))
        archive_entry(z,"verification.json",json.dumps(verified,ensure_ascii=False,indent=2))
    with ZipFile(zip_path) as z:
        if z.testzip() is not None:
            raise ValueError("The portable evidence archive failed its CRC check")
    fig=assets/(STEM+"中档反例发现.png")
    efficiency_figure(fig,table,cfg)
    manifest=dict(**release,verification=verified,public_files={p.name:sha(p) for p in (csv_path,zip_path,fig)})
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
