import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_change_max_bw_20m_max_bw_pc_80_max_bw_abs_5000
]
class TestShaperChangeMaxBw20mMaxBwPc80MaxBwAbs5000(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32510: System BW = 20M, TC1 % Max BW  = 80, Abs = 5000, verify TC1 max BW is getting Min of TC1 max % BW and abs max b/w.

    author: yizhang
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [80, None, None, None, None, None]
        self.max_bw_abs = [5000, None, None, None, None, None]

    def getExpBW(self):
        self.exp_bw = [min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0])]

    def test_shaper_change_max_bw_20m_max_bw_pc_80_max_bw_abs_5000(self):
        self.systemVxoaShaperTemp()