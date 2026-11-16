"""Shared SDK camera convention for saved bookmarks and native rendering."""
import xml.etree.ElementTree as ET


def camera_viewpoint(mm, camera):
    viewpoint = mm.Viewpoint(mm.Vec3d(*camera['eye']), mm.Vec3d(*camera['target']),
                             mm.Vec3d(*camera.get('up', [0, 1, 0])))
    viewpoint.set_vertical_fov(camera.get('vertical_fov_deg', 30.0))
    return viewpoint


def add_camera_bookmarks(mm, project, cameras):
    for camera in cameras:
        bookmark = project.create_bookmark('RW_camera_'+camera['name'])
        bookmark.set_apply_viewpoint(True)
        bookmark.set_viewpoint(camera_viewpoint(mm, camera))


def patch_camera_fovs(path, cameras):
    """Persist FOV explicitly: this SDK's bookmark setter retains the old FOV."""
    tree=ET.parse(path)
    objects=tree.getroot().find('Objects')
    for camera in cameras:
        node=objects.find('RW_camera_'+camera['name']+'/Attributes/AttrBookmarkViewpoint/Data/VerticalFov')
        if node is None:raise RuntimeError('Missing saved camera FOV: '+camera['name'])
        node.set('v','%.6f'%camera.get('vertical_fov_deg',30.0))
        if camera.get('native_viewpoint'):
            data=objects.find('RW_camera_'+camera['name']+'/Attributes/AttrBookmarkViewpoint/Data')
            for key,value in camera['native_viewpoint'].items():
                element=data.find(key)
                if element is None:raise RuntimeError('Missing viewpoint field '+key)
                element.set('v',value)
    tree.write(path,encoding='UTF-8',xml_declaration=True)
