import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b1,
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_max_bandwidth_interface_outbound
]
class TestShaperAbsoluteMaxBandwidthInterfaceOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-32525: Verify Absolute Max BW with interface shaper. (Outbound Shaper)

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
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]

    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0])  # 3500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1])  # 3000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2])  # 2000
        bw4 = min(self.max_bw * self.max_bw_pc[3] / 100, self.max_bw_abs[3])  # 2000
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4])  # 2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5]

    def test_shaper_absolute_max_bandwidth_interface_outbound(self):
        self.systemVxoaShaperTemp()
