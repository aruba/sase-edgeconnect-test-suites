import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_change_max_bw_100m_max_bw_pc_100_max_bw_abs_12000
]
class TestShaperChangeMaxBw100mMaxBwPc100MaxBwAbs12000(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32513: System BW = 100M, TC1 % Max BW  = 100, Abs = 12000, verify TC1 max BW is getting Min of TC1 max % BW and abs max b/w.

    author: yizhang
    """
    def init(self):
        self.max_bw = 100000
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [100, None, None, None, None, None]
        self.max_bw_abs = [12000, None, None, None, None, None]

    def getExpBW(self):
        self.exp_bw = [min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0])]

    def test_shaper_change_max_bw_100m_max_bw_pc_100_max_bw_abs_12000(self):
        self.systemVxoaShaperTemp()