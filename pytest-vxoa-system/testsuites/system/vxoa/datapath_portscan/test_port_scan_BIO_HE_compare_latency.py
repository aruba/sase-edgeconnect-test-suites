import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_BIO_HE_compare_latency
]
class TestPortScanBIOHECompareLatency(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46646:Overlay with bonding policy High Efficiency, start scanner traffic, compare latency
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.overlay_name = "cross_he_jitter"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.sendNmapTraffic()
        #Underlay
        tunnelID1 = self.getTunnelID(self.tunnel_internet)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID1)
        tunnelID2 = self.getTunnelID(self.tunnel_mpls)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID2)

    def test_port_scan_BIO_HE_compare_latency(self):
        self.systemVxoaPortScanTemp()