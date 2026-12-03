import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_3_all_primary_link_crossed
]
class TestBestInetLinkAllPrimaryCrossed(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link3:
    author:zdai
    Modified scripts according to behaviour change -https://jira.example.com/browse/VXOA-57362.
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 1
        self.bw_crossed = "0x 3,0x 0"
        #self.decisionCount = "0"
        self.decisionCount = "2" #modified as per VXOA-57362
        self.priList = ["wan1", "wan2",] #modified as per VXOA-57362
        self.bkupDisiCount = "1"
        #self.bkupList = "6"
        self.bkupList = ["lan2"]

        self.route_lan_routing = "lan0"
        self.ol_data = {
                "name": self.overlay_name,
                "topology": {
                    "topologyType": 1,
                    "hubs": [],
                    "useRegions": False,
                    "externalHubs": []
                },
                "match": {
                    "overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % self.overlay_name
                },
                "brownoutThresholds": {
                    "loss": 0,
                    "latency": 0,
                    "jitter": 0
                },
                "wanPorts": {
                    "primary": [str(self.wan_labels[self.drive_data['wan_labels'][0]]),  # MPLS1
                                str(self.wan_labels[self.drive_data['wan_labels'][1]]),  # INET1
                                str(self.wan_labels[self.drive_data['wan_labels'][2]]),  # INET2
                                str(self.wan_labels[self.drive_data['wan_labels'][3]])],  # INET3
                    "secondary": [],
                    "backup": [],
                    "multiCrossConnect": {}
                },
                "bondingPolicy": 3,
                "useBackupOnBrownout": False,
                "pathLoading": 1,
                "minFecPercentage": 0,
                "maxFecPercentage": 20,
                "disqualifyBehavior": 2,
                "linkReorderFrequency": 2,
                "minPOCWait": 0,
                "maxPOCWait": 100,
                "fecWaitTime": 80,
                "useSecondaryOnBrownout": False,
                "trafficClass": "1",
                "boostTraffic": False,
                "overlayFallbackOption": "3",
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "internetPolicy": {
                    "policyList": [
                        "local_breakout"
                    ],
                    "localBreakout": {
                        "primary": [str(self.wan_labels[self.drive_data['wan_labels'][1]]),
                                    str(self.wan_labels[self.drive_data['wan_labels'][2]])
                                    ],
                        "backup": [str(self.wan_labels[self.drive_data['wan_labels'][3]])]
                    },
                    "pathLoad": 1,
                    "serviceLevelObjective": 5,
                    "brownoutLossThreshold": 0,
                    "brownoutLatencyThreshold": 0,
                    "brownoutJitterThreshold": 0,
                    "bandwidthThreshold": 80,
                    "excludeBrownoutLinks": False
                },
                "zoneId": 0
            }

    def test_best_internet_link_3_all_primary_link_crossed(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        # Configure very less bandwidth 5 kbps for INET1
        cmds = ["system router rtr3 dhcp vlan 0 inbound-max-bw 5", "system router rtr3 dhcp vlan 0 outbound-max-bw 5",
                "system router rtr4 dhcp vlan 0 inbound-max-bw 5", "system router rtr4 dhcp vlan 0 outbound-max-bw 5"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))
        self.step.genInfo("Wait 60s to be stable.")
        time.sleep(60)

    def after(self):
        # Ping <redacted-ip> from tgb
        self.abortSendTraffics()
        #self.route_wan_routing = "Passthrough_INET3_%s" % self.overlay_name
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name #Modified as per VXOA-57362
        # self.best_reason = "(0xd48):manual bw-limit-crossed-for-a-better-link partial-results primary-bwfull"
        #self.best_reason = "(0x648):manual bw-limit-crossed no-primary-link primary-bwfull"
        self.best_reason = "(0x48):manual bw-limit-crossed"   ##Modified as per VXOA-57362
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

    def restoreAdd(self):
        cmds = ["system router rtr3 dhcp vlan 0 inbound-max-bw 0",
                "system router rtr3 dhcp vlan 0 outbound-max-bw 4000",
                "system router rtr4 dhcp vlan 0 inbound-max-bw 0",
                "system router rtr4 dhcp vlan 0 outbound-max-bw 4000"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))
