import json,pathlib,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from paper_b_runtime import ExperimentRuntime
from paper_b_observations import history_signature
class PlatformTests(unittest.TestCase):
    def test_observation_reuse_requires_identical_points_ids_and_window(self):
        rows=[dict(t=180,native_id=1,p=[1,2,3])];key=history_signature(rows,300,120)
        self.assertEqual(key,history_signature(json.loads(json.dumps(rows)),300,120))
        self.assertNotEqual(key,history_signature(rows,301,120))
        rows[0]['native_id']=2;self.assertNotEqual(key,history_signature(rows,300,120))
        rows[0]['native_id']=1;rows[0]['p'][0]=1.001;self.assertNotEqual(key,history_signature(rows,300,120))
    def setup_runtime(self,d,remaining):
        seed=pathlib.Path(d)/'seed.json';seed.write_text(json.dumps(dict(positions=[[1,2,3]]*3,background_remaining_s=[60,90,120])))
        spec=dict(schema_version=1,experiment_id='test',scenario_id='short',control_id='u0',replicate_id=0,behavior_config=str(pathlib.Path(d)/'cfg'),output_dir=d,t0_s=300,history_s=120,remaining_dwell_s=remaining,cohort_limit=1,status='development',minimum_cutoff_platform=2,platform_seed_file=str(seed))
        p=pathlib.Path(d)/'spec';p.write_text(json.dumps(spec));return ExperimentRuntime(str(p))
    def test_seeded_worlds_change_only_selected_dwell(self):
        with tempfile.TemporaryDirectory() as d:
            a=self.setup_runtime(d,20);b=self.setup_runtime(d,600)
            self.assertEqual(a.dwell_seconds({'id':1},2,0),318)
            self.assertEqual(b.dwell_seconds({'id':1},2,0),898)
            self.assertEqual(a.dwell_seconds({'id':2},2,0),b.dwell_seconds({'id':2},2,0))
    def test_road_population_cannot_satisfy_platform_requirement(self):
        with tempfile.TemporaryDirectory() as d:
            r=self.setup_runtime(d,20)
            with self.assertRaisesRegex(RuntimeError,'Platform load'):r.before_step({i:{'floor':'NJ_Ground'} for i in range(5000)},300,None)
if __name__=='__main__':unittest.main()
