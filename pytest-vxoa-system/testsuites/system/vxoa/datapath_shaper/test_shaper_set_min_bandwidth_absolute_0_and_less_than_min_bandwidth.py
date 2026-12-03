import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_set_min_bandwidth_absolute_0_and_less_than_min_bandwidth
]
class TestShaperMinBandwidthAbsolute0LessthanMinBW(SystemVxoaShaperWithBandWidthAbsoluteTemp, TestCase):
    """
    VXOA-39816
    Set min bandwidth absolute 0 and less than min bandwidth
    author: lyang
    """
    def init(self):
        self.min_bw1_pc = 20
        self.min_bw1_abs = 0
        self.min_bw2_pc = 20
        self.min_bw2_abs = 0
        self.ew1_pc = 59
        self.ew2_pc = 10
        self.max_bw1_pc = 30
        self.max_bw1_abs = 10000000
        self.max_bw2_pc = 100
        self.max_bw2_abs = 10000000

    def test_shaper_set_min_bandwidth_absolute_0_and_less_than_min_bandwidth(self):
        self.SystemVxoaShaperWithBandWidthAbsoluteTemp()
