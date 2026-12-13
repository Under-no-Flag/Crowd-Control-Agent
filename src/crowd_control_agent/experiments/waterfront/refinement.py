"""Deterministic navigation-map refinement of the sealed, self-built R1 scene."""
import xml.etree.ElementTree as ET
from ...provenance import sha, read, freeze


def refine(root, out, config, network, stage):
    original = root/"models/bund/bund_v2041_r1.mm"
    if sha(original) != read(root/"config/experiments/waterfront/bund_v2041.json")["model_sha256"]:
        raise ValueError("Refinement needs the registered parent")
    tree = ET.parse(original)
    objects = tree.getroot().find("Objects")
    refined = {"MainPlatform":.2, "Landing09":.2}
    for floor in refined:
        node = objects.find(floor+"/Attributes/AttrSurfaceMapResolution/Data")
        node.find("EnumString").set("v","SurfaceMapResolution20cm")
        node.find("EnumValue").set("v","1")
    for tag, value in [("AttrSettingsFileName","bund.mm"),("AttrSettingsWorkingPath",".")]:
        tree.find(".//"+tag+"/Data").set("v",value)
    target = out/"bund.mm"
    plan = dict(config,parent=sha(original),resolution_m=refined,refinement_sha256=sha(__file__))
    freeze(out/"compile_plan.json",plan)
    if stage == "run":
        freeze(out/"network.json",network)
        data = ET.tostring(tree.getroot(),encoding="UTF-8",xml_declaration=True)
        if not target.exists():
            target.write_bytes(data)
        if target.read_bytes()!=data:
            raise ValueError("Changed refined model")
        freeze(out/"make_files.json",{"bund.mm":sha(target)})
    if stage != "plan" and sha(target)!=read(out/"make_files.json")["bund.mm"]:
        raise ValueError("Unsealed model")
    return dict(resolution_m=refined,model_sha256=sha(target) if target.exists() else None)
