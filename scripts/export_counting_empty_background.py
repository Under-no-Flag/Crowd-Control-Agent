"""Blender-only export of the saved static environment, with matching color transform."""
import json
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
source = root / 'artifacts/bund_reference/blender_closeup_4k/02_platform34_environment.exr'
out = root / 'artifacts/crowd_counting/controls'
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
image = bpy.data.images.load(str(source), check_existing=False)
image.save_render(str(out / '00000.png'), scene=scene)
(out / 'provenance.json').write_text(json.dumps(dict(
    source=str(source), output=str(out / '00000.png'), image_size=list(image.size),
    population=0, type='saved static environment; no people layer',
    color_transform='AgX / AgX - Medium High Contrast'), indent=2))
print('EMPTY_BACKGROUND_EXPORTED', list(image.size), flush=True)
