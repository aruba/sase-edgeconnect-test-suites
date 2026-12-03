import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_BIO_HA_compare_latency
]
class TestPortScanBIOHACompareLatency(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46643:Overlay with bonding policy High Availability, start scanner traffic, compare latency
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "cross_ha_jitter"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.sendIperfTraffic()
        self.sendNmapTraffic()
        #Underlay
        tunnelID1 = self.getTunnelID(self.tunnel_internet)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID1)
        tunnelID2 = self.getTunnelID(self.tunnel_mpls)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID2)

    def test_port_scan_BIO_HA_compare_latency(self):
        self.systemVxoaPortScanTemp()

    def sendNmapTraffic(self):
        self.step.genStep("Send scanner traffic from tga to tgb.")
        self.tga['tgsess'].execute('nohup nmap -p 1-65535 -T4 -A -v --host-timeout 10m %s &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send scanner traffic to %s already" % self.tb_para['TG2_DPIP'])
