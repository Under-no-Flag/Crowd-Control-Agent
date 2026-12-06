"""Read-only export of explicitly authorized calibration score prefixes.

No study reconstruction, directory-wide score scan, simulation, or archive write.
The exact committed() function is compiled from the package source so exporting
does not import the unrelated native simulation stack or require its libraries.
"""

import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import zlib


def digest(value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf8")
    return hashlib.sha256(encoded).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def first_objects(path, key, count):
    """Stop immediately after count objects; do not consume later histories."""
    with path.open(encoding="utf8") as stream:
        header = ""
        while True:
            line = stream.readline()
            require(bool(line), "Missing array header")
            if line.strip() == f'"{key}": [':
                break
            header += line
        rows = []
        for _ in range(count):
            body = ""
            while True:
                line = stream.readline()
                require(bool(line), "Incomplete requested prefix")
                body += line
                try:
                    row = json.loads(body.strip().removesuffix(","))
                    break
                except json.JSONDecodeError:
                    pass
            rows.append(row)
    return rows, header


def authorized_loader():
    source = Path(__file__).with_name("frozen_native_scores.py")
    tree = ast.parse(source.read_text(encoding="utf8"))
    node = next(item for item in tree.body
                if isinstance(item, ast.FunctionDef) and item.name == "committed")
    namespace = {
        "read": lambda path: json.loads(path.read_text(encoding="utf8")),
        "digest": digest, "require": require, "b64decode": base64.b64decode,
        "zlib": zlib, "json": json,
    }
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(source), "exec"), namespace)
    return namespace["committed"], hashlib.sha256(source.read_bytes()).hexdigest()


def export(root):
    intake = root / "artifacts/itaewon_gate4_intake_20261205/paper_b_itaewon_gate4_intake/release.json"
    archive = root / "artifacts/itaewon_resident_rerun_20261205/paper_b_itaewon_native_order_scores_residents"
    references, _ = first_objects(intake, "reference_histories", 2)
    expected = ("ref-itaewon-c01", "ref-itaewon-c02")
    require(tuple(row["id"] for row in references) == expected and
            all(row["split"] == "calibration" for row in references),
            "Only the two authorized calibration histories may be exported")
    # Identity and split are checked before touching any compact score.
    cases, header = first_objects(archive / "scoring_index.json", "cases", 2)
    metadata = json.loads(header + '"cases": []}')
    committed, source_sha256 = authorized_loader()
    result = {"split": "calibration", "loader_sha256": source_sha256,
              "registration": metadata["registration"], "cases": {}}
    for ci, (reference, case, count) in enumerate(zip(references, cases, (96, 65))):
        rows = []
        for wi in range(count):
            path = archive / f"scores/c{ci:03}/o0/w{wi:03}.json"
            sealed_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
            row = committed(path)
            require(row["registration"] == metadata["registration"] and
                    row["case"] == case["commitment"] and row["member"] == wi and
                    row["order"] == 0 and row["seed"] == reference["streams"]["certification"][0],
                    "Compact score differs from the authorized calibration registration")
            require(all(row["quality"].values()) and row["scores"] is not None and
                    set(row["scores"]) == set(metadata["actions"]), "Invalid score quality")
            require(len(row["audited_receipts"]) == 6 and all(
                item["process"]["threads"] == 8 and item["process"]["exit_code"] == 0 and
                len(item["process"]["other_console_pids_at_start"]) < 2
                for item in row["audited_receipts"]), "Invalid native process receipts")
            rows.append({"member": wi, "state_sha256": row["state_sha256"],
                         "quality": row["quality"], "scores": row["scores"],
                         "source": path.relative_to(root).as_posix(),
                         "source_sha256": sealed_sha256})
        result["cases"][reference["id"]] = {
            "split": "calibration", "case_index": ci, "commitment": case["commitment"],
            "centre": case["centre"], "rows": rows,
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    args = parser.parse_args()
    # Output goes to stdout, only after all 161 groups pass their checks.
    print(json.dumps(export(args.workspace.resolve()), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
