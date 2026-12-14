"""Derive the lower-promenade refinement without moving any geometry."""
from xml.etree import ElementTree as ET


def lower_map(parent):
    tree=ET.parse(parent)
    data=tree.find("Objects/LowerPromenade/Attributes/AttrSurfaceMapResolution/Data")
    if data.find("EnumString").get("v")!="SurfaceMapResolution50cm":
        raise ValueError("Expected the sealed parent at 50 cm")
    data.find("EnumString").set("v","SurfaceMapResolution20cm")
    data.find("EnumValue").set("v","1")
    return ET.tostring(tree.getroot(),encoding="UTF-8",xml_declaration=True)
