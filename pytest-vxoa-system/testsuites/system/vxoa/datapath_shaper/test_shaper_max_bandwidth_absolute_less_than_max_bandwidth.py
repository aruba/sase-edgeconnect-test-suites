import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_max_bandwidth_absolute_larger_than_max_bandwidth
]
class TestShaperMaxBandwidthAbsoluteLargerthanMaxBW(SystemVxoaShaperWithBandWidthAbsoluteTemp, TestCase):
    """
    VXOA-39827
    Verify that shaper inbound max bandwidth absolute less than max bandwidth
    author: lyang
    """
    def init(self):
        self.min_bw1_pc = 20
        self.min_bw1_abs = int((self.max_bw * self.min_bw1_pc / 100) * 1.25)
        self.min_bw2_pc = 20
        self.min_bw2_abs = int((self.max_bw * self.min_bw2_pc / 100) * 1.25)
        self.ew1_pc = 59
        self.ew2_pc = 10
        self.max_bw1_pc = 30
        self.max_bw1_abs = int((self.max_bw * self.max_bw1_pc / 100) * 0.7)
        self.max_bw2_pc = 100
        self.max_bw2_abs = int((self.max_bw * self.max_bw2_pc / 100) * 0.7)

    def test_shaper_max_bandwidth_absolute_larger_than_max_bandwidth(self):
        self.SystemVxoaShaperWithBandWidthAbsoluteTemp()
