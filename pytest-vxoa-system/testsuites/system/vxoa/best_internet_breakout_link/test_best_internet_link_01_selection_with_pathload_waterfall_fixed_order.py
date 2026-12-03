import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_1_selection_with_pathload_waterfall_fixed_order
]
class TestSelectionWithPathloadFixedOrder(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link 1:
    author:zdai
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 1
        self.decisionCount = "3"
        self.bkupDisiCount = "0"
        self.inet_link_rank_based = "Manual attribute and waterfall pathload"
        #self.priList = "2 4 6"
        self.priList = ["wan1", "wan2", "lan2"]
        self.route_lan_routing = "lan0"

    def test_best_internet_link_1_selection_with_pathload_waterfall_fixed_order(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        self.abortSendTraffics()
        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))
        self.config_tx = "Passthrough_INET1_%s" % self.overlay_name
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)

        time.sleep(60)
        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        self.best_reason = "(0x8):manual"
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

    def after(self):
        self.step.genStep("Change Fixed Internet link INET3, INET1, and INET2.")
        data = {"internetPolicy": {
                "policyList": [
                    "local_breakout"
                ],
                "localBreakout": {
                    "primary": [str(self.wan_labels[self.drive_data['wan_labels'][3]]),
                                str(self.wan_labels[self.drive_data['wan_labels'][2]]),
                                str(self.wan_labels[self.drive_data['wan_labels'][1]])
                                ],
                    "backup": []
                },
                "pathLoad": 1,
                "serviceLevelObjective": 5,
                "brownoutLossThreshold": 0,
                "brownoutLatencyThreshold": 0,
                "brownoutJitterThreshold": 0,
                "bandwidthThreshold": 80,
                "excludeBrownoutLinks": False
            }
        }
        self.gmsrest.updateOverlay(self.ol_id, data)

        # self.synchronizeApplianceConfiguration()
        time.sleep(160)

        # Ping <redacted-ip> from tgb
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_2434')))
        # Check the flows should go INET3
        self.config_tx = None
        self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.verifyFlowDetail((lab_credentials.get('ip_2434')), count=1, index=0, sp_index=1)