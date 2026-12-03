import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_port_scan_tunbug_shows_queue,
    pytest.mark.skip()
]
# Disabling this test case because of the behaviour change. please refer the bug VXOA-59007
class TestPortScanTunbugQueue(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46618:Verify tunbug t-l shows 16 low priority queue.
    author:zdai
    """

    def init(self):
        self.bonding_policy = 1
        self.overlay_name = "show_queue"

    def systemVxoaPortScanTemp(self):
        self.configLabelsOnSP()
        self.configACLPolicy()
        self.configOverlay()
        self.sendNmapTraffic()
        low_que_exp = ["cpkt_rx_lo_0","cpkt_rx_lo_1","cpkt_rx_lo_2","cpkt_rx_lo_3","cpkt_rx_lo_4","cpkt_rx_lo_5",
                     "cpkt_rx_lo_6","cpkt_rx_lo_7","cpkt_rx_lo_8","cpkt_rx_lo_9","cpkt_rx_lo_10","cpkt_rx_lo_11",
                     "cpkt_rx_lo_12","cpkt_rx_lo_13","cpkt_rx_lo_14","cpkt_rx_lo_15"]
        low_que_act = self.get_queue(spsession=self.spsessions[0],vericolumn="Name",veriqueue="low")
        for i,info in enumerate(low_que_act):
            assert_equal(info,low_que_exp[i])

    def test_port_scan_verify_tunbug_shows_queue(self):
        self.systemVxoaPortScanTemp()
