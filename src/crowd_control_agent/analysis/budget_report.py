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
    return manifest


def command(args,config):
    from crowd_control_agent.orchestration.budget_methods import Campaign
    from crowd_control_agent.orchestration.budget_trials import execute
    if args.config or args.workers not in (None,1) or any((args.assessment,args.initializer,args.policy,args.bank_dir)):
        raise ValueError("The report publishes the full verified cohort")
    campaign=Campaign(args.workspace.resolve(),args.out,config)
    return export(campaign,execute(args,campaign))
