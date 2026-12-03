import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.TestPortScan100UDPFlowsAndScannerTrafficVerifyScannerTrafficGoesToLowQueue
]
class TestPortScan100UDPFlowsAndScannerTrafficVerifyScannerTrafficGoesToLowQueue(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46624: Start UDP traffic with 100 flows, start scanner traffic, verify scanner traffic is going through low priority queue.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "low_que"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.sendUDPTraffic()
        self.sendNmapTraffic()
        self.verifyTrafficOnLowQueue()

    def test_PortScan100UDPFlowsAndScannerTrafficVerifyScannerTrafficGoesToLowQueue(self):
        self.systemVxoaPortScanTemp()

    def sendUDPTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send 100 UDP flows from tga to tgb.")
        self.tgb['tgsess'].execute('nohup iperf -s -P 100 -p 2481 &')
        self.tga['tgsess'].execute('nohup iperf -c %s -P 100 -t 120 -b 4.000000M -l 8K -u -p 2481 &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def verifyTrafficOnLowQueue(self):
        self.ori_list = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.ori_enq = 0
        for i in self.ori_list:
            self.ori_enq += int(i)
        time.sleep(10)
        self.curr_list = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.curr_enq = 0
        for i in self.curr_list:
            self.curr_enq += int(i)

        assert_true(int(self.curr_enq) > int(self.ori_enq))

