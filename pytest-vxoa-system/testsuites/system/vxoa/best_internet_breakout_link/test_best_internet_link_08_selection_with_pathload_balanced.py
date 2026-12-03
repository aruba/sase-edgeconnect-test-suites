import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_8_selection_with_pathload_balanced
]
class TestSelectionWithPathloadBalanced(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link 8:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 2
        self.serviceLevelObjective = 2  # 5
        self.excludeBrownoutLinks = True
        self.decisionCount = "3"
        # self.bkupDisiCount = "0"
        self.inet_link_rank_based = "MOS attribute and loadbalance pathload"
        #self.priList = "2 4 6"
        self.priList = ["wan1", "wan2", "lan2"]
        self.route_lan_routing = "lan0"

    def test_best_internet_link_8_selection_with_pathload_balanced(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def after(self):
        self.abortSendTraffics()
        #Send traffic at a time and then verify
        #self.sendTraffic(dst_ip="<redacted-ip>")
        #self.sendTraffic(dst_ip="<redacted-ip>")
        #self.sendTraffic(dst_ip="<redacted-ip>")
        #self.sendTraffic(dst_ip="<redacted-ip>")
        #self.tgb['tgsess'].execute("nohup ping <redacted-ip> & " + '\n' + "nohup ping <redacted-ip> & " +'\n'+"nohup ping <redacted-ip> & " +'\n'+ "nohup ping <redacted-ip> & ")
        self.tgb['tgsess'].execute(("nohup ping " + lab_credentials.get('ip_0385') + " & "))
        self.tgb['tgsess'].execute(("nohup ping " + lab_credentials.get('ip_0383') + " & "))
        self.tgb['tgsess'].execute(("nohup ping " + lab_credentials.get('ip_2814') + " & "))
        self.tgb['tgsess'].execute(("nohup ping " + lab_credentials.get('ip_2437') + " & "))
        
        # Ping <redacted-ip> from tgb
        #self.sendTraffic(dst_ip="<redacted-ip>")
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        # self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

        # Ping <redacted-ip> from tgb
        #self.sendTraffic(dst_ip="<redacted-ip>")
        self.config_tx = "Passthrough_INET2_%s" % self.overlay_name
        # self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET2_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

        # Ping www.cnn.com from tgb
        #self.sendTraffic(dst_ip="<redacted-ip>")
        self.config_tx = "Passthrough_INET3_%s" % self.overlay_name
        # self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_2814')), count=1, index=0, sp_index=1)

        # Ping <redacted-domain> from tgb
        #self.sendTraffic(dst_ip="<redacted-domain>")
        #self.sendTraffic(dst_ip="<redacted-ip>")
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        # self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_2437')), count=1, index=0, sp_index=1)
