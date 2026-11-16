import json,pathlib,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from paper_b_protocol import load_protocol
from paper_b_runtime import ExperimentRuntime
class HighLoadTests(unittest.TestCase):
    def test_explicit_native_rate_and_invalid_rate(self):
        c=json.loads((ROOT/'config/paper_b_5000_dt1.json').read_text(encoding='utf8'))
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'config.json'
            for rate in [1,5]:
                c['frame_rate']=rate;p.write_text(json.dumps(c),encoding='utf8')
                self.assertEqual(load_protocol(p)['frame_rate'],rate)
            for rate in [0,0.2,True,2]:
                c['frame_rate']=rate;p.write_text(json.dumps(c),encoding='utf8')
                with self.assertRaises(ValueError):load_protocol(p)
    def test_low_load_stops_before_control_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            s=dict(schema_version=1,experiment_id='test',scenario_id='short',control_id='u0',replicate_id=0,
                   behavior_config=str(pathlib.Path(d)/'behavior.json'),output_dir=d,t0_s=2400,history_s=120,
                   remaining_dwell_s=20,cohort_limit=240,status='development',minimum_cutoff_active=4000)
            p=pathlib.Path(d)/'run.json';p.write_text(json.dumps(s),encoding='utf8');r=ExperimentRuntime(str(p))
            r.before_step({},2399,None)
            with self.assertRaisesRegex(RuntimeError,'below registered'):r.before_step({},2400,None)
            self.assertFalse(r.snapshot_written)
if __name__=='__main__':unittest.main()
