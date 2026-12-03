import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b4,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_interface_outbound
]
class TestShaperAbsoluteMinBandwidthInterfaceOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32465: Verify Absolute Min BW with interface shaper. (Outbound Shaper)

    author: yizhang
    """
    def init(self):
        self.protocol = 'tcp'
        # VXOA-47604: Passthrough traffic through wan0 didn't use the interface shaper wan0
        # Zhigang: I suspect it never works for unidirectional traffic like UDP. The default passthrough
        # tunnel traffic depends on return (wan to lan) packet to discover wan interface because we don't
        # do routing in outbound to decide wan interface. If you try tcp traffic, it should work.
        self.interface = 'wan0'
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.min_bw_pc = [10, 20, 30, 20, 10]
        self.min_bw_abs = [2500, 4500, 5000, 4500, 2500]

    def getExpBW(self):
        bw1 = max(self.max_bw * self.min_bw_pc[0] / 100, self.min_bw_abs[0]) #2500
        bw2 = max(self.max_bw * self.min_bw_pc[1] / 100, self.min_bw_abs[1]) #4500
        bw3 = max(self.max_bw * self.min_bw_pc[2] / 100, self.min_bw_abs[2]) #6000
        bw4 = max(self.max_bw * self.min_bw_pc[3] / 100, self.min_bw_abs[3]) #4500
        bw5 = self.max_bw - bw1 - bw2 - bw3 - bw4 #2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_shaper_absolute_min_bandwidth_interface_outbound(self):
        self.systemVxoaShaperTemp()
