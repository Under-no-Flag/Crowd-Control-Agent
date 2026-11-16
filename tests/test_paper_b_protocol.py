import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from paper_b_protocol import load_protocol

class ProtocolTests(unittest.TestCase):
    def setUp(self):self.path=Path(__file__).resolve().parents[1]/'config/paper_b_stage1_development.json'
    def test_default_has_four_development_branches(self):
        c=load_protocol(self.path);self.assertEqual(len(c['controls'])*len(c['remaining_dwell_s']),4)
    def reject(self,key,value):
        c=json.loads(self.path.read_text(encoding='utf8'));c[key]=value
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'bad.json';p.write_text(json.dumps(c),encoding='utf8')
            with self.assertRaises(ValueError):load_protocol(p)
    def test_unknown_options_rejected(self):self.reject('use_truth',True)
    def test_budget_cannot_silently_expand(self):self.reject('max_native_runs',3)
    def test_no_control_beyond_horizon(self):self.reject('controls',{'u0':0,'u1':1500})
    def test_no_pretend_validation_preset(self):self.reject('status','validated')

if __name__=='__main__':unittest.main()
