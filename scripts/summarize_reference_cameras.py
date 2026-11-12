"""Verify camera artifacts and write the dated camera record/preview sheet."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
DATE='2026-11-12'
STEM=DATE+'_参考世界2至10号通道相机设置与验证'


def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for b in iter(lambda:stream.read(1048576),b''):h.update(b)
    return h.hexdigest()
def canonical(ob):
    return ob.tag,sorted(ob.attrib.items()),(ob.text or '').strip(),[canonical(c) for c in ob]


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--install-dir',type=Path,required=True)
    args=parser.parse_args()
    stage=args.install_dir.resolve()
    cfg_path=ROOT/'config/bund_reference.json';cfg=read(cfg_path)
    before=read(stage/'before/bund_reference.json')
    out=Path(cfg['output_dir']);checks=out/'camera_checks'
    native=read(checks/'camera_verification.json')
    reopened=read(out/'camera_project_verification.json')
    assert native['success'] and native['bookmark_count']==9
    assert reopened['success'] and len(reopened['projects'])==2
    assert native['configuration_sha256']==sha(cfg_path)
    cameras=cfg['cameras']
    assert [c['channel_id'] for c in cameras]==list(range(2,11))
    unchanged=[k for k in before if k not in ['cameras','camera_setup_provenance']]
    assert all(before[k]==cfg[k] for k in unchanged)
    for old,new in zip(before['cameras'],cameras,strict=True):
        assert old['source_lon_lat']==new['source_lon_lat']
        assert all(old['eye'][k]==new['eye'][k] for k in [0,2])
        assert new['vertical_fov_deg']==45
        if new['channel_id']==4:
            assert all(old[k]==new[k] for k in ['eye','target','vertical_fov_deg'])
        else:
            assert new['mount_height_above_reference_platform_m']==6
    source_objects=ET.parse(cfg['source_project']).getroot().find('Objects')
    base=ET.parse(out/'bund_reference.mm').getroot().find('Objects')
    assert all(canonical(ob)==canonical(base.find(ob.tag)) for ob in source_objects)
    old_replay=ET.parse(stage/'before/bund_reference_replay.mm').getroot().find('Objects')
    new_replay=ET.parse(out/'bund_reference_replay.mm').getroot().find('Objects')
    non_cameras=[ob for ob in old_replay if not ob.tag.startswith('RW_camera_')]
    assert all(canonical(ob)==canonical(new_replay.find(ob.tag)) for ob in non_cameras)
    for objects in [base,new_replay]:
        for c in cameras:
            fov=float(objects.find('RW_camera_'+c['name']).find('Attributes/AttrBookmarkViewpoint/Data/VerticalFov').get('v'))
            assert abs(fov-c['vertical_fov_deg'])<1e-6
    for c in cameras:
        with Image.open(checks/(c['name']+'_preview.png')) as im:
            im.load();assert im.size==(1280,720)
    native_exit=int((checks/'check_exit_code.txt').read_text(encoding='utf-8-sig').strip())
    assert native_exit in [0,-1073741819]
    legacy=read(out/'verification.json')
    database=out/'reference.mmdb'
    prior_db_hash=next(h for p,h in legacy['sha256'].items() if p.endswith('reference.mmdb'))
    assert sha(database)==prior_db_hash

    assets=ROOT/'doc/record/assets';assets.mkdir(parents=True,exist_ok=True)
    png=assets/(STEM+'.png')
    plt.rcParams['font.family']='Microsoft YaHei'
    fig,axes=plt.subplots(3,3,figsize=(18,11.6),facecolor='white')
    fig.suptitle('参考世界2—10号通道相机 · 近景调整',fontsize=20,y=.99)
    for c,ax in zip(cameras,axes.flat,strict=True):
        ax.imshow(mpimg.imread(checks/(c['name']+'_preview.png')))
        label=' · 保持原样' if c['channel_id']==4 else ''
        ax.set_title(f"{c['channel_id']}号 · 45° · 平台上方{c['mount_height_above_reference_platform_m']:.0f}m{label}",fontsize=12)
        ax.axis('off')
    fig.subplots_adjust(left=.01,right=.99,top=.935,bottom=.05,wspace=.02,hspace=.12)
    fig.text(.02,.015,'原生截图：4—8号复用既有60秒回放；2、3、9、10号核对几何取景，通行连接尚未建立。',fontsize=10,color='#536374')
    fig.savefig(png,dpi=130);plt.close(fig)

    summary=dict(artifact_checks_passed=True,installed_projects_reopened=True,
                 camera_count=9,channel_4_pose_preserved=True,horizontal_positions_preserved=True,
                 source_objects_preserved=len(source_objects),replay_non_camera_objects_preserved=len(non_cameras),
                 non_camera_scenario_unchanged=True,new_simulation_run=False,playback_database_unchanged=True,
                 native_preview_exit_code=native_exit,
                 native_preview_shutdown_warning=('Native preview process exited with 0xC0000005 after 9 complete captures; image decoding and separate non-renderer project reopen checks passed.' if native_exit else None),
                 configuration_sha256=sha(cfg_path),projects_sha256={name:sha(out/name) for name in ['bund_reference.mm','bund_reference_replay.mm']},
                 source_project_sha256=sha(Path(cfg['source_project'])),camera_previews=[str(checks/(c['name']+'_preview.png')) for c in cameras])
    (out/'camera_install_verification.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    rows=[]
    for c in cameras:
        lon,lat=c['source_lon_lat'];x,y,z=c['eye']
        rows.append(f"| {c['channel_id']} | {c['source_feature_index_1based']} | {lon:.6f}, {lat:.6f} | {x:.3f}, {y:.3f}, {z:.3f} | {c['mount_height_above_reference_platform_m']:.0f} | {c['vertical_fov_deg']:.0f} | {-c['pitch_from_horizontal_deg']:.2f} |")
    warning=(f"截图进程退出码为`{native_exit}`（`0xC0000005`），发生在9张图完成后。图片已全部解码核对；两个最终工程由独立的非渲染SDK进程重新打开验证通过。此处只确认相机产物，不将非零退出码写成干净退出。" if native_exit else '最终原生截图进程退出码为0；两个工程的独立重新打开校验通过。')
    text=f"""# 参考世界2至10号通道相机设置与验证

