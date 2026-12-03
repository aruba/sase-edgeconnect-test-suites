import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_5tc_max_of_min_bw_pc_abs
]
class TestShaper5tcMaxOfMinBwPcAbs(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32455: Run traffic on 5 traffic classes and verify each TC is getting min BW based on max of % min bw and abs min bw.

    author: yizhang
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.min_bw_pc = [10, 20, 30, 20, 50]
        self.min_bw_abs = [5000, 5000, 5000, 2000, 5000]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #5000
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #5000
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2]) #6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3]) #4000
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_shaper_5tc_max_of_min_bw_pc_abs(self):
        self.systemVxoaShaperTemp()