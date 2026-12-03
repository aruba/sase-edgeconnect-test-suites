import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.TestPortScanPassthroughAndScannerTrafficVerifyPassthroughTrafficDoNotGetReset
]
class TestPortScanPassthroughAndScannerTrafficVerifyPassthroughTrafficDoNotGetReset(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46635: Run pass through traffic, start scanner traffic, verify pass through traffic does not get reset or does not see high latency.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "scan"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.configRoutePolicy()
        self.sendUDPTraffic()
        self.sendNmapTraffic()
        self.step.genStep("Verify passthrough flows don't get reset")
        self.verifyExistPassthroughFlows()

    def test_PortScanPassthroughAndScannerTrafficVerifyPassthroughTrafficDoNotGetReset(self):
        self.systemVxoaPortScanTemp()

    def configRoutePolicy(self, type="unshaped"):
        for i in range(1):
            self.step.genStep('Add route policy on both appliances.')
            self.spsessions[i].execute("no route-map map1 10")
            self.spsessions[i].execute('route-map map1 10 match matchstr any')
            self.spsessions[i].execute("route-map map1 10 set pass-through %s" % type)
            self.step.genStep("Wait for 10s.")
            time.sleep(10)

    def sendUDPTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send UDP flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf -c  %s -t 120 -b 4.000000M -l 8K -u -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def sendNmapTraffic(self):
        self.step.genStep("Send flows from tga to tgb.")
        self.tga['tgsess'].execute('nohup nmap -p 1-65535 -T4 -A -v --host-timeout 10m %s &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def verifyExistPassthroughFlows(self):
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgb['datapath_ip'], protocol="udp"))

