"""Count and check provenance of local field-action metadata without opening crowd measurements."""
import argparse
import sqlite3
from pathlib import Path

import pyarrow.parquet as pq

from check_paper_b_baseline_t07 import sha
from paper_b_pilot import dump


def audit(source, out):
    exports=source/"annotations/exports"
    catalog=source/"datasets/foundation/dataset_version=foundation-v1/dimensions/control_measures.parquet"
    tables=sorted(exports.glob("annotations-*.parquet"))
    snapshots=sorted(exports.glob("metadata-*.sqlite"))
    annotated=set()
    manual=0
    manifests={}
    for f in tables:
        columns=["annotationId","effectiveFrom","effectiveTo","isDemo","source","measureIds","version"]
        records=pq.read_table(f, columns=columns).to_pylist()
        keys={(r["annotationId"],r["version"]) for r in records}
        # Duplicate export snapshots do not create new events.
        for r in records:
            k=(r["annotationId"],r["version"])
            if k not in annotated and r["isDemo"] is False and r["source"]=="MANUAL":
                manual+=1
            annotated.add(k)
        manifests[f.name]=dict(rows=len(records),distinct_versions=len(keys),sha256=sha(f))
    snapshot_rows=[]
    for f in snapshots:
        with sqlite3.connect(f.resolve().as_uri()+"?mode=ro",uri=True) as db:
            count,=db.execute("select count(*) from annotations where is_deleted=0").fetchone()
            fields=[r[1] for r in db.execute("pragma table_info(annotations)")]
            ids=set(db.execute("select annotation_id,version from annotations where is_deleted=0"))
        snapshot_rows.append(dict(file=f.name,sha256=sha(f),visible_annotations=count,
                                  same_versions_as_parquet=ids==annotated,fields=fields))
    dump(out,dict(source=str(source.resolve()),catalog_rows=pq.ParquetFile(catalog).metadata.num_rows,
                  catalog_sha256=sha(catalog),catalog_columns=pq.ParquetFile(catalog).schema_arrow.names,
                  distinct_annotation_versions=len(annotated),unique_annotation_ids=len({i for i,v in annotated}),
                  non_demo_manual_versions=manual,parquet_files=manifests,snapshots=snapshot_rows,
                  interpretation="Catalog entries and manual annotation versions document possible actions or labels. These exports supply no independent corroborating delivery/receipt or identifiable intervention comparison."))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    audit(args.source,args.output)
