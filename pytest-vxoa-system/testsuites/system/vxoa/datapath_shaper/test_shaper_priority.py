import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_priority
]
class TestShaperPriority(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-24074: Verify shaper priority

    author: yizhang
    """
    def init(self):
        self.min_bw_pc = [20, 80]
    
    def getExpBW(self):
        self.exp_bw1 = self.max_bw * self.min_bw_pc[0] / 100
        self.exp_bw2 = self.max_bw * self.min_bw_pc[1] / 100
        self.exp_bw = [self.exp_bw1, self.exp_bw2]

    def test_ShaperPriority(self):
        self.systemVxoaShaperTemp()
