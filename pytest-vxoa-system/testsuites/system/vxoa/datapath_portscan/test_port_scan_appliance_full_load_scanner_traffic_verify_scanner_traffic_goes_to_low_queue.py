import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *



pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.TestPortScanAppFullLoadVerifyScannerTrafficGoesToLowQueue
]
class TestPortScanAppFullLoadVerifyScannerTrafficGoesToLowQueue(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46636: Appliance is running with full load, run scanner traffic, verify using tunbug tl scanner traffic is going through low priority queue
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "low_que"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.sendTrafficByIperf()
        self.sendNmapTraffic()
        self.step.genStep("Wait for 5s.")
        time.sleep(5)
        self.verifyTrafficOnLowQueue()

    def test_PortScanAppFullLoadVerifyScannerTrafficGoesToLowQueue(self):
        self.systemVxoaPortScanTemp()

    def sendTrafficByIperf(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send UDP flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf -s -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf -c  %s -t 160 -b 198M -l 8K -u -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def sendNmapTraffic(self):
        self.step.genStep("Send flows from tga to tgb.")
        self.tga['tgsess'].execute('nohup nmap -p 1-65535 -T4 -A -v --host-timeout 10m %s &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def verifyTrafficOnLowQueue(self):
        self.ori_list = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.ori_enq = 0
        for i in self.ori_list:
            self.ori_enq += int(i)
        self.step.genStep("Wait for 50 sec.")
        time.sleep(50)
        self.curr_list = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.curr_enq = 0
        for i in self.curr_list:
            self.curr_enq += int(i)

        assert_true(int(self.curr_enq) > int(self.ori_enq))