"""Initialize native route maps without demand, isolating goal-count memory."""
import os,json,time,traceback
import massmotion_11_0 as mm
project=os.environ['BUND_BENCH_PROJECT'];layout=json.load(open(os.environ['BUND_BENCH_LAYOUT'],encoding='utf8'));out=os.environ['BUND_BENCH_DIR']
report=dict(success=False,phase='opening',navigation_grid_m=.2,threads=8,portals=len(layout['portals']),wait_spaces=8,extra_goals=len(layout['portals'])+8)
p=sim=None;start=time.time()
def persist():json.dump(report,open(os.path.join(out,'native_report.json'),'w'),indent=2)
try:
    persist();p=mm.Project.open(project)
    for j in list(p.get_journeys()):p.remove_and_delete_object(j.get_name())
    goals=[p.get_portal(n).get_id() for n in layout['portals']]+[p.get_wait_space(r['name']).get_id() for group in layout['queue_sets'].values() for r in group]
    options=mm.SimulationOptions();options.set_thread_count(8);options.add_extra_goals(goals)
    report.update(phase='initializing');persist()
    sim=mm.Simulation.create(p,'MemoryInitialization',os.path.join(out,'initialization.mmdb'),options)
    report.update(valid=sim.is_valid(),issues=[i.get_summary()+': '+i.get_description() for i in sim.get_issues()],initialization_seconds=time.time()-start)
    if sim.is_valid():sim.step()
    report.update(phase='complete',success=sim.is_valid() and not report['issues']);persist()
except Exception:report.update(phase='failed',error=traceback.format_exc())
finally:
    if sim:del sim
    if p:p.close()
    report['elapsed_seconds']=time.time()-start;persist()
print('MEMORY_BENCHMARK',report['success'],report.get('error',''))
