"""Export paired development replays with portable database links and check them after extraction."""
from io import BytesIO
import json
from pathlib import Path
from shutil import copyfile
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from crowd_control_agent.evaluation.supplement_archives import verified_branch
from crowd_control_agent.provenance import exclusive, read, sha
from crowd_control_agent.simulation.massmotion import run_native_job
from crowd_control_agent.simulation.playback import add_playback


def examples(station, design):
    if not station:
        return [(0, "two_way", "usual"), (0, "early_12", "meter_12")]
    selected = []
    for side, west_share in (("west", 76), ("east", 18)):
        state = dict(berth=side, west_percent=west_share, pulse_duration_s=5)
        w = design["worlds"].index(state)
        selected.extend([(w, "usual", side+"/usual"), (w, "open_"+side, side+"/open_"+side)])
    return selected


def command(args, spec):
    if (any((args.config, args.policy, args.assessment, args.initializer)) or args.workers not in (None, 1)
            or read(args.reference) != read(args.workspace/spec["reference"])):
        raise ValueError("Export the registered development examples with their original protocol")
    station = spec["benchmark"] == "station_platform_inspection"
    site = "station" if station else "gorge"
    directory = (args.out or args.workspace/"artifacts/unified").resolve()/spec["id"]
    registration = directory/"registration/design.json"
    design = read(registration)
    if design["preset" if station else "protocol"] != spec:
        raise ValueError("The development archive belongs to a different design")
    name = "2026-12-01_"+site+"_development_playbacks.zip"
    exports = directory/"exports"
    destination = (args.bank_dir or args.workspace/"doc/record/assets").resolve()/name
    with exclusive(exports):
        source_zip = BytesIO()
        entries = {}
        with ZipFile(source_zip, "w") as parts:
            for w, action, member in examples(station, design):
                cell = directory/"development/h01/r0"/f"w{w:02}"
                measurements = cell/("measurements.json" if station else "pairs.json")
                key = "registration" if station else "design"
                if read(cell/"seal.json") != {key: sha(registration), "result": sha(measurements)}:
                    raise ValueError("Development replay does not match its enrolled measurements")
                row = read(measurements)
                if station:
                    expected = row["results"][action]["database"]
                elif action == "two_way":
                    expected = row["pairs"]["early_12"]["baseline_database"]
                else:
                    expected = row["pairs"][action]["controlled_database"]
                result, prefix, _ = verified_branch(cell/action, site, expected, 30,
                                                     design["simulation_threads" if station else "threads"])
                if prefix != row["prefix"]:
                    raise ValueError("Packaged replay belongs to a different physical history")
                title = site.capitalize()
                add_playback(parts, cell/action, site, title+"Run", title+"Playback", member+"/")
                entries[member] = dict(state=row["state"], action=action, database=expected, prefix=prefix,
                                       cost=result["cost"], exits=result["exit"], arrived=result["arrived"])
            manifest = dict(site=site, split="development", history=1, order=0, cut_s=30,
                            cost_unit="approach person-seconds" if station else "negative exits at 300 s",
                            exits_at_s=175 if station else 300, registration=sha(registration), examples=entries)
            parts.writestr("manifest.json", json.dumps(manifest, indent=2))
        # Do not encode local file timestamps into the scientific artifact.
        package = exports/name
        with ZipFile(source_zip) as parts, ZipFile(package, "w") as out:
            for entry in sorted(parts.namelist()):
                item = ZipInfo(entry)
                item.compress_type = ZIP_DEFLATED
                out.writestr(item, parts.read(entry))
        fingerprint = sha(package)
        extracted = exports/fingerprint[:16]
        with ZipFile(package) as out:
            if out.testzip():
                raise ValueError("Incomplete native replay package")
            out.extractall(extracted)
        models = []
        for member, row in entries.items():
            model = extracted/member/(site+".mm")
            if sha(model.with_suffix(".mmdb")) != row["database"]:
                raise ValueError("Extraction changed the enrolled native database")
            models.append(str(model))
        worker = args.workspace/"src/crowd_control_agent/simulation/inspect_playback.py"
        run_native_job(extracted/"verification", dict(mode="probe", models=models,
            playback=site.capitalize()+"Playback", cut_s=30, package=fingerprint, verifier=sha(worker)),
            ["checked.json"], worker, "SUPPLEMENT_PLAYBACK_JOB")
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.is_file() or sha(destination) != fingerprint:
            with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
                temporary = Path(stream.name)
            try:
                copyfile(package, temporary)
                if sha(temporary) != fingerprint:
                    raise ValueError("Exported replay differs from the verified package")
                temporary.replace(destination)
            finally:
                temporary.unlink(missing_ok=True)
        return dict(artifact=name, sha256=fingerprint, bytes=destination.stat().st_size,
                    native_replays=read(extracted/"verification/checked.json"))
