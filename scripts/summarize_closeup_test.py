import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];out=root/'artifacts/closeup_baidu'
new=json.loads((out/'comparison.json').read_text(encoding='utf8'));assert new['success']
old=json.loads((root/'artifacts/baidu_tracking/20261111_105639/report.json').read_text(encoding='utf8'))
audit=json.loads((root/'artifacts/people_scale_audit/scale_report.json').read_text(encoding='utf8'))
pixels=json.loads((root/'artifacts/people_scale_audit/pixel_size_comparison.json').read_text())
canvas=Image.new('RGB',(1920,1170),'white');font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
lines=['# 人物比例检查与近景4K百度复测','',f"28个模板的高度约1.72米；460个实例身高{audit['rendered_height_min_m']:.3f}至{audit['rendered_height_max_m']:.3f}米，均值{audit['rendered_height_mean_m']:.3f}米。场景单位METRIC，单位比例1；模板脚底局部Z=0。未调整人物模型比例。",'', '新测试原生渲染3840×2160，5Hz，三个20秒片段各100帧。使用原有轨迹和时间段，拉近分区摄像机。送API的图片来自原生PNG转JPEG，没有裁剪或放大，未使用视频插值增加样本。','', '| 视角 | 原720p远景均值 | 新4K近景均值 | 新最大值 | 成功请求 |','| --- | ---: | ---: | ---: | ---: |']
for row,test in enumerate(new['tests']):
    c=test['result'];prior=next(p for p in old['clips'] if p['name']==c['name'])
    lines.append(f"| {c['name']} | {prior['person_count_mean']} | {c['person_count_mean']} | {c['person_count_max']} | {c['successful_frames']}/100 |")
    path=Path(test['report']).parent/'tracking_contact_sheet.jpg'
    image=Image.open(path).convert('RGB');canvas.paste(image.crop((0,0,1920,390)),(0,row*390))
canvas.save(out/'closeup_tracking_contact_sheet.jpg',quality=95)
lines+=['','上表为API的person_num输出，不是人工真值或召回率。新旧视野覆盖范围不同，不能把人数均值的变化解释成准确率提升倍数。本次仍未验证遮挡标注下的召回率、IDF1、地面坐标或速度。','', '同批人物在新视锥内的几何投影身高中位数（不判断遮挡）：']
for p in pixels['cameras']:lines.append(f"- {p['camera']}: {p['old_median_height_px']:.1f}px → {p['new_median_height_px']:.1f}px")
lines+=['','素材仍是静态扫描人物沿轨迹移动、转向，无骨骼步态。渲染采用静态环境与深度遮挡合成，省略人物对环境的动态投影阴影。未修改原MassMotion工程和轨迹。','', '配置：config/closeup_cameras.json；人体测量：artifacts/people_scale_audit/；API逐帧结果位置见comparison.json。']
(out/'summary.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
doc_path = root/'doc/record/2026-11-11_人物比例与4K近景复测.md'
doc_path.parent.mkdir(parents=True, exist_ok=True)
doc_path.write_text('\n'.join(lines)+'\n',encoding='utf8')
print('\n'.join(lines))
