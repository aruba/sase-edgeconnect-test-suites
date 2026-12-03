import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.TestPortScanAppFullLoadStopScannerTrafficVerifyAllFlowsAreOkay
]
class TestPortScanAppFullLoadStopScannerTrafficVerifyAllFlowsAreOkay(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46637: Appliance is running with full load, stop scanner traffic, verify all established flows are running okay.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "low_que"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.sendNmapTraffic()
        self.sendTrafficByIperf()
        self.stopNmapTraffic()
        self.step.genStep("Wait for 5s.")
        time.sleep(10)
        self.verifyAllFlowsAreOkay()

    def test_PortScanAppFullLoadStopScannerTrafficVerifyAllFlowsAreOkay(self):
        self.systemVxoaPortScanTemp()

    def sendTrafficByIperf(self):
        self.clearFlows()
        time.sleep(30)
        self.verifyFlowEmpty()
        self.step.genStep("Send UDP flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf -c  %s -t 120 -b 198M -l 8K -u -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def stopNmapTraffic(self):
        self.step.genStep("Stop scanner traffic.")
        self.tga['tgsess'].execute("killall nmap")
        self.tgb['tgsess'].execute("killall nmap")

    def verifyAllFlowsAreOkay(self):
        self.step.genStep("Verify flow is running okay.")
        assert_true(self.verifyFlowsCount(1, self.tga['datapath_ip'], self.tgb['datapath_ip'], protocol="udp"))