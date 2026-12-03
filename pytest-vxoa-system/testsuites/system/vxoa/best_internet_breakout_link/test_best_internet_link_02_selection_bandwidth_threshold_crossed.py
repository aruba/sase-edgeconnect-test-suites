import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_2_selection_bandwidth_threshold_crossed
]
class TestSelectionBandwidthCrossed(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link2:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 1
        self.bw_crossed = "0x 1,0x 0"
        self.decisionCount = "2"
        #self.priList = "4 6"
        self.priList = ["wan2", "lan2"]
        self.route_lan_routing = "lan0"

    def test_best_internet_link_2_selection_bandwidth_threshold_crossed(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        # Configure very less bandwidth 5 kbps for INET1
        cmds = ["system router rtr3 dhcp vlan 0 inbound-max-bw 5", "system router rtr3 dhcp vlan 0 outbound-max-bw 5"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))

        # Ping <redacted-ip> from tgb
        self.config_tx = "Passthrough_INET2_%s" % self.overlay_name
        self.tx_action = "Passthrough_INET2_%s" % self.overlay_name
        self.rx_action = "Passthrough_INET2_%s" % self.overlay_name
        self.route_wan_routing = "Passthrough_INET2_%s" % self.overlay_name
        # self.best_reason = "(0x848):manual bw-limit-crossed-for-a-better-link"
        self.best_reason = "(0x48):manual bw-limit-crossed"
        time.sleep(60)
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        time.sleep(5)
        # appliancePostBySp(RestURL.FLOW_RECLASSIFICATION, {"spIds": []}, self.sps[1])
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

    def restoreAdd(self):
        cmds = ["system router rtr3 dhcp vlan 0 inbound-max-bw 0", "system router rtr3 dhcp vlan 0 outbound-max-bw 4000"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))
