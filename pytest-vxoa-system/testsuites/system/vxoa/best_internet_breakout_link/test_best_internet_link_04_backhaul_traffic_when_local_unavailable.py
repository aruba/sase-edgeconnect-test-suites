import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_best_inet_breakout_link,
    pytest.mark.best_inet_breakout_link_common,
    pytest.mark.inet_breakout_link_v1,
    pytest.mark.test_best_internet_link_4_backhaul_traffic_when_local_unavailable
]
class TestBestInetLinkBackhaulTrafficWhenLocalUnavailable(SystemVxoaBestInternetBreakTemp, TestCase):
    """
    VXOA-Best Internet Link4:
    author:zdai
    Modified scripts according to behaviour change -https://jira.example.com/browse/VXOA-57362.
    """

    def init(self):
        self.bonding_policy = 3
        self.pathLoad = 1
        self.bw_crossed = "0x 3,0x 0"
        self.inet_fallthru_next_policy = "0"
        #self.decisionCount = "0"
        self.decisionCount = "2" #Modified as per VXOA-57362
        self.priList = ["wan1", "wan2", ]  #Added as per VXOA-57362
        #self.bkupDisiCount = "0"
        self.bkupDisiCount = "1" #Modified as per VXOA-57362
        self.bkupList = ["lan2"] #Added as per VXOA-57362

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
                "overlayFallbackOption": "1",
                "lanDscp": "trust-lan",
                "wanDscp": "be",
                "internetPolicy": {
                    "policyList": [
                        "local_breakout", "backhaul_via_overlay"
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
        self.nexthop_ip = self.getNexthopIp(spsess=0, interface="wan1")

    def test_best_internet_link_4_backhaul_traffic_when_local_unavailable(self):
        self.systemVxoaBestInternetBreakoutTemp()

    def before(self):
        # Configure very less bandwidth 5 kbps for INET1
        cmds = ["system router rtr3 dhcp vlan 0 inbound-max-bw 5", "system router rtr3 dhcp vlan 0 outbound-max-bw 5",
                "system router rtr4 dhcp vlan 0 inbound-max-bw 5", "system router rtr4 dhcp vlan 0 outbound-max-bw 5",
                "system router rtr5 dhcp vlan 0 inbound-max-bw 5", "system router rtr5 dhcp vlan 0 outbound-max-bw 5"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))
        self.step.genInfo("Wait 2-3 mins to be stable.")
        time.sleep(130)

    def after(self):
        # Ping <redacted-ip> from tgb - It will fail - Changed
        self.abortSendTraffics()
        # self.tx_action = "Policy drop"
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        #self.lan_tx_action = "pass-through"
        #self.best_reason = "(0x1740):bw-limit-crossed partial-results no-primary-link primary-bwfull no-backup-link"
        self.best_reason = "(0x48):manual bw-limit-crossed" #modified as per VXOA-57362
        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0385')))
        self.verifyFlowDetail((lab_credentials.get('ip_0385')), count=1, index=0, sp_index=1)
        self.step.genStep("Enable following knob to follow preferred policy")
        data = {
                "internetPolicy": {
                    "policyList": [
                        "local_breakout", "backhaul_via_overlay"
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
                    "excludeBrownoutLinks": True
                }
        }
        self.gmsrest.updateOverlay(self.ol_id, data)
        # self.synchronizeApplianceConfiguration()
        time.sleep(120)
        self.bw_crossed = "0x 3,0x 0"
        self.inet_fallthru_next_policy = "1"
        #self.decisionCount = "0"
        #self.bkupDisiCount = "0"
        self.decisionCount = "2" #Modified as per VXOA-57362
        self.priList = ["wan1", "wan2", ]  #Added as per VXOA-57362
        self.bkupDisiCount = "1" #Modified as per VXOA-57362
        self.bkupList = ["lan2"] #Added as per VXOA-57362
        self.verifyBreakoutLink(self.spsessions[1])  # GMS-17032: Change "Exclude Links That Are Below Performance Thresholds" failed

        # Hairpin configuration commented as per VXOA-57362
        """
        cmds = ["subnet 0.0.0.0/0 nexthop %s interface wan1" % self.nexthop_ip,
                "subnet 0.0.0.0/0 nexthop %s interface wan1 comment ''" % self.nexthop_ip,
                "subnet 0.0.0.0/0 nexthop %s interface wan1 dir any" % self.nexthop_ip,
                "subnet 0.0.0.0/0 nexthop %s interface wan1 metric 10" % self.nexthop_ip]
        map(lambda x: self.spsessions[0].execute(x), cmds) 
        """
        # Ping <redacted-ip> and check flows - Ping is successful
        self.abortSendTraffics()

        self.sendTraffic(dst_ip=(lab_credentials.get('ip_0383')))
        self.step.genStep("Verify on ECVB.")
        #self.tx_action = self.tunnel_overlay2
        self.tx_action = "Passthrough_INET1_%s" % self.overlay_name #Modified as per VXOA-57362
        self.tx_reason = None
        self.lan_tx_action = None
        # self.best_reason = "(0x5548):manual bw-limit-crossed-for-a-better-link partial-results primary-bwfull no-backup-link fallback-to-next-policy"
        #self.best_reason = "(0x5740):bw-limit-crossed partial-results no-primary-link primary-bwfull no-backup-link fallback-to-next-policy"
        self.best_reason = '(0x48):manual bw-limit-crossed' #Modified as per VXOA-57362
        #self.route_wan_routing = self.tunnel_overlay2
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name #Modified as per VXOA-57362
        self.route_lan_routing = "lan0"
        self.verifyFlowDetail((lab_credentials.get('ip_0383')), count=1, index=0, sp_index=1)

        #Commented as per VXOA-57362
        """
        self.step.genStep("Verify on ECVA.")
        self.tx_action = self.tunnel_overlay
        self.best_reason = None
        self.route_wan_routing = self.tunnel_overlay
        self.route_lan_routing = "HAIRPIN1"
        self.verifyFlowDetail("<redacted-ip>", count=2, index=0, sp_index=0)

        self.tx_action = "Passthrough_INET1_%s" % self.overlay_name
        self.best_reason = "(0x8):manual"
        self.route_wan_routing = "Passthrough_INET1_%s" % self.overlay_name
        self.route_lan_routing = "HAIRPIN2"
        self.verifyFlowDetail("<redacted-ip>", count=2, index=1, sp_index=0)
        """
    def restoreAdd(self):
        cmds = ["system router rtr3 dhcp vlan 0 inbound-max-bw 0",
                "system router rtr3 dhcp vlan 0 outbound-max-bw 4000",
                "system router rtr4 dhcp vlan 0 inbound-max-bw 0",
                "system router rtr4 dhcp vlan 0 outbound-max-bw 4000",
                "system router rtr5 dhcp vlan 0 inbound-max-bw 0",
                "system router rtr5 dhcp vlan 0 outbound-max-bw 4000"]
        list(map(lambda x: self.spsessions[1].execute(x), cmds))
        cmds = [("no subnet 0.0.0.0/0 nexthop %s interface wan1") % self.nexthop_ip]
        list(map(lambda x: self.spsessions[0].execute(x), cmds))