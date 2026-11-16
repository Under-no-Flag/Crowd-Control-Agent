"""Bounded high-load world construction; shared native pipeline and audits."""
import concurrent.futures,json,pathlib,sys,time,shutil
from run_paper_b_exploration import command,postprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/paper_b_stage1/highload5000_dt1_20261115'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def main():
    status=BASE/'construction_status.json'
    if status.exists():raise RuntimeError('Already registered; do not overwrite')
    state=dict(phase='native',completed=[],budget=4,started=time.time())
    def save():status.write_text(json.dumps(state,indent=2),encoding='utf8')
    save();shutil.copy2(__file__,BASE/'source_snapshot/run_paper_b_5000.py')
    def run(i):
        command([sys.executable,ROOT/'scripts/paper_b_pilot.py','run','--experiment',BASE,'--branch',i],BASE/('runner_'+str(i)+'.log'))
        print('NATIVE_COMPLETE',i,flush=True)
        return i
    try:
        # First full branch is the 1 Hz/high-load feasibility gate.
        state['completed'].append(run(0));save()
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            for f in concurrent.futures.as_completed([pool.submit(run,i) for i in [1,2,3]]):
                state['completed'].append(f.result());save()
        state['phase']='audit';save()
        result=postprocess(dict(id='highload5000_dt1',experiment=str(BASE)))
        from audit_paper_b_recovery import audit
        audit(BASE)
        rows=[]
        for path in load(BASE/'manifest.json')['branches']:
            s=load(pathlib.Path(path));b=pathlib.Path(s['output_dir']);r=load(b/'run_report.json');pre=load(b/'private_prestate.json')
            assert len(pre['actors'])>=4000 and r['trajectory_hz']==1
            rows.append(dict(scenario=s['scenario_id'],control=s['control_id'],cutoff_active=len(pre['actors']),
                             cutoff_platform=sum(a['floor']=='MainPlatform' for a in pre['actors']),cohort=r['cohort_size'],max_active=r['max_active']))
        state.update(phase='complete',finished=time.time(),loads=rows,comparisons=result['comparisons']);save()
        doc=ROOT/'doc/record/2026-11-15_5000人一秒步长观测相容场景.md'
        text=['# 5000人、1秒步长观测相容场景','',
              '状态：原生构建与组内相容核验完成；开发场景，尚非现场校准或独立验证。','',
              '总生成5000人（南京东路西端2000、河南中路3000），60—1860秒均匀生成；原生dt=1秒。2400秒截点、120秒相机历史、1200秒推演；要求截点实际在场至少4000人，未满足则中止，不在低负荷下启动措施。',
              '', '240名为差异群体上限，选取截点前1200秒内最先到达游览停留的行人；短/长情景剩余停留20/600秒，其余前态与需求配对。仅4—8号通道，7/8下行权重各0.4；管控版本2400—3000秒两通道只上不下，其后恢复。',
              '', '| 情景 | 措施 | 截点全域 | 截点MainPlatform | 实际差异人数 | 在场峰值 |', '| --- | --- | ---: | ---: | ---: | ---: |']
        for r in rows:text.append('| {scenario} | {control} | {cutoff_active} | {cutoff_platform} | {cohort} | {max_active} |'.format(**r))
        d=result['comparisons']['u78_up']['difference_of_effects_mean_people']
        text+=['',f'四分支23机公开历史完全一致，每分支{result["observation_records"]}条记录。目标片段R_platform_4_8的20分钟平均人数效果差D={d:.3f}人。D用于描述本组，不以显著或大幅为构建验收条件。',
               '', '1秒步长下修正了原有每5帧执行一次的队列调度，使其保持每秒调度。原生工程和回放均保存1Hz设置。未与0.2秒做数值等价验证；1秒轨迹可能漏记短连接的完整经过，不能把采样零违规当作亚秒级安全证明。原生闸门、控制事件、轨迹、数据库和相机回放核验均留存。',
               '', '全域高负荷不等于平台5000人。保留道路、斑马线的对向积压及未离场者；集中目标、固定下行出口、同步停留和非默认步长仍是模型假设，不据此推荐现场措施。',
               '', '[配置](../../config/paper_b_5000_dt1.json) · [相容与效果核验](../../artifacts/paper_b_stage1/highload5000_dt1_20261115/supplement_evaluation.json) · [运行状态](../../artifacts/paper_b_stage1/highload5000_dt1_20261115/construction_status.json)',
               '', '## 回放工程','']
        for r in rows:
            s,c=r['scenario'],r['control'];text.append(f'- [{s}/{c}](../../artifacts/paper_b_stage1/highload5000_dt1_20261115/{s}/{c}/r0/bund_behavior_replay.mm)')
        doc.write_text('\n'.join(text)+'\n',encoding='utf8')
        print('CONSTRUCTION_COMPLETE',json.dumps(state),flush=True)
    except Exception as e:
        state.update(phase='failed',error=repr(e));save();raise
if __name__=='__main__':main()
