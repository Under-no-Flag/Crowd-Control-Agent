"""Package a native run with relative model and database references."""
import io
import xml.etree.ElementTree as ET


def add_playback(archive, directory, stem, run_name, playback_name, prefix=""):
    tree = ET.parse(directory/"playback.mm")
    objects = tree.find("Objects")
    objects.remove(objects.find(run_name))
    objects.find(playback_name+"/.//AttrSimulationRunDatabaseFileName/Data").set("v",stem+".mmdb")
    tree.find(".//AttrSettingsFileName/Data").set("v",stem+".mm")
    tree.find(".//AttrSettingsWorkingPath/Data").set("v",".")
    xml = io.BytesIO()
    tree.write(xml,encoding="UTF-8",xml_declaration=True)
    launcher = [
        "@echo off", "setlocal",
        'if not defined MASSMOTION_HOME set "MASSMOTION_HOME=%ProgramFiles%\\Oasys\\MassMotion 11.0"',
        f'start "" /D "%~dp0." "%MASSMOTION_HOME%\\MassMotion.exe" "%~dp0{stem}.mm"'
    ]
    archive.writestr(prefix+stem+".mm",xml.getvalue())
    archive.write(directory/(stem+".mmdb"),prefix+stem+".mmdb")
    archive.writestr(prefix+"OpenPlayback.cmd","\r\n".join(launcher)+"\r\n")
