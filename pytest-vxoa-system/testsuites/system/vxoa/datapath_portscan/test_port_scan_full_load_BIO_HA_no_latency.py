import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_full_load_BIO_HA_no_latency
]
class TestPortScanBIOHANoLatency(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46632:Run full appliance load, start scanner traffic, verify appliance does not see lot of latency
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "full_load"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.step.genStep("Config bandwidth total 8000k")
        self.spsessions[0].execute("shaper outbound wan max-bandwidth 8000")
        self.spsessions[0].execute("shaper inbound wan max-bandwidth 8000")
        self.configACLPolicy()
        self.configOverlay()
        self.step.genStep("Send traffic 8000k.")
        self.abortSendTraffics()
        self.sendIperfTraffic()
        self.sendNmapTraffic()
        self.step.genStep("Verify no latency.")
        #Underlay
        tunnelID1 = self.getTunnelID(self.tunnel_internet)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID1)
        tunnelID2 = self.getTunnelID(self.tunnel_mpls)
        self.verifyDelayJitterLossIntroduced(self.spsessions[0], tunnelID2)

    def test_port_scan_full_load_BIO_HA_no_latency(self):
        self.systemVxoaPortScanTemp()

    def sendIperfTraffic(self):
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 8.000000M -l 128K -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 8.000000M -l 128K -p 2481 &' % self.tb_para['TG2_DPIP'])