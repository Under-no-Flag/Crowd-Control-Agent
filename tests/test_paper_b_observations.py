import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from paper_b_observations import publish,project,self_check

CAM=dict(name='c1',eye=[0,2,0],target=[0,2,10],up=[0,1,0],resolution=[1280,720],vertical_fov_deg=50)

class ObservationTests(unittest.TestCase):
    def test_projection_uses_camera_orientation(self):
        self_check([CAM,dict(CAM,up=[1,0,0])])

    def test_no_future_difference_or_cross_gap_identity(self):
        rows=[dict(t=t,native_id=17,p=[t,0,10]) for t in [0,1,3,4]]
        bundle=publish([CAM],rows,4,4,lambda c,p:np.ones(len(p),dtype=bool))
        r=bundle['records']
        self.assertIsNone(r[0]['velocity_mps']);self.assertEqual(r[1]['velocity_mps'],[1,0,0])
        self.assertIsNone(r[2]['velocity_mps']);self.assertNotEqual(r[1]['track_id'],r[2]['track_id'])
        self.assertTrue(all('native_id' not in row and 'goal' not in row for row in r))

    def test_outside_frustum_not_visible(self):
        _,visible=project(CAM,[[0,2,5],[0,2,-5],[100,2,5]])
        self.assertEqual(visible.tolist(),[True,False,False])

    def test_future_input_rejected(self):
        with self.assertRaises(ValueError):
            publish([CAM],[dict(t=5,native_id=1,p=[0,0,10])],4,4,lambda c,p:np.ones(len(p),dtype=bool))

if __name__=='__main__':unittest.main()
