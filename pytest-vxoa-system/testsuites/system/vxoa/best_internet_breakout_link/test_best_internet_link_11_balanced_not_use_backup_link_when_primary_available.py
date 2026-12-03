import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_11_balanced_not_use_backup_link_when_primary_available
]
class TestSelectionBalancedPerformanceThresholdLatencyCrossed(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link 11:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.breakout_pri = [str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                             str(self.wan_labels[self.drive_data['wan_labels'][2]])]
        self.breakout_backup = [str(self.wan_labels[self.drive_data['wan_labels'][3]])]
        self.pathLoad = 2
        self.serviceLevelObjective = 2
        # self.excludeBrownoutLinks = True
        self.decisionCount = "2"
        self.bkupDisiCount = "1"
        #self.priList = "2 4"
        self.priList = ["wan1", "wan2",]
        #self.bkupList = "6"
        self.bkupList = ["lan2"]
        self.route_lan_routing = "lan0"

    def test_best_internet_link_11_balanced_not_use_backup_link_when_primary_available(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def after(self):
        self.abortSendTraffics()
        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        #self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        self.config_tx = "Passthrough_INET2_%s" % self.overlay_name
        #self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET2_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

        # Ping www.cnn.com from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_2814')))
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        #self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_2814')), count=1, index=0, sp_index=1)

        # Ping <redacted-domain> from tgb
        #self.sendTraffic(dst_ip="<redacted-domain>")
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_2437')))
        self.config_tx = "Passthrough_INET2_%s" % self.overlay_name
        #self.best_reason = "(0x81):MOS loadbalance"
        self.best_reason = "(0x1):MOS"
        self.route_wan_routing = "Passthrough_INET2_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_2437')), count=1, index=0, sp_index=1)


