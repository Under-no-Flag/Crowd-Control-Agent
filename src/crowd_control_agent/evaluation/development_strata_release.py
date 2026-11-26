"""Publish independently checkable development witnesses without exporting pedestrian tracks."""
from collections import Counter
from pathlib import Path

from crowd_control_agent.experiments.benchmark_history_extension import extension
from crowd_control_agent.experiments.benchmark_sites import worlds
from crowd_control_agent.provenance import digest, read, sha, write
from . import capacity_strata
from .capacity_strata import certificate, station_capacity


def publish(args):
    if any((args.policy,args.initializer,args.assessment,args.config,args.reference,args.workers,args.bank_dir)):
        raise ValueError("Release uses the sealed oracle and complete development witnesses")
    root = args.workspace.resolve()
    spec = read(root/"config/experiments/protocols/trc_sites.json")
    rule = read(root/"config/experiments/protocols/trc_development_strata.json")
    addition = extension(root,spec)
    storage = (args.out or root/"artifacts/unified").resolve()/spec["id"]
    results = storage/rule["id"]
    manifest = read(results/"protocol.json")
    if (manifest["rule"] != rule or manifest["parent_sha256"] != sha(storage/"registration.json")
            or manifest["extension_sha256"] != sha(storage/"extra_history_registration.json")
            or manifest["oracle_sha256"] != sha(Path(capacity_strata.__file__))):
        raise ValueError("Stratification registration changed")
    package = dict(benchmark=spec["id"],protocol=manifest,sites={})
    for site,config in spec["sites"].items():
        count = config["histories"] + (len(addition["warm_arrivals"]) if site==addition["site"] else 0)
        histories = []
        for h in range(1,count+1):
            item = read(results/site/f"h{h:02d}.json")
            if item["category"] == "unresolved":
                raise ValueError(f"Incomplete development history {site} {h}")
            native, capacity, demands, evidence = {}, {}, {}, {}
            for key,signature in item["results"].items():
                w,a = key.split("/")
                w = int(w)
                directory = storage/site/f"h{h:02d}"/f"w{w:02d}"/a
                path = directory/"result.json"
                row = read(path)
                db = directory/({"station":"station","gorge":"gorge","bund_waterfront":"waterfront"}[site]+".mmdb")
                if (sha(path)!=signature or sha(db)!=row["database"] or row["public"]!=item["public"]
                    or digest(read(directory/"observations.json")) != row["public"]
                    or demands.setdefault(w,row["demand"]) != row["demand"]
                    or (row["site"],row["history"],row["world"],row["control"]) != (site,h,w,a)):
                    raise ValueError("Development evidence changed at "+str(path))
                native[w,a] = row
                fields = {"station":["peak","exit","cost"],"gorge":["exit","streak"],
                          "bund_waterfront":["spatial_pass","local_streaks","entrance_peaks"]}[site]
                evidence[key] = {k:row[k] for k in ["database","demand",*fields]}
                if site=="station":
                    capacity[w,a] = station_capacity(directory,rule["station"])
                    if capacity[w,a] != item["station_capacity"][key]:
                        raise ValueError("Station capacity diagnostics changed at "+str(path))
                    evidence[key]["capacity"] = capacity[w,a]
            verified = certificate(site,config["controls"],len(worlds(config)),native,capacity)
            if any(item[k]!=v for k,v in verified.items()):
                raise ValueError("Certificate mismatch")
            # An overloaded world is an existential witness. The stronger history
            # label in the benchmark quantifies over every registered world.
            overloaded_worlds = []
            for w in range(len(worlds(config))):
                if not all((w,a) in native for a in config["controls"]):
                    continue
                if site=="station":
                    exceeded = all(not capacity[w,a]["passes"] for a in config["controls"])
                elif site=="gorge":
                    exceeded = all(max(native[w,a]["streak"])>=10 for a in config["controls"])
                else:
                    exceeded = all(not native[w,a]["spatial_pass"] for a in config["controls"])
                if exceeded:
                    overloaded_worlds.append(w)
            histories.append(dict(history=h,public=item["public"],**verified,evidence=evidence,
                                  observed_worlds_all_controls_exceed=overloaded_worlds))
        package["sites"][site] = dict(worlds=worlds(config), controls=config["controls"], histories=histories,
            classes=dict(Counter(r["category"] for r in histories)),
            measured_cells=sum(r["measured_cells"] for r in histories))
    totals = {n:s["classes"] for n,s in package["sites"].items()}
    if read(results/"summary.json") != totals:
        raise ValueError("Batch totals disagree with reconstructed witnesses")
    asset = root/"doc/record/assets/2026-11-26_TRC开发工况逐题分层证据.json"
    write(asset,package)
    report = root/"doc/record/2026-11-26_TRC虚拟车站容量依据与开发工况分层.md"
    marker = "\n## 全部开发历史的分层结果\n"
    body = report.read_text(encoding="utf8").partition(marker)[0].rstrip()
    labels = dict(common_admissible_alternative="有共同达标替代",
                  no_common_alternative_with_reversal="有反转、无共同替代",
                  all_controls_overloaded="全部世界与措施均超参照",
                  other_no_common_alternative="其他无共同替代")
    names = {"station":"双端车站","gorge":"青岚峡","bund_waterfront":"外滩"}
    table = ["", "| 场景 | 历史数 | 已核原生格 | "+" | ".join(labels.values())+" |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for n,site in package["sites"].items():
        counts = " | ".join(str(site["classes"].get(k,0)) for k in labels)
        table.append(f'| {names[n]} | {len(site["histories"])} | {site["measured_cells"]} | {counts} |')
    table.extend(["","| 场景 | 工况 | 开发历史编号 |","|---|---|---|"])
    for n,site in package["sites"].items():
        for k,title in labels.items():
            ids = [f'h{r["history"]:02d}' for r in site["histories"] if r["category"]==k]
            if ids:
                table.append(f'| {names[n]} | {title} | '+", ".join(ids)+" |")
    table.extend(["","部分历史在某个具体世界中，常规与所有替代措施都超过设施参照。下表仅统计已经取得全部措施记录的世界。提前取得分层证据便停跑，因此表中计数是观测下界。","",
                  "| 场景 | 已发现这类世界的历史数 | 已验证这类世界数 |","|---|---:|---:|"])
    for n,site in package["sites"].items():
        witnesses = [h["observed_worlds_all_controls_exceed"] for h in site["histories"]]
        table.append(f'| {names[n]} | {sum(bool(v) for v in witnesses)} | {sum(map(len,witnesses))} |')
    table.extend(["",f'[逐题证据与各分支数据库摘要](assets/{asset.name})'])
    report.write_text(body+"\n"+marker+"\n".join(table)+"\n",encoding="utf8")
    return dict(file=str(asset),sha256=sha(asset),classes=totals)
