import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_excess_weight
]
class TestShaperExcessWeight(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-24072: Verify shaper excess weight

    author: yizhang
    """
    def init(self):
        self.min_bw_pc = [80, 30]
        self.ew_pc = [10, 20]
        self.prio = [1, 2]
    
    def getExpBW(self):
        self.exp_bw1 = self.max_bw * self.min_bw_pc[0] / 100
        self.exp_bw2 = self.max_bw - self.exp_bw1
        self.exp_bw = [self.exp_bw1, self.exp_bw2]
        
    def test_ShaperExcessWeight(self):
        self.systemVxoaShaperTemp()
