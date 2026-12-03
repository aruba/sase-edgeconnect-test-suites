import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_change_priority_verify_max_bw
]
class TestShaperChangePriorityVerifyMaxBw(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32456: Change priority of TC2 = 1 and TC1 = 2, verify max BW on TC1 and TC2.

    author: yizhang
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['5', '2', '3', '4', '1']
        self.max_bw_pc = [100, 100, 20, 80, 50]
        self.max_bw_abs = [1000, 5000, 5000, 2000, 12000]
        self.min_bw_pc = [100, 100, 100, 100, 100]

    def getExpBW(self):
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4])  # 10000
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1])  # 5000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2])  # 4000
        bw4 = self.max_bw - bw5 - bw2 - bw3 # 1000
        bw1 = 0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_shaper_change_priority_verify_max_bw(self):
        self.systemVxoaShaperTemp()