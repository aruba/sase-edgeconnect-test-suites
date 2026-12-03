import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_set_min_bandwidth_0_and_less_than_min_bandwidth_absolute
]
class TestShaperMinBandwidth0LessthanMinBWAbs(SystemVxoaShaperWithBandWidthAbsoluteTemp, TestCase):
    """
    VXOA-43901
    Set min bandwidth 0 and less than min bandwidth absolute
    author: lyang
    """
    def init(self):
        self.min_bw1_pc = 0
        self.min_bw1_abs = 1000
        self.min_bw2_pc = 0
        self.min_bw2_abs = 1000
        self.ew1_pc = 59
        self.ew2_pc = 10
        self.max_bw1_pc = 30
        self.max_bw1_abs = 10000000
        self.max_bw2_pc = 100
        self.max_bw2_abs = 10000000

    def test_shaper_set_min_bandwidth_0_and_less_than_min_bandwidth_absolute(self):
        self.SystemVxoaShaperWithBandWidthAbsoluteTemp()
