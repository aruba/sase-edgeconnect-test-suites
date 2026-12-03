import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.TestPortScanMultipleNmapTrafficVerifyTrafficGoesToLowQueue
]
class TestPortScanMultipleNmapTrafficVerifyTrafficGoesToLowQueue(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46620: Start multiple instances of scanner traffic using nmap, verify scanner traffic goes to low priority queue. Verify with tunbug t-l.
    author: shchen
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "low_que"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        n=0
        while n < 3:
            self.sendNmapTraffic()
            n = n + 1
        self.verifyTrafficOnLowQueue()

    def test_PortScanMultipleNmapTrafficVerifyTrafficGoesToLowQueue(self):
        self.systemVxoaPortScanTemp()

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
