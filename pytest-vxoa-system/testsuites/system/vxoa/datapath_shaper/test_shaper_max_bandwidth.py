import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_max_bandwidth
]
class TestShaperMaxBandwidth(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-24071: Verify shaper max bandwidth

    author: yizhang
    """
    def init(self):
        self.min_bw_pc = [20, 20]
        self.ew_pc = [59, 10]
        self.max_bw_pc = [30, 100]
    
    def getExpBW(self):
        self.exp_bw1 = self.max_bw * self.min_bw_pc[0] / 100
        self.exp_bw2 = self.max_bw * self.min_bw_pc[1] / 100
        left_bw = self.max_bw - self.exp_bw1 - self.exp_bw2
        if (self.exp_bw1 + left_bw * self.ew_pc[0] / (self.ew_pc[0] + self.ew_pc[1])) > self.max_bw * self.max_bw_pc[0] / 100:
            self.exp_bw1 = self.max_bw * self.max_bw_pc[0] / 100
            self.exp_bw2 = self.max_bw - self.exp_bw1
        else:
            self.exp_bw1 = self.exp_bw1 + left_bw * self.ew_pc[0] / (self.ew_pc[0] + self.ew_pc[1])
            self.exp_bw2 = self.max_bw - self.exp_bw1
        self.exp_bw = [self.exp_bw1, self.exp_bw2]
        
    def test_ShaperMaxBandwidth(self):
        self.systemVxoaShaperTemp()
