import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.systemtest_vxoa_mini_reg,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_set_max_bandwidth_0_and_less_than_max_bandwidth_absolute
]
class TestShaperMaxBandwidth0LessthanMaxBWAbs(SystemVxoaShaperWithBandWidthAbsoluteTemp, TestCase):
    """
    VXOA-39817
    Set max bandwidth 0 and less than max bandwidth absolute
    author: lyang
    """
    def init(self):
        self.min_bw1_pc = 20
        self.min_bw1_abs = int((self.max_bw * self.min_bw1_pc / 100) * 1.25)
        self.min_bw2_pc = 20
        self.min_bw2_abs = int((self.max_bw * self.min_bw2_pc / 100) * 1.25)
        self.ew1_pc = 59
        self.ew2_pc = 10
        self.max_bw1_pc = 0
        self.max_bw1_abs = 1000
        self.max_bw2_pc = 0
        self.max_bw2_abs = 1000


    def test_shaper_set_max_bandwidth_0_and_less_than_max_bandwidth_absolute(self):
        self.SystemVxoaShaperWithBandWidthAbsoluteTemp()
