import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_full_load_BIO_HA_no_crash
]
class TestPortScanBIOHANoCrash(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46631:Run full appliance load, start scanner traffic, verify appliance does not see any crash.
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
        self.step.genStep("Verify appliance should not crash")
        ret = self.spsessions[0].execute('sh clock')
        assert_true(ret != '')

    def test_port_scan_full_load_BIO_HA_no_crash(self):
        self.systemVxoaPortScanTemp()

    def sendIperfTraffic(self):
        self.step.genStep("Send flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf3 -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 8.000000M -l 128K -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.tga['tgsess'].execute('nohup iperf3 -c  %s -t 100 -b 8.000000M -l 128K -p 2481 &' % self.tb_para['TG2_DPIP'])