日期：{DATE}。状态：9台相机已加入参考世界及回放工程，并接入后续生成流程；按用户反馈完成近景调整。

![2至10号通道相机原生近景预览](assets/{STEM}.png)

## 用户要求与最终口径

使用用户提供的GeoJSON平面位置，暂时只启用2—10号通道。用户随后要求“除4号通道外，其他的视角都太宽了，太高了。与4号通道类似即可”。本次保留4号的原位置、目标点和45°视场；其余8台降至参考平台面上方6米，视场改为45°，聚焦局部通行窗口。俯角通常与4号相同，3号为对准实际台阶调为33°。

经纬度与水平位置全部保留。高度相对模型平台标高3.124米设置，并非GeoJSON提供的实测高度。缩小取景后不再要求整段台阶、坡道或全通道宽度全部入镜；覆盖以最终画面和局部观测范围为准。

## 坐标与相机目录

原始点保存在[GeoJSON](../../config/sources/2026-11-12_参考世界相机点.geojson)。14点无属性编号及高度，明确使用前9点依次对应2—10号，其余5点不启用。第3—7点在场景地理配准下与原生4—8号通道上端相距约2—6米，2、3、9、10号另有同名显示石阶/坡道供定位。

源坐标按WGS84（EPSG:4326）处理，投影到EPSG:32651。模型换算为`x=E-355776.1107084543`、`z=3457272.9634662997-N`，`y`为模型相对高程；不吸附或移动输入的平面位置。

| 通道 | GeoJSON点序号 | 经度、纬度 | 模型相机x、y、z（米） | 相对平台高度（米） | 垂直视场（度） | 向下俯角（度） |
| --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(rows)}

朝向、上方向、局部观测窗口、理想投影检查和来源哈希保存在[生效配置](../../config/bund_reference.json)；可编辑的视角设置在[相机设置](../../config/reference_camera_setup.json)。新增参考世界生成时自动读取这些设置，原生渲染与Blender渲染均使用各相机的有效视场角。

## 工程与验证

- [参考世界工程](../../artifacts/bund_reference/bund_reference.mm)及[回放工程](../../artifacts/bund_reference/bund_reference_replay.mm)均包含`RW_camera_channel_02`至`RW_camera_channel_10`九个书签。
- 已核对4号姿态和全部经纬度/水平位置保持一致；9张1280×720原生图像可解码，两个最终工程可重新打开，保存的视场与配置一致。
- 原始源工程的{len(source_objects)}个对象在生成工程中保持一致；回放工程的{len(non_cameras)}个非相机对象保持一致。40条旅程、1092人需求以及既有回放数据库均未改变。
- 未重新运行660秒仿真，也未重录9段完整视频。4—8号画面复用既有60秒回放；2、3、9、10号显示几何存在，但尚无相应原生通行连接，因此不把画面没有行人解释为零客流。
- 历史三个视角的视频、标定与检测仍属于此前素材，不代表当前九机布局的标定或视频成果。

{warning}

独立产物检查：[相机安装验证](../../artifacts/bund_reference/camera_install_verification.json)。配置哈希`{summary['configuration_sha256']}`；原始源工程哈希`{summary['source_project_sha256']}`。修改前备份在`{stage.relative_to(ROOT).as_posix()}/before/`。

复现生成配置：`python scripts/prepare_bund_reference.py`；完整参考世界流水线仍使用`scripts/bund_reference.ps1`。仅改变已存在回放的相机时，可用`scripts/update_reference_replay_cameras_sdk.py`写入独立候选目录，再核对原生截图和工程，避免重新仿真。
"""
    report_path=ROOT/'doc/record'/(STEM+'.md')
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text(text,encoding='utf-8')
    print(json.dumps(dict(report=str(report_path),preview=str(png),native_preview_exit_code=native_exit,artifact_checks_passed=True),ensure_ascii=False))


if __name__=='__main__':main()
