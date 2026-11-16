import json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from paper_b_protocol import load_protocol
from paper_b_subset_layout import derive
from bund_behavior_routes import trip

class SubsetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.protocol=load_protocol(ROOT/'config/paper_b_channels4_8.json')
        # An explicit temporary workspace holds derived JSON only; native projects are not mutated.
        cls.temp=tempfile.TemporaryDirectory(dir=str(ROOT/'artifacts'))
        cls.base=Path(cls.temp.name).resolve();assert cls.base.is_relative_to((ROOT/'artifacts').resolve())
        layout=derive(ROOT,cls.base,cls.protocol);cls.layout=json.loads((ROOT/layout).read_text(encoding='utf8'))
    @classmethod
    def tearDownClass(cls):
        assert cls.base.is_relative_to((ROOT/'artifacts').resolve());cls.temp.cleanup()
    def test_all_twenty_five_up_down_pairs_stay_in_subset(self):
        for up in range(4,9):
            for down in range(4,9):
                for origin in ['west_end','henan_junction']:
                    plan=trip(self.layout,origin,up,down)
                    self.assertEqual([r['channel'] for r in plan if r.get('event')=='channel_entry'],[up])
                    self.assertEqual([r['channel'] for r in plan if r.get('event')=='down_entry'],[down])
                    self.assertEqual([r['channel'] for r in plan if r.get('event')=='down_complete'],[down])
                    stop=next(i for i,r in enumerate(plan) if r.get('event')=='viewing_stop')
                    entry=next(i for i,r in enumerate(plan) if r.get('event')=='down_entry')
                    self.assertLess(stop,entry)
                    self.assertTrue(all('10' not in r.get('node','') for r in plan if r.get('stage') in ['platform_tour','down_channel','lower_return']))
    def test_no_long_jump_reintroduced(self):
        for up in range(4,9):
            for down in range(4,9):
                positions=[self.layout['portals'][r['node']]['position'] for r in trip(self.layout,'west_end',up,down) if 'node' in r]
                self.assertLess(max(sum((x-y)**2 for x,y in zip(a,b))**.5 for a,b in zip(positions,positions[1:])),500)
    def test_protocol_has_both_single_direction_measures(self):
        self.assertEqual(self.protocol['controls']['u7_up']['channel_modes'],{'7':'up_only'})
        self.assertEqual(self.protocol['controls']['u7_down']['channel_modes'],{'7':'down_only'})

if __name__=='__main__':unittest.main()
