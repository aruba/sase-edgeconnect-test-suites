import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_change_priority_verify_min_bw
]
class TestShaperChangePriorityVerifyMinBw(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32516: Change priority of TC2 = 1 and TC1 = 2, verify min BW on TC1 and TC2.

    author: yizhang
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['5', '2', '3', '4', '1']
        self.min_bw_pc = [10, 20, 30, 20, 50]
        self.min_bw_abs = [5000, 5000, 5000, 2000, 5000]

    def getExpBW(self):
        bw5 = max(self.max_bw * self.min_bw_pc[4] / 100, self.min_bw_abs[4])  # 10000
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1])  # 5000
        bw3 = self.max_bw - bw5 - bw2  # 5000
        bw4 = 0  # 0
        bw1 = 0  # 0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_shaper_change_priority_verify_min_bw(self):
        self.systemVxoaShaperTemp()