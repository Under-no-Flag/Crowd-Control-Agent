import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from paper_b_runtime import ExperimentRuntime

class SelectionTests(unittest.TestCase):
    def runtime(self,folder,remaining=20,selection=None):
        spec=dict(schema_version=1,experiment_id='test',scenario_id='short',control_id='u0',replicate_id=0,
                  behavior_config=str(Path(folder).resolve()/'behavior.json'),output_dir=str(Path(folder).resolve()),
                  t0_s=1800,history_s=120,remaining_dwell_s=remaining,cohort_limit=2,status='development')
        if selection is not None:spec['cohort_selection_history_s']=selection
        p=Path(folder)/'spec.json';p.write_text(json.dumps(spec),encoding='utf8')
        return ExperimentRuntime(str(p))

    def test_earlier_selection_preserves_public_history_and_common_hold(self):
        with tempfile.TemporaryDirectory() as d:
            short=self.runtime(d,20,600);long=self.runtime(d,600,600)
            self.assertEqual(short.spec['history_s'],120)
            self.assertEqual(1300+short.dwell_seconds({'id':1},1300,20),1820)
            self.assertEqual(1300+long.dwell_seconds({'id':1},1300,20),2400)
            self.assertEqual(short.selected,long.selected)
            self.assertGreater(1820,1800)

    def test_default_window_and_predeclared_cap(self):
        with tempfile.TemporaryDirectory() as d:
            old=self.runtime(d)
            self.assertEqual(old.dwell_seconds({'id':1},1300,20),20)
            self.assertEqual(old.selected,[])
            for i in range(3):old.dwell_seconds({'id':i},1700,20)
            self.assertEqual(old.selected,[0,1])

    def test_invalid_selection_window_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            for selection in [0,-1,1800,float('nan')]:
                with self.assertRaises(ValueError):self.runtime(d,selection=selection)

if __name__=='__main__':unittest.main()
