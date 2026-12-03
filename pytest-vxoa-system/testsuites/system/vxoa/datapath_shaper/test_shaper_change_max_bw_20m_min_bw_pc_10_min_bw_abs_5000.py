import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_change_max_bw_20m_min_bw_pc_10_min_bw_abs_5000
]
class TestShaperChangeMaxBw20mMinBwPc10MinBwAbs5000(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32448: System BW = 20M, TC1 % Min BW = 10, Abs = 5000, verify TC1 min BW is getting Max of TC1 min % BW and abs min b/w.

    author: yizhang
    """
    def init(self):
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.min_bw_pc = [10, None, None, None, None, None]
        self.min_bw_abs = [5000, None, None, None, None, None]

    def getExpBW(self):
        self.exp_bw = [max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0])]

    def test_shaper_change_max_bw_20m_min_bw_pc_10_min_bw_abs_5000(self):
        self.systemVxoaShaperTemp()
